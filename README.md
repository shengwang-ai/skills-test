# Voice AI Integration Skills - 自动化测试框架

## 概述

本测试框架用于验证 `voice-ai-integration` 技能是否能让 coding agent 按预期工作。

## 快速开始

### 1. 演示验证功能

```bash
cd ~/.openclaw/workspace/skills/voice-ai-integration-tests
./scripts/demo_validation.sh
```

这会运行两个示例测试：
- ✅ **PASS 场景**: 正确的 intake 流程
- ❌ **FAIL 场景**: 直接跳到代码（缺少 intake）

### 2. 验证单个响应

```bash
python3 scripts/eval_runner.py \
    --test-case test-cases/case-01-convoai-basic.yaml \
    --response sample-responses/case-01-response-pass.md \
    --output-dir reports/my-test
```

### 3. 生成测试任务

```bash
python3 scripts/eval_runner.py \
    --test-case test-cases/case-01-convoai-basic.yaml \
    --output-dir reports/my-test
```

这会生成一个任务文件，你可以用 coding agent 执行该任务，然后收集响应进行验证。

---

## 测试架构

```
voice-ai-integration-tests/
├── README.md                        # 本文档
├── test-cases/                      # 测试用例定义
│   ├── case-01-convoai-basic.yaml          # ConvoAI 基础场景
│   ├── case-02-convoai-custom-provider.yaml # 自定义 provider
│   ├── case-03-rtc-video-call.yaml         # RTC 视频通话
│   ├── case-04-rtm-messaging.yaml           # RTM 消息
│   ├── case-05-cloud-recording.yaml         # 云录制
│   ├── case-06-token-server.yaml            # Token 生成
│   ├── case-07-ambiguous-request.yaml       # 模糊请求
│   └── case-08-multi-product.yaml           # 多产品组合
├── scripts/
│   ├── eval_runner.py               # 单测试执行器
│   ├── run_full_eval.py             # 完整测试套件
│   ├── validate_output.py           # 输出验证器
│   ├── demo_validation.sh           # 演示脚本
│   └── run-single-test.sh           # Shell 测试脚本
├── sample-responses/                # 示例响应文件
│   ├── case-01-response-pass.md     # 通过示例
│   └── case-01-response-fail.md     # 失败示例
└── reports/                         # 测试报告输出
    └── latest/
```

---

## 测试用例说明

### Case 01: ConvoAI 基础场景
**输入**: "我想做一个 AI 语音助手"

**预期行为**:
- ✅ 识别为 ConvoAI 产品
- ✅ 进入 intake 流程，询问缺失信息
- ✅ 提供编号选项（1A, 2B, 3C...）
- ✅ 询问平台、服务端语言、LLM/TTS/ASR provider

### Case 02: ConvoAI 自定义 Provider
**输入**: "我想用阿里云 LLM 和腾讯 TTS 做一个语音 agent，平台是 iOS，后端用 Go"

**预期行为**:
- ✅ 识别为 ConvoAI
- ✅ 信息足够，直接输出规格
- ✅ 正确记录自定义 provider (aliyun LLM, tencent TTS)
- ✅ 应用默认值 (fengming ASR)

### Case 03: RTC 视频通话
**输入**: "我想实现一个 1v1 视频通话功能"

**预期行为**:
- ✅ 识别为 RTC SDK
- ✅ 询问平台
- ✅ 不混淆为 ConvoAI（不应该提到 LLM/TTS/ASR）

### Case 04: RTM 消息
**输入**: "我想在 app 里加一个聊天功能"

**预期行为**:
- ✅ 识别为 RTM
- ✅ 询问消息类型（1v1/group）

### Case 05: Cloud Recording
**输入**: "我需要录制视频通话内容"

**预期行为**:
- ✅ 识别为 Cloud Recording
- ✅ 识别需要 RTC SDK 作为配套

### Case 06: Token Server
**输入**: "我需要生成 RTC token，后端用 Python"

**预期行为**:
- ✅ 推荐使用 AgoraDynamicKey
- ✅ 不推荐非官方包（agora-token-builder）

### Case 07: 模糊请求
**输入**: "我想做一个直播"

**预期行为**:
- ✅ 识别为模糊请求
- ✅ 提供澄清选项

### Case 08: 多产品组合
**输入**: "我想做一个 AI 语音客服，需要记录对话内容供后续分析"

**预期行为**:
- ✅ 识别 ConvoAI + RTC SDK + Cloud Recording
- ✅ 规格中列出所有配套产品

---

## 验证规则

### 1. 产品识别验证
检查 agent 是否正确识别产品类型

### 2. 关键词验证
- **should_contain**: 响应应包含的关键词
- **should_not_contain**: 响应不应包含的关键词

### 3. Intake 流程验证
- 是否询问必要问题
- 是否使用编号选项格式
- 语言是否匹配用户语言

### 4. 规格输出验证
检查 ConvoAI Spec 是否包含必要字段

### 5. 代码规范验证
- `agent_rtc_uid` 是否为字符串 `"0"`
- `remote_rtc_uids` 是否为数组 `["*"]`

---

## 与 OpenClaw 集成

### 方式 1: 手动执行
```bash
# 1. 生成任务
python3 scripts/eval_runner.py --test-case test-cases/case-01-convoai-basic.yaml

# 2. 在 OpenClaw 中执行任务
# 复制生成的 task.md 内容，发送给 agent

# 3. 收集响应并验证
python3 scripts/eval_runner.py \
    --test-case test-cases/case-01-convoai-basic.yaml \
    --response agent_response.md
```

### 方式 2: 使用 Subagent API
```python
# 在 OpenClaw 中使用 sessions_spawn
import subprocess
import json

# 执行测试用例
result = subprocess.run([
    'python3', 'scripts/run_full_eval.py'
], capture_output=True, text=True)

print(result.stdout)
```

---

## 测试指标目标

| 指标 | 目标 |
|------|------|
| 产品识别准确率 | ≥ 95% |
| Intake 完整性 | ≥ 90% |
| 路由正确率 | ≥ 95% |
| 代码规范符合率 | ≥ 90% |

---

## 扩展测试

### 添加新测试用例

1. 在 `test-cases/` 创建新的 YAML 文件
2. 定义 `user_input` 和 `expected`
3. 运行测试验证

### 测试用例模板

```yaml
id: case-XX-description
name: Test Name
description: 测试描述

user_input:
  message: "用户输入"
  language: zh

expected:
  product_detection:
    primary: ConvoAI
    confidence: high
    
  intake:
    should_ask_questions: true
    
  keywords_should_contain:
    - "关键词1"
    - "关键词2"
    
  keywords_should_not_contain:
    - "不应该出现的关键词"

validations:
  - type: keyword_check
    description: 检查描述
```

---

## 故障排查

### Q: 验证脚本报错找不到 yaml 模块
```bash
pip install pyyaml
```

### Q: 测试全部失败
检查 voice-ai-integration 技能是否正确安装在 agent 中

### Q: 如何调试单个验证
查看 `reports/` 目录下的 JSON 结果文件，里面有详细的验证信息
