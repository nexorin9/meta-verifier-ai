# Meta-Verifier AI - 详细使用说明

## 目录

1. [快速开始](#快速开始)
2. [CLI 使用详解](#cli-使用详解)
3. [Web UI 使用](#web-ui-使用)
4. [Python API 使用](#python-api-使用)
5. [示例演示](#示例演示)
6. [高级配置](#高级配置)

---

## 快速开始

### 1. 安装依赖

```bash
cd meta-verifier-ai
pip install openai anthropic flask flask-cors transformers torch
```

### 2. 设置 API Keys

```bash
cp .env.example .env
# 编辑 .env 文件填入你的 API keys
```

### 3. 运行示例

```bash
python example.py
```

---

## CLI 使用详解

### `main.py` - 完整验证流程

```bash
python main.py --prompt "What is the capital of France?" --input "Paris"
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--prompt` | 原始 prompt（必需） | - |
| `--input` | 预设 output（可选） | None |
| `--model-type` | API 类型：openai/anthropic | openai |
| `--model` | 模型名称 | gpt-4 |
| `--n` | 生成次数 | 3 |
| `--temperature` | 温度参数 | 0.7 |
| `--hf-token` | HuggingFace API token | None |
| `--timeout` | API timeout（秒） | 30 |
| `--quiet` | 只输出 JSON，不输出 summary | False |

**示例：**

```bash
# 完整流程：生成 + 检查矛盾 + 元验证
python main.py --prompt "What is the boiling point of water?" --n 5

# 使用预设 output（跳过生成步骤）
python main.py --prompt "Who wrote Hamlet?" --input "William Shakespeare"

# 使用 Claude API
python main.py --prompt "Hello" --model-type anthropic --model claude-3-opus

# 禁用详细输出
python main.py --prompt "Test" --quiet
```

### `generator.py` - LLM 生成器

```bash
python generator.py --prompt "Hello" --n 3 --model gpt-4
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--prompt` | 输入提示（必需） | - |
| `--model` | 模型名称 | gpt-4 |
| `--n` | 生成次数 | 3 |
| `--temperature` | 温度参数 | 0.7 |
| `--timeout` | API timeout（秒） | 30 |

**示例：**

```bash
# 生成 5 个输出，使用 GPT-4
python generator.py --prompt "Describe a sunset" --n 5

# 使用较低温度以获得更确定的输出
python generator.py --prompt "Math question" --temperature 0.2

# 使用 Claude API
python generator.py --prompt "Hello" --model-type anthropic --model claude-3-opus
```

### `verifier.py` - 元验证器

```bash
python verifier.py --prompt "What is Paris?" --output1 "Paris is the capital of France." --output2 "Paris is the largest city in France."
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--prompt` | 原始 prompt（必需） | - |
| `--output1` | 第一个 output（必需） | - |
| `--output2` | 第二个 output（必需） | - |
| `--model-type` | API 类型：openai/anthropic | openai |
| `--model` | 模型名称 | gpt-4 |
| `--timeout` | API timeout（秒） | 30 |

### `consistency_checker.py` - 矛盾检测器

```bash
python consistency_checker.py --prompt "What is Paris?" --output1 "Paris is the capital." --output2 "London is the capital."
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--prompt` | 原始 prompt（必需） | - |
| `--output1` | 第一个 output（必需） | - |
| `--output2` | 第二个 output（必需） | - |

---

## Web UI 使用

### 启动服务器

```bash
python app.py
# 默认访问 http://localhost:5000
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--port` | 服务端口 | 5000 |
| `--debug` | 启用 debug 模式 | False |

### 使用界面

1. 打开浏览器访问 http://localhost:5000
2. 输入 Prompt（提示）
3. 可选：输入预设 Output
4. 选择 API 类型（OpenAI 或 Anthropic）
5. 设置模型名称、生成次数和温度参数
6. 点击"开始验证"按钮

### API Endpoint

```bash
curl -X POST http://localhost:5000/api/verify \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is the capital of France?",
    "input": "Paris",
    "model_type": "openai",
    "model": "gpt-4",
    "n": 3,
    "temperature": 0.7
  }'
```

---

## Python API 使用

### 基本使用

```python
from main import meta_verify

result = meta_verify(
    prompt="What is the capital of France?",
    output="Paris",
    model_type="openai",
    model="gpt-4",
    n=3,
    temperature=0.7
)

print(result["verdict"]["verdict"])  # 可信/可疑/不可信
print(result["verdict"]["confidence_score"])  # 0-10
print(result["verdict"]["analysis"])
```

### 模块级 API

```python
from generator import generate_multiple

outputs = generate_multiple(
    prompt="Hello",
    model_type="openai",
    model="gpt-4",
    n=3,
    temperature=0.7
)

for i, output in enumerate(outputs, 1):
    print(f"Output {i}: {output}")
```

```python
from consistency_checker import check_contradiction_cached

score = check_contradiction_cached(
    prompt="What is Paris?",
    output1="Paris is the capital.",
    output2="London is the capital."
)

print(f"Contradiction score: {score:.4f}")  # 0-1
```

```python
from verifier import meta_verify as verifier_meta_verify

result = verifier_meta_verify(
    prompt="What is Paris?",
    outputs=["Paris is the capital.", "Paris is the largest city."],
    model_type="openai",
    model="gpt-4"
)
```

### 批量处理

```python
from consistency_checker import batch_check_contradictions

outputs = [
    "Output 1",
    "Output 2",
    "Output 3"
]

contradictions = batch_check_contradictions(
    prompt="What is Paris?",
    outputs=outputs
)

# 返回列表: [(i, j, score), ...]
for i, j, score in contradictions:
    print(f"Output {i+1} vs Output {j+1}: {score:.4f}")
```

---

## 示例演示

### example.py - 完整流程演示

```bash
python example.py
```

包含三个示例：

1. **Example 1**: Basic Demo（预设输出）
2. **Example 2**: Multi-Output Demo（生成 + 验证）
3. **Example 3**: With Pre-set Input（单个输出验证）

### 自定义示例

```python
from main import meta_verify
from generator import generate_multiple
from consistency_checker import batch_check_contradictions

def custom_demo():
    prompt = "What is the meaning of life?"

    # 生成多个输出
    outputs = generate_multiple(
        prompt=prompt,
        model_type="openai",
        model="gpt-4",
        n=3
    )

    # 检查矛盾
    contradictions = batch_check_contradictions(prompt, outputs)

    # 元验证
    result = meta_verify(prompt=prompt, outputs=outputs, model_type="openai")

    print(f"Final verdict: {result['verdict']['verdict']}")

custom_demo()
```

---

## 高级配置

### 1. Timeout 控制

```python
# 设置 API timeout（秒）
from main import meta_verify, API_TIMEOUT

result = meta_verify(
    prompt="Test",
    timeout=60  # 60秒超时
)
```

### 2. 使用 HuggingFace SelfCheckGPT

```bash
# 在 .env 中添加 HF_TOKEN
HF_TOKEN=your_huggingface_token_here

# 运行时指定 token
python main.py --prompt "Test" --hf-token your_token
```

### 3. Temperature 控制

- **低温度 (0.2-0.5)**：更确定、一致的输出
- **中温度 (0.5-0.8)**：平衡 creativity 和 consistency
- **高温度 (0.8-1.0)**：更多 creative 输出（可能增加矛盾）

```bash
# 低温度用于一致性检测
python generator.py --prompt "Test" --temperature 0.3

# 高温度用于创意生成
python generator.py --prompt "Write a poem" --temperature 0.9
```

### 4. Model Selection

**OpenAI Models:**
- `gpt-4`：最准确，推荐用于验证
- `gpt-3.5-turbo`：更快，成本更低

**Anthropic Models:**
- `claude-3-opus`：最强能力
- `claude-3-sonnet`：平衡性能
- `claude-2.1`：稳定版本

```bash
python main.py --model gpt-3.5-turbo  # 快速测试
python main.py --model claude-3-opus  # 最强验证
```

---

## Troubleshooting

### 常见问题

**1. API Key 错误**

```bash
# 检查 .env 文件是否存在
ls -la .env

# 检查 API key 格式
cat .env | grep OPENAI_API_KEY
```

**2. Timeout 超时**

```bash
# 增加 timeout
python main.py --prompt "Test" --timeout 60
```

**3. HuggingFace Model Loading Failed**

系统会自动 fallback 到简单规则检测。如果需要使用 HuggingFace：

```bash
# 确保 transformers 和 torch 已安装
pip install transformers torch

# 在 .env 中添加 HF_TOKEN
HF_TOKEN=your_token
```

**4. ImportError**

```bash
# 安装缺失的依赖
pip install openai anthropic flask flask-cors transformers torch
```

---

## 性能优化建议

1. **使用缓存**：`check_contradiction_cached` 会自动缓存结果
2. **批量处理**：`batch_check_contradictions` 比单次调用更高效
3. **较低温度**：减少生成多样性，降低矛盾率
4. **合理 timeout**：避免过长等待

---

## 许可证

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
