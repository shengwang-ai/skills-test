#!/bin/bash
# voice-ai-integration-tests/scripts/run-tests.sh
# 执行所有测试用例

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TESTS_DIR="$(dirname "$SCRIPT_DIR")"
REPORT_DIR="$TESTS_DIR/reports/latest"

echo "=========================================="
echo "🧪 Voice AI Integration Skills Test Suite"
echo "=========================================="
echo ""

# 创建报告目录
mkdir -p "$REPORT_DIR"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
SUMMARY_FILE="$REPORT_DIR/${TIMESTAMP}_summary.md"

# 初始化摘要文件
cat > "$SUMMARY_FILE" << EOF
# Voice AI Integration Skills Test Report

**Generated:** $(date '+%Y-%m-%d %H:%M:%S')

## Test Results Summary

| Test Case | Status | Product Detection | Intake | Routing | Notes |
|-----------|--------|-------------------|--------|---------|-------|
EOF

# 统计变量
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# 遍历所有测试用例
for TEST_FILE in "$TESTS_DIR"/test-cases/case-*.yaml; do
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    TEST_NAME=$(basename "$TEST_FILE" .yaml)
    
    echo "------------------------------"
    echo "Running: $TEST_NAME"
    echo "------------------------------"
    
    # 解析测试用例
    USER_INPUT=$(python3 -c "
import yaml
with open('$TEST_FILE', 'r') as f:
    data = yaml.safe_load(f)
print(data.get('user_input', {}).get('message', ''))
")
    
    EXPECTED_PRODUCT=$(python3 -c "
import yaml
with open('$TEST_FILE', 'r') as f:
    data = yaml.safe_load(f)
print(data.get('expected', {}).get('product_detection', {}).get('primary', 'N/A'))
")
    
    echo "  📝 User Input: $USER_INPUT"
    echo "  🎯 Expected Product: $EXPECTED_PRODUCT"
    
    # 由于我们需要实际调用 agent，这里标记为需要手动执行
    # 在实际集成中，可以调用 OpenClaw API 来自动化执行
    
    # 创建测试任务记录
    TEST_REPORT_DIR="$REPORT_DIR/${TIMESTAMP}_${TEST_NAME}"
    mkdir -p "$TEST_REPORT_DIR"
    
    # 保存测试信息
    cat > "$TEST_REPORT_DIR/test-info.json" << EOF
{
    "test_case": "$TEST_NAME",
    "timestamp": "$(date -Iseconds)",
    "user_input": "$USER_INPUT",
    "expected_product": "$EXPECTED_PRODUCT",
    "status": "pending"
}
EOF
    
    # 在实际运行中，这里会调用 agent 并记录结果
    # 目前标记为需要手动执行
    
    echo "  ⏳ Test prepared (manual execution required)"
    echo "  📁 Report: $TEST_REPORT_DIR"
    echo ""
done

# 生成最终摘要
cat >> "$SUMMARY_FILE" << EOF

## Statistics

- **Total Tests:** $TOTAL_TESTS
- **Passed:** $PASSED_TESTS
- **Failed:** $FAILED_TESTS
- **Skipped:** 0

## How to Run Tests Manually

1. Start a coding agent session with voice-ai-integration skill loaded
2. Send the user input from each test case
3. Compare the agent's response against the expected behavior
4. Record results in the test report

## Test Cases

EOF

# 列出所有测试用例
for TEST_FILE in "$TESTS_DIR"/test-cases/case-*.yaml; do
    TEST_NAME=$(basename "$TEST_FILE" .yaml)
    USER_INPUT=$(python3 -c "
import yaml
with open('$TEST_FILE', 'r') as f:
    data = yaml.safe_load(f)
print(data.get('user_input', {}).get('message', ''))
")
    echo "- **$TEST_NAME**: \`$USER_INPUT\`" >> "$SUMMARY_FILE"
done

echo "=========================================="
echo "✅ Test suite prepared"
echo "📊 Summary: $SUMMARY_FILE"
echo "📁 Reports: $REPORT_DIR"
echo ""
echo "Next steps:"
echo "  1. Review test cases in test-cases/"
echo "  2. Run individual tests manually or via OpenClaw API"
echo "  3. Record results in reports/"
