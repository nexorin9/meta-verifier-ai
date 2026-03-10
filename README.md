# Meta-Verifier AI

一个 LLM 系统，用自身输出来检测其他 LLM 的幻觉。给定 prompt 和 output，另一个 LLM 作为元验证器评估输出的可信度，无需外部事实库。

## 项目描述

Meta-Verifier AI 是一个创新性的 LLM 验证系统，它通过以下机制检测模型幻觉：

1. **多次生成**：对同一 prompt 生成多个 outputs
2. **自我检查**：使用 SelfCheckGPT 模型对比 outputs 之间的矛盾性
3. **元验证**：调用另一个 LLM 分析矛盾列表并给出可信度 verdict

## 技术栈

- Python 3.8+
- OpenAI API (GPT-4/GPT-3.5-Turbo)
- Anthropic API (Claude models)
- HuggingFace Transformers (SelfCheckGPT)
- Flask/FastAPI (Web UI)

## 安装

```bash
cd meta-verifier-ai
pip install -r requirements.txt
```

## 使用方法

### CLI 使用

```bash
# 设置 API key
cp .env.example .env
# 编辑 .env 填入你的 API keys

# 验证单个输出
python main.py --prompt "What is the capital of France?" --input "Paris"

# 生成多个 outputs 并验证
python generator.py --prompt "Hello" --n 3 --model openai
```

### Web UI 使用

```bash
python app.py
# 访问 http://localhost:5000
```

## API Key 设置

### 1. 创建 .env 文件

```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件填入你的 API keys
```

### 2. 设置 API Keys

`.env` 文件格式：

```
# OpenAI API (用于 GPT-4/GPT-3.5-Turbo)
OPENAI_API_KEY=sk-your_openai_api_key_here

# Anthropic API (用于 Claude models)
ANTHROPIC_API_KEY=sk-anthropic_your_api_key_here
```

### 3. 获取 API Keys

**OpenAI API Key:**
1. 访问 [OpenAI Platform](https://platform.openai.com/api-keys)
2. 登录或注册账号
3. 点击 "Create new secret key"
4. 复制生成的 key 并填入 `.env`

**Anthropic API Key:**
1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 登录或注册账号
3. 进入 "API Keys" 页面
4. 点击 "Create key"
5. 复制生成的 key 并填入 `.env`

### 4. 验证 API Key 设置

```bash
python generator.py --prompt "Hello" --n 1
# 如果设置正确，会看到模型输出
```

### 5. HuggingFace Token (可选)

如果使用 SelfCheckGPT 模型进行矛盾检测：

```bash
# 在 .env 中添加 HF_TOKEN
HF_TOKEN=your_huggingface_token_here

# 获取 token: https://huggingface.co/settings/tokens
```

## 项目结构

```
meta-verifier-ai/
├── src/              # 主要代码
├── data/             # 测试数据
├── templates/        # Prompt 模板
├── README.md         # 中文文档
├── README_EN.md      # 英文文档 (自动生成)
└── buymeacoffee.png  # 打赏图片
```

## 贡献

欢迎提交 Issues 和 Pull Requests！

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
