#!/bin/bash
# voice-ai-integration-tests/scripts/init_repos.sh
# 初始化 Git 仓库并配置持续维护环境

set -e

echo "=========================================="
echo "🔧 Voice AI Integration - Repository Setup"
echo "=========================================="
echo ""

# 配置
SKILLS_REPO_URL="${SKILLS_REPO_URL:-https://github.com/Shengwang-Community/skills.git}"
TESTS_REPO_URL="${TESTS_REPO_URL:-}"  # 可选，如果测试仓库已存在

WORK_DIR="${WORK_DIR:-$HOME/.openclaw/workspace}"
SKILLS_DIR="$WORK_DIR/voice-ai-integration"
TESTS_DIR="$WORK_DIR/voice-ai-integration-tests"

# 1. 克隆或初始化 Skills 仓库
echo "📁 Setting up Skills repository..."
if [ -d "$SKILLS_DIR/.git" ]; then
    echo "   ✓ Skills repo already exists, pulling latest..."
    cd "$SKILLS_DIR"
    git pull
else
    echo "   Cloning from $SKILLS_REPO_URL..."
    git clone --depth 1 "$SKILLS_REPO_URL" "$SKILLS_DIR" 2>/dev/null || {
        echo "   Creating new repository..."
        mkdir -p "$SKILLS_DIR"
        cd "$SKILLS_DIR"
        git init
        git branch -M main
    }
fi
echo ""

# 2. 初始化测试仓库
echo "📁 Setting up Tests repository..."
if [ -n "$TESTS_REPO_URL" ]; then
    if [ -d "$TESTS_DIR/.git" ]; then
        echo "   ✓ Tests repo already exists, pulling latest..."
        cd "$TESTS_DIR"
        git pull
    else
        echo "   Cloning from $TESTS_REPO_URL..."
        git clone "$TESTS_REPO_URL" "$TESTS_DIR"
    fi
else
    echo "   Initializing new tests repository..."
    mkdir -p "$TESTS_DIR"
    cd "$TESTS_DIR"
    git init
    git branch -M main
fi
echo ""

# 3. 配置 Git 用户
echo "👤 Configuring Git user..."
git config --global user.name "${GIT_USER_NAME:-OpenClaw Agent}"
git config --global user.email "${GIT_USER_EMAIL:-agent@openclaw.ai}"
echo ""

# 4. 创建/更新 .gitignore
echo "📝 Creating .gitignore files..."

cat > "$SKILLS_DIR/.gitignore" << 'EOF'
# Python
__pycache__/
*.py[cod]
*.so
.Python
.env
venv/
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Node
node_modules/

# Logs
*.log
EOF

cat > "$TESTS_DIR/.gitignore" << 'EOF'
# Python
__pycache__/
*.py[cod]
*.so
.Python
.env
venv/
.venv/

# Test reports (keep structure)
reports/latest/*
!reports/latest/.gitkeep

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
EOF
echo ""

# 5. 提交初始状态
echo "📦 Committing initial state..."

cd "$SKILLS_DIR"
git add -A
git commit -m "chore: initial commit" --allow-empty 2>/dev/null || true

cd "$TESTS_DIR"
git add -A
git commit -m "chore: initial commit with test framework" --allow-empty 2>/dev/null || true
echo ""

# 6. 配置 GitHub Secrets（提示用户）
echo "🔐 GitHub Secrets Configuration Required"
echo "=========================================="
echo ""
echo "For the Skills repository, add these secrets:"
echo "  - TESTS_REPO_TOKEN: GitHub token with access to tests repo"
echo ""
echo "For the Tests repository, add these secrets:"
echo "  - SKILLS_REPO_TOKEN: GitHub token with access to skills repo"
echo ""
echo "To add secrets:"
echo "  1. Go to repo Settings > Secrets and variables > Actions"
echo "  2. Click 'New repository secret'"
echo "  3. Add the required tokens"
echo ""

# 7. 创建维护脚本
echo "📜 Creating maintenance scripts..."

cat > "$WORK_DIR/run_tests_and_improve.sh" << 'MAINTAIN'
#!/bin/bash
# run_tests_and_improve.sh - 执行测试并改进 skills

set -e

WORK_DIR="${WORK_DIR:-$HOME/.openclaw/workspace}"
TESTS_DIR="$WORK_DIR/voice-ai-integration-tests"
SKILLS_DIR="$WORK_DIR/voice-ai-integration"

echo "🧪 Running tests..."
cd "$TESTS_DIR"
python3 scripts/run_full_eval.py --output-dir "reports/$(date +%Y%m%d_%H%M%S)"

# 检查是否有失败
LATEST_REPORT=$(ls -td reports/*/ | head -1)test_report.json
FAILURES=$(python3 -c "
import json
with open('$LATEST_REPORT') as f:
    data = json.load(f)
    failed = [r for r in data['results'] if not r.get('passed', False)]
    print(len(failed))
")

if [ "$FAILURES" -gt 0 ]; then
    echo ""
    echo "❌ Found $FAILURES failing tests"
    echo ""
    echo "📊 Failure details:"
    python3 -c "
import json
with open('$LATEST_REPORT') as f:
    data = json.load(f)
    for r in data['results']:
        if not r.get('passed', False):
            print(f\"  - {r['test_id']}: {r['test_name']}\")
            if r.get('validations'):
                for name, v in r['validations'].items():
                    if not v.get('passed', True):
                        print(f\"    ❌ {name}\")
    "
    echo ""
    echo "🔧 Please review the skills and fix the issues"
    echo "   Skills location: $SKILLS_DIR"
else
    echo ""
    echo "✅ All tests passed!"
fi

# 提交测试报告
cd "$TESTS_DIR"
git add reports/
git commit -m "test: run tests at $(date +%Y-%m-%d\ %H:%M)" --allow-empty 2>/dev/null || true

echo ""
echo "📁 Test report saved to: $LATEST_REPORT"
MAINTAIN

chmod +x "$WORK_DIR/run_tests_and_improve.sh"
echo ""

# 完成
echo "=========================================="
echo "✅ Repository setup complete!"
echo "=========================================="
echo ""
echo "📁 Skills repository: $SKILLS_DIR"
echo "📁 Tests repository: $TESTS_DIR"
echo ""
echo "🚀 Next steps:"
echo "   1. Push repositories to GitHub"
echo "   2. Configure GitHub secrets"
echo "   3. Run: $WORK_DIR/run_tests_and_improve.sh"
