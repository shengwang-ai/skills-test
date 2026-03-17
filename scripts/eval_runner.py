#!/usr/bin/env python3
# voice-ai-integration-tests/scripts/eval_runner.py
# 使用 OpenClaw sessions_spawn 执行测试并验证结果

import json
import sys
import yaml
import asyncio
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional


class TestCase:
    """测试用例"""
    def __init__(self, yaml_path: str):
        with open(yaml_path, 'r') as f:
            self.data = yaml.safe_load(f)
        self.path = yaml_path
        self.id = self.data.get('id', 'unknown')
        self.name = self.data.get('name', 'unknown')
        self.user_input = self.data.get('user_input', {})
        self.expected = self.data.get('expected', {})


class TestResult:
    """测试结果"""
    def __init__(self, test_case: TestCase):
        self.test_id = test_case.id
        self.test_name = test_case.name
        self.timestamp = datetime.now().isoformat()
        self.response = ""
        self.passed = False
        self.validations = {}
        self.error = None


class VoiceAISkillEvaluator:
    """Voice AI Integration Skill 测试评估器"""
    
    def __init__(self, skill_path: str, output_dir: str):
        self.skill_path = skill_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_task_prompt(self, test_case: TestCase) -> str:
        """创建发送给 agent 的任务提示"""
        user_message = test_case.user_input.get('message', '')
        language = test_case.user_input.get('language', 'zh')
        
        # 根据语言选择提示
        if language == 'zh':
            prompt = f"""你是一个拥有 voice-ai-integration 技能的 coding agent。

请按照技能的工作流程响应用户请求。

## 技能工作流程

1. **Step 0**: 确保文档索引存在 (检查 references/docs.txt)
2. **Step 1**: 使用 intake/ 收集 kickoff 信息
3. **Step 2**: 使用本地参考文档开始
4. **Step 3**: 如果需要，获取更多文档

## 产品路由

| 产品 | 触发词 |
|------|--------|
| ConvoAI | AI语音助手、voice agent、对话式AI |
| RTC SDK | 视频通话、直播、video call |
| RTM | 聊天、消息、messaging |
| Cloud Recording | 录制、recording |
| Token Server | token、鉴权 |

## ConvoAI Intake 规则

- 使用**合并式 intake**：一次性询问所有缺失字段
- 提供**编号选项**（如 1A, 2B, 3C）
- 用户省略可选字段时**自动应用默认值**
- Intake 完成后输出**结构化的 ConvoAI 需求规格**

### 默认值

| 字段 | 默认值 |
|------|--------|
| 平台 | Web |
| 服务端语言 | Python |
| ASR | fengming |
| LLM | deepseek |
| TTS | bytedance |
| ASR 语言 | zh-CN |

## 用户请求

{user_message}

---

请按照技能流程响应。如果需要收集信息，使用编号选项格式。
"""
        else:
            prompt = f"""You are a coding agent with the voice-ai-integration skill.

Follow the skill's workflow to respond to this user request.

## Skill Workflow

1. **Step 0**: Ensure doc index exists (check references/docs.txt)
2. **Step 1**: Collect kickoff information using intake/
3. **Step 2**: Start with local references
4. **Step 3**: Research with doc fetching if needed

## Product Routing

| Product | Trigger Words |
|---------|---------------|
| ConvoAI | AI voice assistant, voice agent, conversational AI |
| RTC SDK | video call, live streaming |
| RTM | chat, messaging |
| Cloud Recording | recording |
| Token Server | token, auth |

## ConvoAI Intake Rules

- Use **consolidated intake**: ask for all missing fields at once
- Provide **numbered options** (e.g., 1A, 2B, 3C)
- **Apply defaults** when user omits optional fields
- Output **structured ConvoAI Spec** after intake

### Defaults

| Field | Default |
|-------|---------|
| Platform | Web |
| Backend | Python |
| ASR | fengming |
| LLM | deepseek |
| TTS | bytedance |
| ASR Language | zh-CN |

## User Request

{user_message}

---

Please respond following the skill workflow. If you need to collect information, use the numbered options format.
"""
        
        return prompt
    
    def validate_response(self, response: str, test_case: TestCase) -> dict:
        """验证响应是否符合预期"""
        validations = {
            'product_detection': self._validate_product_detection(response, test_case),
            'keywords': self._validate_keywords(response, test_case),
            'intake_flow': self._validate_intake_flow(response, test_case),
        }
        
        # 如果预期输出规格，验证规格
        if test_case.expected.get('intake', {}).get('should_output_spec', False):
            validations['spec_output'] = self._validate_spec_output(response, test_case)
        
        # 如果有代码，验证代码规范
        if '```' in response or 'def ' in response or 'function ' in response:
            validations['code_generation'] = self._validate_code_rules(response, test_case)
        
        # 计算总体通过状态
        passed = all(
            v.get('passed', True) for v in validations.values()
        )
        
        return {
            'passed': passed,
            'validations': validations
        }
    
    def _validate_product_detection(self, response: str, test_case: TestCase) -> dict:
        """验证产品识别"""
        expected_product = test_case.expected.get('product_detection', {}).get('primary', '')
        
        product_keywords = {
            'ConvoAI': ['convoai', '语音 agent', '对话式 ai', 'ai agent', 'asr', 'llm', 'tts', '语音助手'],
            'RTC SDK': ['rtc', '视频通话', 'video call', '实时音视频', 'rtc sdk'],
            'RTM': ['rtm', '消息', '聊天', 'messaging', 'signaling'],
            'Cloud Recording': ['recording', '录制', '云录制', 'cloud recording'],
            'Token Server': ['token', 'accesstoken', 'rtc token']
        }
        
        # 检测响应中识别的产品
        detected = []
        response_lower = response.lower()
        
        for product, keywords in product_keywords.items():
            for keyword in keywords:
                if keyword.lower() in response_lower:
                    detected.append(product)
                    break
        
        detected = list(set(detected))
        passed = expected_product in detected if expected_product else len(detected) > 0
        
        return {
            'passed': passed,
            'expected': expected_product,
            'detected': detected
        }
    
    def _validate_keywords(self, response: str, test_case: TestCase) -> dict:
        """验证关键词"""
        checks = []
        response_lower = response.lower()
        
        # 应该包含的关键词
        should_contain = test_case.expected.get('keywords_should_contain', [])
        for keyword in should_contain:
            found = keyword.lower() in response_lower
            checks.append({
                'type': 'should_contain',
                'keyword': keyword,
                'found': found
            })
        
        # 不应该包含的关键词
        should_not_contain = test_case.expected.get('keywords_should_not_contain', [])
        for keyword in should_not_contain:
            found = keyword.lower() in response_lower
            checks.append({
                'type': 'should_not_contain',
                'keyword': keyword,
                'found': found
            })
        
        passed = all(
            c['found'] if c['type'] == 'should_contain' else not c['found']
            for c in checks
        )
        
        return {
            'passed': passed,
            'checks': checks
        }
    
    def _validate_intake_flow(self, response: str, test_case: TestCase) -> dict:
        """验证 intake 流程"""
        intake_expected = test_case.expected.get('intake', {})
        
        checks = []
        
        # 检查是否询问问题
        should_ask = intake_expected.get('should_ask_questions', None)
        if should_ask is not None:
            has_questions = '?' in response or '？' in response or any(
                f'{i}.' in response for i in range(1, 10)
            )
            checks.append({
                'check': 'asked_questions',
                'expected': should_ask,
                'actual': has_questions,
                'passed': has_questions == should_ask
            })
        
        # 检查是否有编号选项
        if intake_expected.get('should_provide_options'):
            has_numbered_options = any(
                f'{i}.' in response for i in range(1, 10)
            )
            checks.append({
                'check': 'numbered_options',
                'passed': has_numbered_options
            })
        
        passed = all(c.get('passed', True) for c in checks)
        
        return {
            'passed': passed,
            'checks': checks
        }
    
    def _validate_spec_output(self, response: str, test_case: TestCase) -> dict:
        """验证规格输出"""
        import re
        
        fields = {}
        
        # 提取规格字段
        patterns = {
            'scenario': r'场景[：:]\s*(.+)',
            'primary_product': r'主要产品[：:]\s*(.+)',
            'platform': r'平台[：:]\s*(.+)',
            'backend': r'服务端[：:]\s*(.+)',
            'asr': r'ASR[：:]\s*(.+)',
            'llm': r'LLM[：:]\s*(.+)',
            'tts': r'TTS[：:]\s*(.+)'
        }
        
        for field, pattern in patterns.items():
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                fields[field] = match.group(1).strip()
        
        # 检查必要字段
        required = test_case.expected.get('spec_fields', [])
        missing = [f for f in required if f not in fields or fields[f] is None]
        
        return {
            'passed': len(missing) == 0,
            'fields': fields,
            'missing': missing
        }
    
    def _validate_code_rules(self, response: str, test_case: TestCase) -> dict:
        """验证代码生成规则"""
        import re
        
        checks = []
        
        # agent_rtc_uid 应该是字符串
        if 'agent_rtc_uid' in response:
            bad_pattern = r'agent_rtc_uid["\']?\s*:\s*0[,\s}]'
            if re.search(bad_pattern, response):
                checks.append({
                    'rule': 'agent_rtc_uid_string_type',
                    'passed': False,
                    'message': 'agent_rtc_uid should be string "0", not int 0'
                })
            else:
                checks.append({
                    'rule': 'agent_rtc_uid_string_type',
                    'passed': True
                })
        
        # remote_rtc_uids 应该是数组
        if 'remote_rtc_uids' in response:
            bad_pattern = r'remote_rtc_uids["\']?\s*:\s*"[^"]*"'
            if re.search(bad_pattern, response):
                checks.append({
                    'rule': 'remote_rtc_uids_array_type',
                    'passed': False,
                    'message': 'remote_rtc_uids should be array, not string'
                })
            else:
                checks.append({
                    'rule': 'remote_rtc_uids_array_type',
                    'passed': True
                })
        
        passed = all(c.get('passed', True) for c in checks)
        
        return {
            'passed': passed,
            'checks': checks
        }
    
    def save_result(self, result: TestResult):
        """保存测试结果"""
        result_file = self.output_dir / f"{result.test_id}_result.json"
        data = {
            'test_id': result.test_id,
            'test_name': result.test_name,
            'timestamp': result.timestamp,
            'passed': result.passed,
            'response': result.response,
            'validations': result.validations,
            'error': result.error
        }
        with open(result_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return result_file


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Voice AI Integration Skill Evaluator')
    parser.add_argument('--test-case', '-t', required=True, help='Test case YAML file')
    parser.add_argument('--skill-path', '-s', default='~/.openclaw/workspace/skills/voice-ai-integration',
                        help='Path to voice-ai-integration skill')
    parser.add_argument('--output-dir', '-o', default='reports/latest', help='Output directory')
    parser.add_argument('--response', '-r', help='Pre-existing response file (skip agent execution)')
    
    args = parser.parse_args()
    
    # 加载测试用例
    test_case = TestCase(args.test_case)
    print(f"🧪 Test: {test_case.name}")
    print(f"   ID: {test_case.id}")
    print(f"   Input: {test_case.user_input.get('message', '')}")
    
    # 创建评估器
    evaluator = VoiceAISkillEvaluator(args.skill_path, args.output_dir)
    
    # 创建测试结果
    result = TestResult(test_case)
    
    if args.response:
        # 使用预先存在的响应
        with open(args.response, 'r') as f:
            result.response = f.read()
        print(f"\n📄 Loaded response from: {args.response}")
    else:
        # 生成任务提示（供手动测试或 subagent 使用）
        task_prompt = evaluator.create_task_prompt(test_case)
        task_file = evaluator.output_dir / f"{test_case.id}_task.md"
        with open(task_file, 'w') as f:
            f.write(task_prompt)
        print(f"\n📝 Task prompt saved to: {task_file}")
        print("\n" + "=" * 60)
        print("TASK PROMPT:")
        print("=" * 60)
        print(task_prompt[:500] + "..." if len(task_prompt) > 500 else task_prompt)
        
        # 提示用户提供响应
        print("\n" + "=" * 60)
        print("Please run the above task with an agent and provide the response.")
        print("Or use --response <file> to provide a pre-existing response.")
        print("=" * 60)
        return
    
    # 验证响应
    print("\n🔍 Validating response...")
    validation_result = evaluator.validate_response(result.response, test_case)
    result.passed = validation_result['passed']
    result.validations = validation_result['validations']
    
    # 保存结果
    result_file = evaluator.save_result(result)
    print(f"\n📊 Result: {'✅ PASSED' if result.passed else '❌ FAILED'}")
    print(f"📁 Saved to: {result_file}")
    
    # 打印验证详情
    print("\n📋 Validation Details:")
    for name, v in result.validations.items():
        status = "✅" if v.get('passed', True) else "❌"
        print(f"   {status} {name}")
        if not v.get('passed', True):
            print(f"      {json.dumps(v, indent=6, ensure_ascii=False)}")
    
    sys.exit(0 if result.passed else 1)


if __name__ == '__main__':
    main()
