#!/usr/bin/env python3
# voice-ai-integration-tests/scripts/run_full_eval.py
# 完整测试套件执行器 - 使用 OpenClaw subagent 执行所有测试

import json
import yaml
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any

# 导入评估器
from eval_runner import TestCase, TestResult, VoiceAISkillEvaluator


class FullTestSuite:
    """完整测试套件"""
    
    def __init__(self, tests_dir: str, output_dir: str):
        self.tests_dir = Path(tests_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results: List[TestResult] = []
    
    def load_all_test_cases(self) -> List[TestCase]:
        """加载所有测试用例"""
        test_cases = []
        test_cases_dir = self.tests_dir / 'test-cases'
        
        for yaml_file in sorted(test_cases_dir.glob('case-*.yaml')):
            test_case = TestCase(str(yaml_file))
            test_cases.append(test_case)
        
        return test_cases
    
    def run_test_with_subagent(self, test_case: TestCase) -> TestResult:
        """使用 OpenClaw subagent 执行单个测试"""
        result = TestResult(test_case)
        
        try:
            # 创建任务内容
            evaluator = VoiceAISkillEvaluator('', str(self.output_dir))
            task_prompt = evaluator.create_task_prompt(test_case)
            
            # 保存任务文件
            task_file = self.output_dir / f"{test_case.id}_task.md"
            with open(task_file, 'w') as f:
                f.write(task_prompt)
            
            print(f"  📝 Task saved: {task_file}")
            
            # 使用 sessions_spawn 执行测试
            # 注意：这里需要通过 openclaw CLI 或 API 来调用
            # 目前使用模拟方式
            
            # 模拟执行（实际应该调用 subagent）
            # result.response = await self._spawn_subagent(task_prompt)
            
            # 目前标记为待执行
            result.response = "[PENDING EXECUTION]"
            result.error = "Waiting for subagent execution"
            
        except Exception as e:
            result.error = str(e)
        
        return result
    
    def generate_report(self) -> Dict[str, Any]:
        """生成测试报告"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'pass_rate': f"{passed/total*100:.1f}%" if total > 0 else "N/A"
            },
            'results': []
        }
        
        for r in self.results:
            report['results'].append({
                'test_id': r.test_id,
                'test_name': r.test_name,
                'passed': r.passed,
                'error': r.error,
                'validations': r.validations
            })
        
        return report
    
    def save_report(self, report: Dict[str, Any]) -> Path:
        """保存报告"""
        report_file = self.output_dir / 'test_report.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # 同时生成 Markdown 报告
        md_report = self._generate_markdown_report(report)
        md_file = self.output_dir / 'test_report.md'
        with open(md_file, 'w') as f:
            f.write(md_report)
        
        return report_file, md_file
    
    def _generate_markdown_report(self, report: Dict[str, Any]) -> str:
        """生成 Markdown 格式的报告"""
        lines = [
            "# Voice AI Integration Skills 测试报告",
            "",
            f"**执行时间**: {report['timestamp']}",
            "",
            "## 📊 摘要",
            "",
            f"| 指标 | 值 |",
            f"|------|----|",
            f"| 总测试数 | {report['summary']['total']} |",
            f"| 通过 | {report['summary']['passed']} |",
            f"| 失败 | {report['summary']['failed']} |",
            f"| 通过率 | {report['summary']['pass_rate']} |",
            "",
            "## 📋 详细结果",
            ""
        ]
        
        for r in report['results']:
            status = "✅" if r['passed'] else "❌"
            lines.append(f"### {status} {r['test_name']} (`{r['test_id']}`)")
            lines.append("")
            
            if r.get('error'):
                lines.append(f"**错误**: {r['error']}")
                lines.append("")
            
            if r.get('validations'):
                lines.append("**验证结果**:")
                lines.append("")
                for name, v in r['validations'].items():
                    v_status = "✅" if v.get('passed', True) else "❌"
                    lines.append(f"- {v_status} {name}")
            
            lines.append("")
        
        return "\n".join(lines)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Run full Voice AI Integration test suite')
    parser.add_argument('--tests-dir', '-t', default=None,
                        help='Tests directory (default: same as script location)')
    parser.add_argument('--output-dir', '-o', default='reports/latest',
                        help='Output directory for reports')
    parser.add_argument('--parallel', '-p', type=int, default=1,
                        help='Number of parallel tests')
    
    args = parser.parse_args()
    
    # 确定测试目录
    if args.tests_dir:
        tests_dir = args.tests_dir
    else:
        tests_dir = Path(__file__).parent.parent
    
    output_dir = Path(args.output_dir)
    
    print("=" * 60)
    print("🧪 Voice AI Integration Skills - Full Test Suite")
    print("=" * 60)
    print(f"Tests directory: {tests_dir}")
    print(f"Output directory: {output_dir}")
    print("")
    
    # 创建测试套件
    suite = FullTestSuite(str(tests_dir), str(output_dir))
    
    # 加载测试用例
    test_cases = suite.load_all_test_cases()
    print(f"📋 Loaded {len(test_cases)} test cases:")
    for tc in test_cases:
        print(f"   - {tc.id}: {tc.name}")
    print("")
    
    # 执行测试
    print("🚀 Executing tests...")
    print("")
    
    for tc in test_cases:
        print(f"▶ {tc.id}: {tc.name}")
        result = suite.run_test_with_subagent(tc)
        suite.results.append(result)
    
    # 生成报告
    print("")
    print("📊 Generating report...")
    report = suite.generate_report()
    report_file, md_file = suite.save_report(report)
    
    print("")
    print("=" * 60)
    print("✅ Test suite completed")
    print("=" * 60)
    print(f"Total: {report['summary']['total']}")
    print(f"Passed: {report['summary']['passed']}")
    print(f"Failed: {report['summary']['failed']}")
    print(f"Pass rate: {report['summary']['pass_rate']}")
    print("")
    print(f"📁 JSON Report: {report_file}")
    print(f"📁 Markdown Report: {md_file}")


if __name__ == '__main__':
    main()
