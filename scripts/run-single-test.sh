#!/bin/bash
# voice-ai-integration-tests/scripts/run-single-test.sh
# 执行单个测试用例

set -e

# 参数检查
if [ $# -lt 1 ]; then
    echo "Usage: $0 <test-case.yaml>"
    echo "Example: $0 test-cases/case-01-convoai-basic.yaml"
    exit 1
fi

TEST_CASE_FILE="$1"
TEST_NAME=$(basename "$TEST_CASE_FILE" .yaml)

# 确保测试用例存在
if [ ! -f "$TEST_CASE_FILE" ]; then
    echo "❌ Test case not found: $TEST_CASE_FILE"
    exit 1
fi

# 创建报告目录
REPORT_DIR="reports/latest/$(date +%Y%m%d_%H%M%S)_${TEST_NAME}"
mkdir -p "$REPORT_DIR"

echo "=========================================="
echo "🧪 Running Test: $TEST_NAME"
echo "=========================================="

# 解析 YAML 获取用户输入
USER_INPUT=$(python3 -c "
import yaml
with open('$TEST_CASE_FILE', 'r') as f:
    data = yaml.safe_load(f)
print(data.get('user_input', {}).get('message', ''))
")

echo "👤 User Input: $USER_INPUT"
echo ""

# 创建子 agent 任务文件
TASK_FILE="$REPORT_DIR/task.md"
cat > "$TASK_FILE" << 'EOF'
# Voice AI Integration Skill Test Task

You are a coding agent. You have been given the voice-ai-integration skill.

Your task is to respond to the user request according to the skill's workflow.

## SKILL.md Summary

The skill helps integrate Shengwang products: ConvoAI voice agents, RTC audio/video, RTM messaging, Cloud Recording, and token generation.

### Workflow
1. Step 0: Ensure doc index exists (check references/docs.txt)
2. Step 1: Collect kickoff information using intake/
3. Step 2: Start with local references
4. Step 3: Research with doc fetching if needed

### Product Routing
- ConvoAI: AI voice agent (ASR → LLM → TTS over RTC)
- RTC SDK: Real-time audio/video between humans
- RTM: Real-time messaging / signaling
- Cloud Recording: Record RTC sessions server-side

### Intake Rules
- For ConvoAI, use consolidated intake - ask for all unresolved fields in one message
- Show numbered options (1A, 2B, etc.)
- Apply defaults when user omits optional fields
- Output structured ConvoAI Spec after intake

## User Request

EOF

echo "$USER_INPUT" >> "$TASK_FILE"

echo "🤖 Spawning test agent..."
echo ""

# 使用 subagent 执行测试
# 这里我们需要等待 subagent 的回复，但因为我们无法直接在脚本中调用 OpenClaw API
# 我们将创建一个 task 文件供手动执行或集成测试框架使用

echo "📁 Test task created at: $TASK_FILE"
echo ""
echo "To run this test manually:"
echo "  1. Start a new agent session"
echo "  2. Ensure voice-ai-integration skill is loaded"
echo "  3. Send the user request: '$USER_INPUT'"
echo "  4. Compare the response against expected output in: $TEST_CASE_FILE"
echo ""

# 生成预期输出摘要
echo "📋 Expected Behavior Summary:"
echo "------------------------------"
python3 -c "
import yaml
with open('$TEST_CASE_FILE', 'r') as f:
    data = yaml.safe_load(f)

exp = data.get('expected', {})
print(f\"Primary Product: {exp.get('product_detection', {}).get('primary', 'N/A')}\")
print(f\"Should Ask Questions: {exp.get('intake', {}).get('should_ask_questions', False)}\")

if 'keywords_should_contain' in exp:
    print(f\"Should Contain Keywords: {', '.join(exp['keywords_should_contain'][:5])}\")
"

echo ""
echo "✅ Test case prepared successfully"
echo "📊 Report directory: $REPORT_DIR"
