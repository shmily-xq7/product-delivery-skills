# coding: utf-8
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'product-workflow/scripts'
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / 'product-design/scripts'))
from delivery_evidence import digest
from requirement_handoff import design_entry
from validate_design_doc import trace_requirements
from workflow_config import load_config


class RequirementHandoffTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'product-workflow.json').write_text(json.dumps({'paths': {'requirement': 'docs/raw.md'}}))
        self.cfg = load_config(self.root)
        self.raw = self.root / 'docs/raw.md'
        self.raw.parent.mkdir()
        self.raw.write_text('交付范围：产品设计\n## 需求清单\n### R-01 查询用户\n### R-02 查看停用状态\n')
        self.record = self.root / '.product-workflow/approval.json'
        self.record.parent.mkdir()
        self.report = self.raw.with_name('需求澄清报告.md')

    def approve_fixture(self, **fields):
        data = dict(schema_version=1, confirmed_by='test fixture', confirmed_at='2026-01-01',
                    confirmation_reference='synthetic fixture', requirement_sha256=digest(self.raw))
        self.record.write_text(json.dumps(dict(data, **fields)))

    def test_design_entry_cli_checks_current_version(self):
        cmd = [sys.executable, str(SCRIPTS / 'check_freshness.py'), '--project-root', str(self.root), '--design-entry']
        def check():
            return subprocess.run(cmd, capture_output=True, text=True).returncode
        self.assertEqual(check(), 1)
        self.approve_fixture()
        self.assertEqual(check(), 0)
        self.raw.write_text(self.raw.read_text() + '增加停用权限限制')
        self.assertEqual(check(), 1)

    def candidate_table(self):
        return ('## 3. 需求清单\n'
                '| 编号 | 来源类型 | 材料出处 | 本期决定 | 决定依据 |\n'
                '|---|---|---|---|---|\n'
                '| R-01 | 【事实】 | 邮件第1段 | 采用 | 用户确认记录第1条 |\n'
                '| R-02 | 【观点】 | 评审建议第2条 | 采用 | 用户确认记录第2条 |\n')

    def test_partial_confirmation_and_decisions(self):
        self.approve_fixture(source_kind='interview')
        self.assertTrue(design_entry(self.root, self.cfg))
        table = ('**确认状态**：已确认\n' + self.candidate_table() + '## 5. 分歧与待确认项\n'
                 '| 涉及需求 | 状态 | 决定及确认依据 |\n|---|---|---|\n'
                 '| R-02 | 待定 | |\n'
                 '## 8. 需求基线\n' + self.raw.read_text() + '## 9. 确认记录\n')
        for state, expected in [('待定 | ', False), ('已决定 | ', False), ('已决定 | 用户确认仅展示状态（会议第2条）', True),
                                ('已移出本期 | 用户确认延期（会议第2条）', False)]:
            self.report.write_text(table.replace('待定 | ', state))
            self.assertEqual(not design_entry(self.root, self.cfg), expected)
        self.report.write_text(self.report.read_text().replace('| R-02 | 已移出本期', '| R-03 | 已移出本期'))
        self.assertFalse(design_entry(self.root, self.cfg))
        complete = self.report.read_text()
        self.report.write_text(complete.replace('查看停用状态', '自动停用'))
        self.assertTrue(design_entry(self.root, self.cfg))
        self.report.write_text(complete.replace('已确认', '部分确认'))
        self.assertTrue(design_entry(self.root, self.cfg))

    def test_clarification_only_handoff_and_later_design(self):
        self.raw.write_text(self.raw.read_text().replace('交付范围：产品设计', '本次交付：仅需求澄清'))
        self.approve_fixture(source_kind='interview')
        adopted = self.candidate_table()
        def write_report(candidates):
            self.report.write_text('**确认状态**：已确认\n' + candidates +
                                   '## 5. 分歧与待确认项\n无\n## 8. 需求基线\n' +
                                   self.raw.read_text() + '## 9. 确认记录\n')

        cmd = [sys.executable, str(SCRIPTS / 'check_freshness.py'), '--project-root', str(self.root)]
        def run(mode):
            result = subprocess.run(cmd + [mode], capture_output=True, text=True)
            return result.returncode, result.stdout.strip()

        write_report(adopted)
        self.assertEqual(run('--check-baseline'), (0, '需求基线可移交'))
        self.assertEqual(run('--design-entry')[0], 1)
        self.assertFalse((self.root / '项目战术执行').exists())

        for candidate in ('待定 | ', '暂不采用 | 业务方确认沿用人工流程', '采用 | '):
            with self.subTest(candidate=candidate):
                write_report(adopted.replace('采用 | 用户确认记录第1条', candidate))
                code, message = run('--check-baseline')
                self.assertEqual(code, 1)
                self.assertIn('R-01', message)

        self.raw.write_text(self.raw.read_text().replace('本次交付：仅需求澄清', '交付范围：产品设计'))
        write_report(adopted)
        self.assertEqual(run('--design-entry')[0], 1)
        self.approve_fixture(source_kind='interview')
        self.assertEqual(run('--design-entry')[0], 0)

    def test_coverage_uses_actual_acceptance_or_constraint_lines(self):
        self.approve_fixture()
        design = '#### 验收标准\n- **AC-USER-01** 显示用户列表 〔来源：R-01〕\n'
        noise = '## 全局检查\nR-02\n~~~md\n#### 约束与依赖\n- 演示文字 〔来源：R-02〕\n~~~\n'
        def errors(text):
            return ' '.join(row.message for row in trace_requirements(self.root, text, 'design.md'))
        self.assertIn('R-02', errors(design + noise))
        self.assertEqual(errors(design + '## 约束与依赖\n- 停用状态仍可查询 〔来源：R-02〕'), '')
        self.assertIn('R-09', errors(design.replace('来源：R-01', '来源：R-01、R-02、R-09')))

    def test_written_baseline_keeps_original_bytes(self):
        self.raw.write_text('管理员可查询用户。\n')
        self.approve_fixture(source_kind='written', requirement_sources={'R-01': '管理员可查询用户'})
        self.assertFalse(design_entry(self.root, self.cfg))
        self.approve_fixture(source_kind='written', requirement_sources={'R-01': '审批导出'})
        self.assertTrue(design_entry(self.root, self.cfg))
