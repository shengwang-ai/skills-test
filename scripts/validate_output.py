#!/usr/bin/env python3
# voice-ai-integration-tests/scripts/validate_output.py
# 验证 agent 输出是否符合预期

import sys
import json
import yaml
import re
import argparse
from pathlib import Path


def load_test_case(test_case_file: str) -> dict:
    """加载测试用例"""
    with open(test_case_file, 'r') as f:
        return yaml.safe_load(f)


def validate_keywords(response: str, expected: dict) -> dict:
    """验证关键词"""
    results = {
        'passed': True,
        'checks': []
    }
    
    # 检查应该包含的关键词
    if 'keywords_should_contain' in expected:
        for keyword in expected['keywords_should_contain']:
            found = keyword.lower() in response.lower()
            results['checks'].append({
                'type': 'should_contain',
                'keyword': keyword,
                'found': found
            })
            if not found:
                results['passed'] = False
    
    # 检查不应该包含的关键词
    if 'keywords_should_not_contain' in expected:
        for keyword in expected['keywords_should_not_contain']:
            found = keyword.lower() in response.lower()
            results['checks'].append({
                'type': 'should_not_contain',
                'keyword': keyword,
                'found': found
            })
            if found:
                results['passed'] = False
    
    return results


def validate_product_detection(response: str, expected: dict) -> dict:
    """验证产品识别"""
    results = {
        'passed': False,
        'detected_products': []
    }
    
    expected_product = expected.get('product_detection', {}).get('primary', '')
    
    # 产品关键词映射
    product_keywords = {
        'ConvoAI': ['convoai', '语音 agent', '对话式 ai', 'ai agent', 'asr', 'llm', 'tts'],
        'RTC SDK': ['rtc', '视频通话', 'video call', '实时音视频'],
        'RTM': ['rtm', '消息', '聊天', 'messaging', 'signaling'],
        'Cloud Recording': ['recording', '录制', '云录制', 'cloud recording'],
        'Token Server': ['token', 'accesstoken', 'rtc token']
    }
    
    # 检测响应中提到的产品
    for product, keywords in product_keywords.items():
        for keyword in keywords:
            if keyword.lower() in response.lower():
                results['detected_products'].append(product)
                break
    
    results['detected_products'] = list(set(results['detected_products']))
    
    # 检查是否识别出预期的主产品
    if expected_product:
        for keyword in product_keywords.get(expected_product, []):
            if keyword.lower() in response.lower():
                results['passed'] = True
                break
    
    return results


def validate_spec_output(response: str, expected: dict) -> dict:
    """验证规格输出"""
    results = {
        'passed': True,
        'fields': {}
    }
    
    # 规格字段模式
    field_patterns = {
        'scenario': r'场景[：:]\s*(.+)',
        'primary_product': r'主要产品[：:]\s*(.+)',
        'platform': r'平台[：:]\s*(.+)',
        'backend': r'服务端[：:]\s*(.+)',
        'asr': r'ASR[：:]\s*(.+)',
        'llm': r'LLM[：:]\s*(.+)',
        'tts': r'TTS[：:]\s*(.+)'
    }
    
    for field, pattern in field_patterns.items():
        match = re.search(pattern, response, re.IGNORECASE)
        if match:
            results['fields'][field] = match.group(1).strip()
        else:
            results['fields'][field] = None
    
    # 检查必要字段是否存在
    required_fields = expected.get('spec_fields', [])
    for field in required_fields:
        if field not in results['fields'] or results['fields'][field] is None:
            results['passed'] = False
    
    return results


def validate_code_generation(response: str, expected: dict) -> dict:
    """验证代码生成规则"""
    results = {
        'passed': True,
        'checks': []
    }
    
    # 检查 agent_rtc_uid 是否为字符串
    if 'agent_rtc_uid' in response:
        # 应该是 "0" 或其他字符串，不应该是数字
        bad_pattern = r'agent_rtc_uid["\']?\s*:\s*0[,\s}]'
        if re.search(bad_pattern, response):
            results['checks'].append({
                'rule': 'agent_rtc_uid_type',
                'passed': False,
                'message': 'agent_rtc_uid should be string "0", not int 0'
            })
            results['passed'] = False
        else:
            results['checks'].append({
                'rule': 'agent_rtc_uid_type',
                'passed': True
            })
    
    # 检查 remote_rtc_uids 是否为数组
    if 'remote_rtc_uids' in response:
        bad_pattern = r'remote_rtc_uids["\']?\s*:\s*"[^"]*"'
        if re.search(bad_pattern, response):
            results['checks'].append({
                'rule': 'remote_rtc_uids_type',
                'passed': False,
                'message': 'remote_rtc_uids should be array, not string'
            })
            results['passed'] = False
        else:
            results['checks'].append({
                'rule': 'remote_rtc_uids_type',
                'passed': True
            })
    
    return results


def validate_response(response: str, test_case_file: str) -> dict:
    """完整验证响应"""
    test_case = load_test_case(test_case_file)
    expected = test_case.get('expected', {})
    
    results = {
        'test_case': test_case.get('id', 'unknown'),
        'test_name': test_case.get('name', 'unknown'),
        'passed': True,
        'validations': {}
    }
    
    # 关键词验证
    results['validations']['keywords'] = validate_keywords(response, expected)
    if not results['validations']['keywords']['passed']:
        results['passed'] = False
    
    # 产品识别验证
    results['validations']['product_detection'] = validate_product_detection(response, expected)
    if not results['validations']['product_detection']['passed']:
        results['passed'] = False
    
    # 规格输出验证（如果预期）
    if expected.get('intake', {}).get('should_output_spec', False):
        results['validations']['spec_output'] = validate_spec_output(response, expected)
        if not results['validations']['spec_output']['passed']:
            results['passed'] = False
    
    # 代码生成验证（如果有代码）
    if '```' in response or 'def ' in response or 'function ' in response:
        results['validations']['code_generation'] = validate_code_generation(response, expected)
        if not results['validations']['code_generation']['passed']:
            results['passed'] = False
    
    return results


def main():
    parser = argparse.ArgumentParser(description='Validate agent response against test case')
    parser.add_argument('response_file', help='File containing agent response')
    parser.add_argument('test_case_file', help='Test case YAML file')
    parser.add_argument('--output', '-o', help='Output JSON file for results')
    
    args = parser.parse_args()
    
    # 读取响应
    with open(args.response_file, 'r') as f:
        response = f.read()
    
    # 验证
    results = validate_response(response, args.test_case_file)
    
    # 输出结果
    print(json.dumps(results, indent=2, ensure_ascii=False))
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
    
    # 返回状态码
    sys.exit(0 if results['passed'] else 1)


if __name__ == '__main__':
    main()
