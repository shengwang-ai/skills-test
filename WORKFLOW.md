# 持续维护工作流程

## 概述

本文档描述如何持续维护 `voice-ai-integration` 技能和测试框架。

---

## 🏗️ 初始设置

### 1. 初始化仓库

```bash
# 运行初始化脚本
cd ~/.openclaw/workspace/skills/voice-ai-integration-tests
chmod +x scripts/init_repos.sh
./scripts/init_repos.sh
```

### 2. 推送到 GitHub

```bash
# 创建 GitHub 仓库（如果还没有）
# 然后添加远程仓库并推送

# Skills 仓库
cd ~/.openclaw/workspace/skills/voice-ai-integration
git remote add origin https://github.com/YOUR_ORG/voice-ai-integration.git
git push -u origin main

# Tests 仓库
cd ~/.openclaw/workspace/voice-ai-integration-tests
git remote add origin https://github.com/YOUR_ORG/voice-ai-integration-tests.git
git push -u origin main
```

### 3. 配置 GitHub Secrets

在两个仓库的 Settings > Secrets and variables > Actions 中添加：

| 仓库 | Secret 名称 | 用途 |
|------|------------|------|
| Skills | `TESTS_REPO_TOKEN` | 触发测试仓库的 workflow |
| Tests | `SKILLS_REPO_TOKEN` | 访问 skills 仓库 |

---

## 🔄 日常维护流程

### 方式一：自动触发（推荐）

当你修改 Skills 并 push 到 GitHub 时，CI 会自动：
1. 触发测试仓库运行测试
2. 生成测试报告
3. 如果有失败，创建 Issue

### 方式二：手动执行

```bash
# 1. 运行测试
cd ~/.openclaw/workspace
./run_tests_and_improve.sh

# 2. 如果有失败，分析并生成改进建议
python3 voice-ai-integration-tests/scripts/improve_skills.py \
    --report voice-ai-integration-tests/reports/latest/test_report.json \
    --output improvement_report.md

# 3. 查看改进建议
cat improvement_report.md

# 4. 修改 Skills
# 根据 improvement_report.md 中的建议修改 skills/voice-ai-integration/

# 5. 提交改进
cd ~/.openclaw/workspace/skills/voice-ai-integration
git add -A
git commit -m "fix: improve product detection based on test failures"
git push

# 6. 重复步骤 1-5 直到所有测试通过
```

---

## 📋 维护检查清单

### 每日检查
- [ ] 查看测试报告（如果有自动运行）
- [ ] 处理新的失败测试 Issue

### 每周检查
- [ ] 运行完整测试套件
- [ ] 回顾改进报告
- [ ] 更新测试用例（如果有新场景）

### 每月检查
- [ ] 检查 Skills 文档是否最新
- [ ] 对比官方文档更新
- [ ] 评估测试覆盖率

---

## 🛠️ 常见维护任务

### 添加新测试用例

```bash
# 1. 创建测试用例文件
cat > voice-ai-integration-tests/test-cases/case-09-new-scenario.yaml << 'EOF'
id: case-09-new-scenario
name: New Scenario Test
description: 测试描述

user_input:
  message: "用户输入"
  language: zh

expected:
  product_detection:
    primary: ConvoAI
    
  keywords_should_contain:
    - "关键词1"
EOF

# 2. 运行新测试验证
python3 voice-ai-integration-tests/scripts/eval_runner.py \
    --test-case voice-ai-integration-tests/test-cases/case-09-new-scenario.yaml

# 3. 提交
cd voice-ai-integration-tests
git add test-cases/case-09-new-scenario.yaml
git commit -m "test: add new scenario test case"
git push
```

### 更新 Skills 文档

```bash
# 1. 编辑 SKILL.md 或 references/
vim skills/voice-ai-integration/SKILL.md

# 2. 运行测试验证更改
python3 voice-ai-integration-tests/scripts/run_full_eval.py

# 3. 如果测试通过，提交
cd skills/voice-ai-integration
git add -A
git commit -m "docs: update SKILL.md with new routing rules"
git push
```

### 修复失败的测试

```bash
# 1. 查看失败详情
cat voice-ai-integration-tests/reports/latest/test_report.md

# 2. 生成改进建议
python3 voice-ai-integration-tests/scripts/improve_skills.py \
    --report reports/latest/test_report.json \
    --output improvement_report.md

# 3. 根据建议修改
cat improvement_report.md
# 按照建议修改 skills/voice-ai-integration/ 中的文件

# 4. 验证修复
python3 voice-ai-integration-tests/scripts/run_full_eval.py

# 5. 提交修复
git add -A
git commit -m "fix: resolve test failures for product detection"
git push
```

---

## 🤖 自动化建议

### Cron 定时任务

```bash
# 添加到 crontab
crontab -e

# 每天早上 8 点运行测试
0 8 * * * cd /root/.openclaw/workspace && ./run_tests_and_improve.sh >> /var/log/voice-ai-tests.log 2>&1
```

### GitHub Actions 定时运行

已在 `.github/workflows/test-skills.yml` 中配置：
```yaml
schedule:
  - cron: '0 0 * * *'  # UTC 0:00 = 北京时间 8:00
```

---

## 📊 监控指标

定期检查以下指标：

| 指标 | 目标 | 检查方式 |
|------|------|---------|
| 测试通过率 | ≥ 95% | 查看测试报告 |
| 产品识别准确率 | ≥ 95% | 分析 product_detection 验证 |
| Intake 完整性 | ≥ 90% | 分析 intake_flow 验证 |
| 代码规范符合率 | ≥ 90% | 分析 code_generation 验证 |

---

## 🔧 故障排查

### Q: 测试全部失败
检查 skills 是否正确安装：
```bash
ls -la ~/.openclaw/workspace/skills/voice-ai-integration/SKILL.md
```

### Q: CI 不触发
检查 GitHub Secrets 是否配置正确

### Q: 改进建议不准确
手动分析失败原因：
```bash
cat reports/latest/test_report.json | jq '.results[] | select(.passed == false)'
```

---

## 📝 维护日志模板

每次维护后，记录到 `MAINTENANCE_LOG.md`：

```markdown
## 2026-03-17

### 执行的测试
- 运行了 8 个测试用例
- 7 通过, 1 失败

### 发现的问题
- case-03-rtc-video-call: RTC 识别不够明确

### 采取的行动
- 更新了 SKILL.md 中的产品路由关键词
- 添加了 "视频通话" 到 RTC 触发词

### 结果
- 重新运行测试，全部通过

### 下一步
- 监控后续测试结果
- 考虑添加更多边界测试用例
```
