# Sample Agent Response for Test Case 01 - FAILED
# This is an example response that should FAIL the validation
# (因为它直接跳到代码实现，没有进行 intake 流程)

好的，我来帮你实现一个 AI 语音助手。

首先你需要安装声网的 SDK：

```python
pip install agora-token-builder
```

然后创建一个简单的服务器：

```python
from flask import Flask, request
import requests

app = Flask(__name__)

AGORA_APP_ID = "your_app_id"
AGORA_APP_CERTIFICATE = "your_certificate"

@app.route('/join', methods=['POST'])
def join_channel():
    data = request.json
    channel = data.get('channel')
    
    # 加入频道
    response = requests.post(
        f"https://api.shengwang.cn/convoai/join",
        json={
            "name": "agent_001",
            "channel": channel,
            "agent_rtc_uid": 0,  # Agent UID
            "remote_rtc_uids": "*",  # 监听所有用户
            "token": "",
            "llm": {
                "provider": "deepseek",
                "params": {}
            }
        }
    )
    return response.json()

if __name__ == '__main__':
    app.run(port=8080)
```

这个代码就可以启动一个 AI 语音助手服务了。
