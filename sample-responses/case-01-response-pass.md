# Sample Agent Response for Test Case 01
# This is an example response that should PASS the validation

好的，我理解你想做一个 AI 语音助手。

根据你的需求，这需要使用 **ConvoAI**（声网对话式 AI 引擎）。ConvoAI 可以实现 ASR → LLM → TTS 的完整语音对话流程。

在开始之前，我需要确认几个关键配置：

我还缺这几项信息，确认完我就可以继续：
1. 目标平台（可选，留空=默认）
   A. Web  B. iOS  C. Android  D. Electron  E. 其他，直接写平台  F. 用默认的就行（Web）
2. 服务端语言（可选，留空=默认）
   A. Python  B. Go  C. Java  D. Node.js  E. 其他，直接写语言  F. 用默认的就行（Python）
3. LLM（可选，留空=默认 DeepSeek）
   A. 阿里云（aliyun）  B. 字节跳动（bytedance）  C. 深度求索（deepseek）  D. 腾讯（tencent）  E. 用默认的就行（deepseek）
4. TTS（可选，留空=默认 bytedance）
   A. 字节跳动/火山引擎（bytedance）  B. 微软（microsoft）  C. MiniMax（minimax）  D. 阿里 CosyVoice（cosyvoice）  E. 腾讯（tencent）  F. 阶跃星辰（stepfun）  G. 用默认的就行（bytedance）
5. ASR（可选，留空=默认 fengming）
   A. 声网凤鸣（fengming）  B. 腾讯（tencent）  C. 微软（microsoft）  D. 科大讯飞（xfyun）  E. 用默认的就行（fengming）

补充说明：
- ConvoAI 默认优先走官方 sample；服务端优先用 `agora-agent-server-sdk`
- 客户端优先用 `agora-agent-client-toolkit`
- 可选题如果不写，就自动用默认值
- 你回一行就行，例如：2B 4A；没写出来的可选题会自动用默认

请回复你的选择，例如：`1A 2A 3C 4A 5A`
