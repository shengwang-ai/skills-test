#!/bin/bash
# voice-ai-integration-tests/scripts/demo_validation.sh
# 演示验证功能

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TESTS_DIR="$(dirname "$SCRIPT_DIR")"

echo "=========================================="
echo "🎯 Voice AI Integration - Validation Demo"
echo "=========================================="
echo ""

# 检查依赖
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found"
    exit 1
fi

# 安装依赖
echo "📦 Checking dependencies..."
pip3 install pyyaml -q 2>/dev/null || true
echo "✅ Dependencies ready"
echo ""

# 创建输出目录
mkdir -p "$TESTS_DIR/reports/demo"

# 测试用例文件
TEST_CASE="$TESTS_DIR/test-cases/case-01-convoai-basic.yaml"

echo "🧪 Test Case: case-01-convoai-basic"
echo ""

# 测试通过场景
echo "=========================================="
echo "📝 Test 1: PASS scenario"
echo "=========================================="
RESPONSE_FILE="$TESTS_DIR/sample-responses/case-01-response-pass.md"

python3 "$SCRIPT_DIR/eval_runner.py" \
    --test-case "$TEST_CASE" \
    --response "$RESPONSE_FILE" \
    --output-dir "$TESTS_DIR/reports/demo"

echo ""

# 测试失败场景
echo "=========================================="
echo "📝 Test 2: FAIL scenario"
echo "=========================================="
RESPONSE_FILE="$TESTS_DIR/sample-responses/case-01-response-fail.md"

python3 "$SCRIPT_DIR/eval_runner.py" \
    --test-case "$TEST_CASE" \
    --response "$RESPONSE_FILE" \
    --output-dir "$TESTS_DIR/reports/demo"

echo ""
echo "=========================================="
echo "✅ Demo completed"
echo "📁 Reports saved to: $TESTS_DIR/reports/demo"
echo "=========================================="
