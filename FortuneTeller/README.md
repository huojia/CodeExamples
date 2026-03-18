# 🎋 数字签筒 · AI算命小程序

一个结合传统中国签文与 Claude AI 的算命小程序。

## 功能

- 🎲 随机抽取传统签文（上上签到下下签）
- 🏷️ 按主题求签：综合运势、事业、感情、财运、健康、学业
- 🤖 Claude AI 实时流式解签，给出现代实用建议
- 🎨 传统风格 UI，摇签动画

## 运行

```bash
# 设置 API Key
export ANTHROPIC_API_KEY=your_key_here

# 安装依赖
pip install -r requirements.txt

# 启动
python app.py
```

访问 http://localhost:5000

## 技术栈

- **后端**: Python Flask
- **AI**: Anthropic Claude API（流式输出）
- **前端**: 原生 HTML/CSS/JS（无框架依赖）
