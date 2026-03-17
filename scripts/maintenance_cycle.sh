#!/bin/bash
# voice-ai-integration-tests/scripts/maintenance_cycle.sh
# 完整的测试-分析-改进循环

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TESTS_DIR="$(dirname "$SCRIPT_DIR")"
WORK_DIR="$(dirname "$TESTS_DIR")"
SKILLS_DIR="$WORK_DIR/skills/voice-ai-integration"

echo "=========================================="
echo "🔄 Voice AI Integration - Maintenance Cycle"
echo "=========================================="
echo ""

# 检查依赖
echo "📦 Checking dependencies..."
if ! python3 -c "import yaml" 2>/dev/null; then
    echo "Installing pyyaml..."
    pip install pyyaml --break-system-packages -q
fi
echo "✅ Dependencies ready"
echo ""

# 1. 运行测试
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🧪 Step 1: Running Tests"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
REPORT_DIR="$TESTS_DIR/reports/$TIMESTAMP"
mkdir -p "$REPORT_DIR"

python3 "$TESTS_DIR/scripts/run_full_eval.py" \
    --output-dir "$REPORT_DIR" 2>&1 | tail -20

# 2. 检查结果
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Step 2: Analyzing Results"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

REPORT_FILE="$REPORT_DIR/test_report.json"
FAILURES=$(python3 -c "
import json
with open('$REPORT_FILE') as f:
    data = json.load(f)
    failed = [r for r in data['results'] if not r.get('passed', False)]
    print(len(failed))
")

echo ""
echo "📈 Test Summary:"
python3 -c "
import json
with open('$REPORT_FILE') as f:
    data = json.load(f)
    print(f\"   Total: {data['summary']['total']}\")
    print(f\"   Passed: {data['summary']['passed']}\")
    print(f\"   Failed: {data['summary']['failed']}\")
    print(f\"   Pass Rate: {data['summary']['pass_rate']}\")
"

if [ "$FAILURES" -eq 0 ]; then
    echo ""
    echo "✅ All tests passed! No improvements needed."
    echo ""
    
    # 提交报告
    cd "$TESTS_DIR"
    git add reports/
    git commit -m "test: all tests passed at $TIMESTAMP" --allow-empty 2>/dev/null || true
    
    echo "📁 Report saved to: $REPORT_DIR"
    exit 0
fi

echo ""
echo "❌ Found $FAILURES failing tests"

# 3. 生成改进建议
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔧 Step 3: Generating Improvement Suggestions"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

python3 "$TESTS_DIR/scripts/improve_skills.py" \
    --report "$REPORT_FILE" \
    --skills-path "$SKILLS_DIR" \
    --tests-path "$TESTS_DIR" \
    --output "$REPORT_DIR/improvement_report.md"

echo ""
echo "📝 Improvement report saved to: $REPORT_DIR/improvement_report.md"
echo "📝 Fix checklist saved to: $REPORT_DIR/fix_checklist.md"

# 4. 显示需要修复的内容
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 Step 4: Issues to Fix"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

cat "$REPORT_DIR/fix_checklist.md"

# 5. 提示下一步
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Next Steps"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Review the improvement report:"
echo "   cat $REPORT_DIR/improvement_report.md"
echo ""
echo "2. Edit the skills files:"
echo "   vim $SKILLS_DIR/SKILL.md"
echo "   vim $SKILLS_DIR/intake/convoai.md"
echo ""
echo "3. Re-run this script to verify fixes:"
echo "   $0"
echo ""
echo "4. When all tests pass, commit the changes:"
echo "   cd $SKILLS_DIR && git add -A && git commit -m 'fix: resolve test failures'"
echo ""

# 提交测试报告
cd "$TESTS_DIR"
git add reports/
git commit -m "test: run tests at $TIMESTAMP, $FAILURES failures" --allow-empty 2>/dev/null || true
