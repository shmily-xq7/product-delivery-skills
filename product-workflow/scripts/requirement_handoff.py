"""Checks shared by the clarification handoff and the design review."""
import json
import re

from delivery_evidence import approval
from strict_docs import sections, meaningful
from workflow_config import local_path


REQ_ID = r'R-[0-9]{2,}'


def prose(text):
    """Ignore examples and Markdown comments when reading declarations."""
    lines = []
    fence = ''
    for line in text.splitlines():
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if marker and not fence:
            fence = marker[1]
        elif marker and fence and marker[1].startswith(fence) and not marker[2].strip():
            fence = ''
        elif not fence:
            lines.append(line)
    return re.sub(r'<!--.*?(?:-->|\Z)', '', '\n'.join(lines), flags=re.S)


def recorded_reference(value):
    return meaningful(value) and not re.fullmatch(r'<[^>]*>|待确认|待填写|待核实', value)


def adoption_errors(text, current_ids):
    lists = [body for title, body in sections(text) if re.fullmatch(r'3[.、]\s*需求清单', title.strip())]
    if len(lists) != 1:
        return ['澄清报告缺少第 3 节候选需求及本期采用决定']
    rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in lists[0].splitlines() if line.strip().startswith('|')]
    columns = {'编号', '来源类型', '材料出处', '本期决定', '决定依据'}
    if (len(rows) < 3 or not columns.issubset(rows[0]) or len(set(rows[0])) != len(rows[0])
            or len(rows[1]) != len(rows[0]) or not all(re.fullmatch(r':?-+:?', cell) for cell in rows[1])):
        return ['请在需求清单分别记录材料出处、本期决定及决定依据；旧报告可引用已有确认记录补齐。']
    seen, adopted, errors = set(), set(), []
    for row in rows[2:]:
        if len(row) != len(rows[0]):
            errors.append('需求清单列数不完整')
            continue
        item = dict(zip(rows[0], row))
        key, decision = item['编号'], item['本期决定']
        if not re.fullmatch(REQ_ID, key) or key in seen:
            errors.append('需求编号缺失或重复：' + key)
        seen.add(key)
        if item['来源类型'] not in ('【事实】', '【推测】', '【观点】') or not recorded_reference(item['材料出处']):
            errors.append(key + ' 缺少有效的来源类型或材料出处')
        if decision not in ('采用', '暂不采用', '待定'):
            errors.append(key + ' 的本期决定无效')
        if decision in ('采用', '暂不采用') and not recorded_reference(item['决定依据']):
            errors.append(key + ' 缺少本期决定依据')
        if decision == '采用':
            adopted.add(key)
    if current_ids != adopted:
        errors.append('本期基线与采用决定不一致：' + '、'.join(sorted(current_ids ^ adopted)))
    return errors


def report_errors(text, current_ids, baseline):
    # The embedded baseline has its own top-level headings. Delimit it by the
    # two report chapter headings, rather than a generic Markdown section.
    block = re.search(r'^## 8[.、]\s*需求基线[^\n]*\n(.*?)^## 9[.、]\s*确认记录', text, re.M | re.S)
    if not block:
        return ['澄清报告缺少第 8 节基线或第 9 节确认记录']
    body = re.sub(r'^\s*<!--.*?-->\s*', '', block[1], count=1, flags=re.S)
    if body.strip() != baseline.strip():
        return ['原始需求与澄清报告中供确认的基线正文不一致']
    text = prose(text[:block.start()])
    if not re.search(r'^\*\*确认状态\*\*[：:]\s*已确认(?:[（(].+[）)])?\s*$', text, re.M):
        return ['澄清报告尚未整份确认']
    decisions = adoption_errors(text, current_ids)
    if decisions:
        return decisions
    pending = [body for title, body in sections(text) if '分歧与待确认项' in title]
    if len(pending) != 1:
        return ['澄清报告须有一节「分歧与待确认项」']
    if pending[0].strip() == '无':
        return []
    rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in pending[0].splitlines() if line.strip().startswith('|')]
    columns = ['涉及需求', '状态', '决定及确认依据']
    if (len(rows) < 3 or not all(name in rows[0] for name in columns)
            or not all(re.fullmatch(r':?-+:?', cell) for cell in rows[1])):
        return ['请逐项复核澄清报告的分歧与待确认项，无遗留项时填写「无」']
    errors = []
    for row in rows[2:]:
        if len(row) != len(rows[0]):
            errors.append('待确认项列数不完整')
            continue
        item = dict(zip(rows[0], row))
        refs = set(re.findall(REQ_ID, item['涉及需求']))
        if item['状态'] == '已移出本期' and refs & current_ids:
            errors.append('已延期的需求仍列在本期清单：' + '、'.join(sorted(refs & current_ids)))
        if not item['涉及需求'] or item['状态'] not in ('已决定', '已移出本期') or not meaningful(item['决定及确认依据']):
            errors.append('待确认项尚未解决或缺少决定依据：' + ' / '.join(row))
    return errors


def baseline_errors(root, cfg):
    ok, note = approval(root, cfg)
    if not ok:
        return [note]
    # Written baselines may be supplied directly, without an interview report.
    report = local_path(root, cfg['paths']['requirement']).with_name('需求澄清报告.md')
    try:
        record = json.loads(local_path(root, '.product-workflow/approval.json').read_text(encoding='utf-8'))
        source = record.get('source_kind', 'interview' if report.is_file() else 'written')
        if source not in ('interview', 'written'):
            return ['确认记录的 source_kind 须为 interview 或 written']
        current_ids = requirement_ids(root, cfg)
        if source == 'interview':
            if not report.is_file():
                return ['访谈基线缺少需求澄清报告']
            errors = report_errors(report.read_text(encoding='utf-8'), current_ids,
                                   local_path(root, cfg['paths']['requirement']).read_text(encoding='utf-8'))
            if errors:
                return errors
    except (OSError, ValueError) as error:
        return [str(error)]
    return []


def design_entry(root, cfg):
    errors = baseline_errors(root, cfg)
    if errors:
        return errors
    raw = local_path(root, cfg['paths']['requirement']).read_text(encoding='utf-8')
    if re.search(r'^本次交付[：:]\s*仅需求澄清[ \t]*$', prose(raw), re.M):
        return ['本次仅交付已确认的需求基线。继续设计时请先确认新交付范围并更新基线。']
    return []


def requirement_ids(root, cfg):
    raw = local_path(root, cfg['paths']['requirement']).read_text(encoding='utf-8')
    lists = [body for title, body in sections(prose(raw))
             if re.fullmatch(r'(?:\d+[.、]\s*)?需求清单', title.strip())]
    if lists:
        headings = re.findall(r'^###\s+(.+)$', '\n'.join(lists), re.M)
        ids = [title.split()[0] for title in headings if title.strip()]
        if len(lists) == 1 and ids and all(re.fullmatch(REQ_ID, key) for key in ids) and len(set(ids)) == len(ids):
            return set(ids)
        if any(re.match(r'R-', key) for key in ids):
            raise ValueError('需求清单含重复或不完整的 R 编号，请核对当前基线')
    # Preserve existing approved source text. The reviewed index belongs to
    # the approval record, which is already bound to these exact source bytes.
    record = json.loads(local_path(root, '.product-workflow/approval.json').read_text(encoding='utf-8'))
    index = record.get('requirement_sources')
    if not isinstance(index, dict) or not index or not all(
            re.fullmatch(REQ_ID, key) and isinstance(quote, str) and quote.strip() and quote in raw
            for key, quote in index.items()):
        raise ValueError('无法确定本期需求清单。为每条需求使用 ### R-01 标题，或在确认记录的 requirement_sources 中逐条索引已确认原文。')
    return set(index)
