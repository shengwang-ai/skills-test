#!/usr/bin/env python3
# voice-ai-integration-tests/scripts/improve_skills.py
# 分析测试结果并生成技能改进建议

import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


class SkillsImprover:
    """分析测试失败并生成改进建议"""
    
    def __init__(self, skills_path: str, tests_path: str):
        self.skills_path = Path(skills_path)
        self.tests_path = Path(tests_path)
    
    def analyze_failures(self, report_path: str) -> List[Dict[str, Any]]:
        """分析测试失败原因"""
        with open(report_path, 'r') as f:
            report = json.load(f)
        
        failures = []
        
        for result in report.get('results', []):
            if not result.get('passed', False):
                failure = {
                    'test_id': result['test_id'],
                    'test_name': result['test_name'],
                    'issues': []
                }
                
                # 分析每个验证点
                for name, validation in result.get('validations', {}).items():
                    if not validation.get('passed', True):
                        issue = self._analyze_validation_failure(name, validation)
                        failure['issues'].append(issue)
                
                failures.append(failure)
        
        return failures
    
    def _analyze_validation_failure(self, name: str, validation: dict) -> dict:
        """分析单个验证失败"""
        issue = {
            'validation': name,
            'details': validation
        }
        
        if name == 'product_detection':
            expected = validation.get('expected', '')
            detected = validation.get('detected', [])
            issue['suggestion'] = f"Skills 应该更明确地识别 {expected}，当前识别到: {detected}"
            issue['file_to_fix'] = 'SKILL.md - 产品路由部分'
        
        elif name == 'keywords':
            checks = validation.get('checks', [])
            missing = [c['keyword'] for c in checks 
                      if c['type'] == 'should_contain' and not c['found']]
            unexpected = [c['keyword'] for c in checks 
                         if c['type'] == 'should_not_contain' and c['found']]
            
            suggestions = []
            if missing:
                suggestions.append(f"响应中缺少关键词: {missing}")
            if unexpected:
                suggestions.append(f"响应中不应包含: {unexpected}")
            
            issue['suggestion'] = '; '.join(suggestions)
            issue['file_to_fix'] = 'intake/convoai.md 或 references/ 中的相关文档'
        
        elif name == 'intake_flow':
            checks = validation.get('checks', [])
            suggestions = []
            
            for check in checks:
                if check.get('check') == 'asked_questions':
                    if check.get('expected') and not check.get('actual'):
                        suggestions.append("Skills 应该在 intake 阶段询问问题")
                elif check.get('check') == 'numbered_options':
                    if not check.get('passed'):
                        suggestions.append("Skills 应该提供编号选项")
            
            issue['suggestion'] = '; '.join(suggestions)
            issue['file_to_fix'] = 'intake/convoai.md'
        
        elif name == 'spec_output':
            missing = validation.get('missing', [])
            issue['suggestion'] = f"规格输出缺少字段: {missing}"
            issue['file_to_fix'] = 'intake/convoai.md - Output Spec 部分'
        
        elif name == 'code_generation':
            checks = validation.get('checks', [])
            suggestions = []
            
            for check in checks:
                if not check.get('passed'):
                    suggestions.append(check.get('message', ''))
            
            issue['suggestion'] = '; '.join(suggestions)
            issue['file_to_fix'] = 'references/conversational-ai/README.md - Generation Rules 部分'
        
        return issue
    
    def generate_improvement_report(self, failures: List[Dict]) -> str:
        """生成改进报告"""
        lines = [
            "# Skills 改进建议",
            f"\n生成时间: {datetime.now().isoformat()}",
            f"\n发现 {len(failures)} 个失败的测试用例\n"
        ]
        
        for failure in failures:
            lines.append(f"## {failure['test_name']} (`{failure['test_id']}`)\n")
            
            for issue in failure['issues']:
                lines.append(f"### {issue['validation']}\n")
                lines.append(f"**问题**: {issue['suggestion']}\n")
                lines.append(f"**建议修改文件**: `{issue['file_to_fix']}`\n")
                
                if 'details' in issue:
                    lines.append(f"**详情**:\n```json\n{json.dumps(issue['details'], indent=2, ensure_ascii=False)}\n```\n")
            
            lines.append("---\n")
        
        return '\n'.join(lines)
    
    def create_fix_checklist(self, failures: List[Dict]) -> str:
        """创建修复清单"""
        lines = [
            "# Skills 修复清单\n",
            "## 待修复项目\n"
        ]
        
        fix_items = []
        for failure in failures:
            for issue in failure['issues']:
                item = {
                    'test': failure['test_id'],
                    'file': issue['file_to_fix'],
                    'issue': issue['suggestion']
                }
                if item not in fix_items:
                    fix_items.append(item)
        
        for i, item in enumerate(fix_items, 1):
            lines.append(f"{i}. [ ] **{item['file']}**")
            lines.append(f"   - 测试: {item['test']}")
            lines.append(f"   - 问题: {item['issue']}\n")
        
        return '\n'.join(lines)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze test failures and generate improvement suggestions')
    parser.add_argument('--report', '-r', required=True, help='Test report JSON file')
    parser.add_argument('--skills-path', '-s', 
                       default='~/.openclaw/workspace/skills/voice-ai-integration',
                       help='Path to skills directory')
    parser.add_argument('--tests-path', '-t',
                       default='~/.openclaw/workspace/voice-ai-integration-tests',
                       help='Path to tests directory')
    parser.add_argument('--output', '-o', default='improvement_report.md',
                       help='Output file for improvement report')
    
    args = parser.parse_args()
    
    # 创建改进器
    improver = SkillsImprover(
        Path(args.skills_path).expanduser(),
        Path(args.tests_path).expanduser()
    )
    
    # 分析失败
    print("🔍 Analyzing test failures...")
    failures = improver.analyze_failures(args.report)
    
    if not failures:
        print("✅ No failures found!")
        return
    
    print(f"❌ Found {len(failures)} failing tests\n")
    
    # 生成改进报告
    print("📝 Generating improvement report...")
    report = improver.generate_improvement_report(failures)
    
    with open(args.output, 'w') as f:
        f.write(report)
    
    print(f"📁 Improvement report saved to: {args.output}")
    
    # 生成修复清单
    checklist_path = Path(args.output).with_name('fix_checklist.md')
    checklist = improver.create_fix_checklist(failures)
    
    with open(checklist_path, 'w') as f:
        f.write(checklist)
    
    print(f"📁 Fix checklist saved to: {checklist_path}")
    
    # 打印摘要
    print("\n" + "=" * 60)
    print("📋 Summary of Issues")
    print("=" * 60)
    
    for failure in failures:
        print(f"\n❌ {failure['test_name']}")
        for issue in failure['issues']:
            print(f"   - {issue['validation']}: {issue['suggestion'][:60]}...")


if __name__ == '__main__':
    main()
