# Meta-Verifier AI

A LLM system that uses its own outputs to detect hallucinations in other LLMs. Given a prompt and output, another LLM acts as a meta-verifier to assess the output's credibility without requiring an external fact database.

## Project Description

Meta-Verifier AI is an innovative LLM verification system that detects model hallucinations through the following mechanisms:

1. **Multiple Generation**: Generates multiple outputs for the same prompt
2. **Self-Check**: Uses SelfCheckGPT model to compare outputs and identify contradictions
3. **Meta Verification**: Calls another LLM to analyze the contradiction list and provide a credibility verdict

## Tech Stack

- Python 3.8+
- OpenAI API (GPT-4/GPT-3.5-Turbo)
- Anthropic API (Claude models)
- HuggingFace Transformers (SelfCheckGPT)
- Flask/FastAPI (Web UI)

## Installation

```bash
cd meta-verifier-ai
pip install -r requirements.txt
```

## Usage

### CLI Usage

```bash
# Set API key
cp .env.example .env
# Edit .env to fill in your API keys

# Verify a single output
python main.py --prompt "What is the capital of France?" --input "Paris"

# Generate multiple outputs and verify
python generator.py --prompt "Hello" --n 3 --model openai
```

### Web UI Usage

```bash
python app.py
# Visit http://localhost:5000
```

## API Key Setup

### 1. Create .env File

```bash
# Copy the example file
cp .env.example .env

# Edit .env to fill in your API keys
```

### 2. Set API Keys

`.env` file format:

```
# OpenAI API (for GPT-4/GPT-3.5-Turbo)
OPENAI_API_KEY=sk-your_openai_api_key_here

# Anthropic API (for Claude models)
ANTHROPIC_API_KEY=sk-anthropic_your_api_key_here
```

### 3. Get API Keys

**OpenAI API Key:**
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Log in or register an account
3. Click "Create new secret key"
4. Copy the generated key and fill it into `.env`

**Anthropic API Key:**
1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Log in or register an account
3. Go to "API Keys" page
4. Click "Create key"
5. Copy the generated key and fill it into `.env`

### 4. Verify API Key Setup

```bash
python generator.py --prompt "Hello" --n 1
# If set correctly, you will see model output
```

### 5. HuggingFace Token (Optional)

If using SelfCheckGPT model for contradiction detection:

```bash
# Add HF_TOKEN to .env
HF_TOKEN=your_huggingface_token_here

# Get token: https://huggingface.co/settings/tokens
```

## Project Structure

```
meta-verifier-ai/
├── src/              # Main code
├── data/             # Test data
├── templates/        # Prompt templates
├── README.md         # Chinese documentation
├── README_EN.md      # English documentation (auto-generated)
└── buymeacoffee.png  # Donation image
```

## Contribution

Issues and Pull Requests are welcome!

## License

MIT License

---

## Buy Me a Coffee

If you find this project helpful, please consider buying me a coffee!

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Currency | Address |
|----------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
