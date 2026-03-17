#!/usr/bin/env python3
# voice-ai-integration-tests/scripts/run_test_with_subagent.py
# 使用 OpenClaw subagent 执行测试

import json
import subprocess
import sys
import time
import yaml
from pathlib import Path


def load_test_case(test_case_file: str) -> dict:
    """加载测试用例"""
    with open(test_case_file, 'r') as f:
        return yaml.safe_load(f)


def create_test_task(test_case: dict) -> str:
    """创建测试任务内容"""
    user_input = test_case.get('user_input', {})
    message = user_input.get('message', '')
    
    task = f"""You are a coding agent with the voice-ai-integration skill loaded.

Follow the skill's workflow to respond to this user request:

---
{message}
---

Remember:
1. First check if doc index exists (references/docs.txt)
2. Use intake flow to collect missing information
3. For ConvoAI, use consolidated intake with numbered options
4. Apply defaults when user omits optional fields
5. Output structured ConvoAI Spec after intake if applicable
"""
    return task


def run_test_with_openclaw_cli(test_case_file: str, output_dir: str) -> dict:
    """
    使用 OpenClaw CLI 运行测试
    这个方法假设 OpenClaw 有一个可以调用的 CLI 或 API
    """
    test_case = load_test_case(test_case_file)
    task = create_test_task(test_case)
    
    test_id = test_case.get('id', 'unknown')
    test_name = test_case.get('name', 'unknown')
    
    print(f"🧪 Running test: {test_name}")
    print(f"   ID: {test_id}")
    
    # 保存任务文件
    task_file = Path(output_dir) / f"{test_id}_task.md"
    with open(task_file, 'w') as f:
        f.write(task)
    
    print(f"   Task file: {task_file}")
    
    # 在实际实现中，这里会调用 OpenClaw API
    # 例如:
    # result = subprocess.run(
    #     ['openclaw', 'run-agent', '--task', str(task_file)],
    #     capture_output=True, text=True
    # )
    
    # 目前返回一个占位结果
    return {
        'test_id': test_id,
        'test_name': test_name,
        'status': 'prepared',
        'task_file': str(task_file),
        'response': None,  # 实际运行时填充
        'validation': None  # 实际运行时填充
    }


def generate_test_report(results: list, output_file: str):
    """生成测试报告"""
    report = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total_tests': len(results),
        'passed': sum(1 for r in results if r.get('validation', {}).get('passed', False)),
        'failed': sum(1 for r in results if r.get('validation') and not r['validation'].get('passed', True)),
        'results': results
    }
    
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Run voice-ai-integration tests with subagent')
    parser.add_argument('--test-case', '-t', help='Single test case file to run')
    parser.add_argument('--all', '-a', action='store_true', help='Run all test cases')
    parser.add_argument('--output-dir', '-o', default='reports/latest', help='Output directory')
    
    args = parser.parse_args()
    
    # 创建输出目录
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = []
    
    if args.all:
        # 运行所有测试
        test_cases_dir = Path(__file__).parent.parent / 'test-cases'
        for test_file in sorted(test_cases_dir.glob('case-*.yaml')):
            result = run_test_with_openclaw_cli(str(test_file), str(output_dir))
            results.append(result)
    elif args.test_case:
        # 运行单个测试
        result = run_test_with_openclaw_cli(args.test_case, str(output_dir))
        results.append(result)
    else:
        print("Please specify --test-case or --all")
        sys.exit(1)
    
    # 生成报告
    report_file = output_dir / 'test_report.json'
    report = generate_test_report(results, str(report_file))
    
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    print(f"Total: {report['total_tests']}")
    print(f"Passed: {report['passed']}")
    print(f"Failed: {report['failed']}")
    print(f"\n📁 Report: {report_file}")


if __name__ == '__main__':
    main()
