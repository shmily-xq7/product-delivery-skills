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


def design_entry(root, cfg):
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
