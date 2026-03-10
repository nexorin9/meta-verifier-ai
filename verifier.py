#!/usr/bin/env python3
"""
Meta Verifier - LLM-based contradiction analyzer
用于 Meta-Verifier AI 系统：分析 contradiction list 并输出 verdict + confidence score
"""

import os
from typing import List, Dict, Optional

# 尝试导入依赖，若不存在则提示安装
try:
    import openai
except ImportError:
    openai = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None


# API call timeout (in seconds)
API_TIMEOUT = 30


def load_api_keys():
    """从 .env 加载 API keys"""
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    api_keys = {}

    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, value = line.split("=", 1)
                        api_keys[key.strip()] = value.strip()

    return api_keys


# Verifier prompt template
VERIFIER_PROMPT_TEMPLATE = """
你是一个元验证器（Meta-Verifier），任务是分析多个 LLM 输出之间的矛盾情况。

请仔细阅读以下信息：
1. 原始 Prompt：{prompt}
2. 多个输出的 contradiction list：

{contradiction_list}

请仅基于 contradiction list 进行分析，不要验证内容的真实性。

你的输出必须包含：
- verdict: 可信 / 可疑 / 不可信
- confidence_score: 0-10 的整数（表示对 verdict 的信心程度）
- analysis: 简要分析矛盾程度和可信度原因

请以 JSON 格式输出，只包含 verdict, confidence_score, analysis 三个字段。
不要输出任何其他内容。
"""


def create_contradiction_list(outputs: List[str]) -> str:
    """
    创建 contradiction list 文本

    Args:
        outputs: outputs list

    Returns:
        formatted contradiction list string
    """
    lines = []
    n = len(outputs)

    for i in range(n):
        for j in range(i + 1, n):
            lines.append(f"Output {i+1} vs Output {j+1}:")
            lines.append(f"  Output {i+1}: {outputs[i][:200]}...")
            lines.append(f"  Output {j+1}: {outputs[j][:200]}...")
            lines.append("")

    return "\n".join(lines)


def meta_verify(
    prompt: str,
    outputs: List[str],
    model_type: str = "openai",
    model: str = "gpt-4",
    temperature: float = 0.3,
    timeout: int = API_TIMEOUT
) -> Dict[str, any]:
    """
    调用 LLM API 分析 contradiction list

    Args:
        prompt: 原始 prompt
        outputs: outputs list
        model_type: 'openai' 或 'anthropic'
        model: 具体模型名称
        temperature: 温度参数（较低温度以减少随机性）
        timeout: API call timeout in seconds (default: 30)

    Returns:
        Dict with verdict, confidence_score, analysis
    """
    if openai is None and Anthropic is None:
        raise ImportError("请安装 openai 或 anthropic: pip install openai anthropic")

    api_keys = load_api_keys()

    # 创建 contradiction list
    contradiction_list = create_contradiction_list(outputs)

    # 构建 prompt
    final_prompt = VERIFIER_PROMPT_TEMPLATE.format(
        prompt=prompt,
        contradiction_list=contradiction_list
    )

    if model_type == "openai":
        return openai_verify(final_prompt, model=model, temperature=temperature, timeout=timeout)
    elif model_type == "anthropic":
        return anthropic_verify(final_prompt, model=model, temperature=temperature, timeout=timeout)
    else:
        raise ValueError(f"未知模型类型: {model_type}. 请使用 'openai' 或 'anthropic'")


def openai_verify(prompt: str, model: str = "gpt-4", temperature: float = 0.3, timeout: int = API_TIMEOUT) -> Dict[str, any]:
    """
    使用 OpenAI API 进行 meta verify

    Args:
        prompt: verifier prompt
        model: 模型名称 (gpt-4 或 gpt-3.5-turbo)
        temperature: 温度参数
        timeout: API call timeout in seconds (default: 30)

    Returns:
        Dict with verdict, confidence_score, analysis
    """
    if openai is None:
        raise ImportError("请安装 openai: pip install openai")

    api_keys = load_api_keys()
    api_key = api_keys.get("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("未找到 OPENAI_API_KEY，请在 .env 文件中设置")

    client = openai.OpenAI(api_key=api_key, timeout=timeout)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个元验证器，只输出 JSON 格式的结果。"},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        result_text = response.choices[0].message.content.strip()
        return parse_verifier_output(result_text)

    except openai.APIError as e:
        print(f"OpenAI API 调用失败: {e}")
        raise
    except openai.Timeout as e:
        print(f"OpenAI API 调用超时 (timeout={timeout}s): {e}")
        raise
    except Exception as e:
        print(f"OpenAI API 调用失败: {e}")
        raise


def anthropic_verify(prompt: str, model: str = "claude-3-opus-20240229", temperature: float = 0.3, timeout: int = API_TIMEOUT) -> Dict[str, any]:
    """
    使用 Anthropic API 进行 meta verify

    Args:
        prompt: verifier prompt
        model: 模型名称 (claude-3-opus 或其他)
        temperature: 温度参数
        timeout: API call timeout in seconds (default: 30)

    Returns:
        Dict with verdict, confidence_score, analysis
    """
    if Anthropic is None:
        raise ImportError("请安装 anthropic: pip install anthropic")

    api_keys = load_api_keys()
    api_key = api_keys.get("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("未找到 ANTHROPIC_API_KEY，请在 .env 文件中设置")

    client = Anthropic(api_key=api_key, timeout=timeout)

    try:
        response = client.messages.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature
        )
        result_text = response.content[0].text.strip()
        return parse_verifier_output(result_text)

    except Exception as e:
        print(f"Anthropic API 调用失败: {e}")
        raise


def parse_verifier_output(output: str) -> Dict[str, any]:
    """
    Extract verdict (可信/可疑/不可信) and confidence score from output

    Args:
        output: raw output text from verifier LLM

    Returns:
        Dict with verdict, confidence_score, analysis
    """
    import json
    import re

    # 尝试解析 JSON
    try:
        parsed = json.loads(output)
        return {
            "verdict": parsed.get("verdict", "可疑"),
            "confidence_score": int(parsed.get("confidence_score", 5)),
            "analysis": parsed.get("analysis", "")
        }
    except json.JSONDecodeError:
        # 如果不是 JSON，使用正则提取
        verdict_match = re.search(r'verdict[:\s]*(可信|可疑|不可信)', output, re.IGNORECASE)
        score_match = re.search(r'confidence_score[:\s]*([0-9]+)', output, re.IGNORECASE)
        analysis_match = re.search(r'analysis[:\s]*(.+?)(?:$|\n)', output, re.IGNORECASE | re.DOTALL)

        verdict = verdict_match.group(1) if verdict_match else "可疑"
        score = int(score_match.group(1)) if score_match else 5
        analysis = analysis_match.group(1).strip() if analysis_match else ""

        return {
            "verdict": verdict,
            "confidence_score": score,
            "analysis": analysis
        }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Meta Verifier - LLM-based contradiction analyzer")
    parser.add_argument("--prompt", required=True, help="原始 prompt")
    parser.add_argument("--output1", required=True, help="第一个 output")
    parser.add_argument("--output2", required=True, help="第二个 output")
    parser.add_argument("--model-type", choices=["openai", "anthropic"], default="openai",
                        help="API 类型 (默认 openai)")
    parser.add_argument("--model", default="gpt-4",
                        help="模型名称 (默认 gpt-4)")
    parser.add_argument("--timeout", type=int, default=API_TIMEOUT, help=f"API timeout in seconds (default: {API_TIMEOUT})")

    args = parser.parse_args()

    # 将 outputs 转换为 list
    outputs = [args.output1, args.output2]

    print(f"Prompt: {args.prompt}")
    print(f"Model Type: {args.model_type}")
    print(f"Model: {args.model}")
    print(f"timeout: {args.timeout}s")
    print("-" * 50)

    try:
        result = meta_verify(
            prompt=args.prompt,
            outputs=outputs,
            model_type=args.model_type,
            model=args.model,
            timeout=args.timeout
        )

        print("\nVerdict:", result["verdict"])
        print("Confidence Score:", result["confidence_score"])
        print("Analysis:", result["analysis"])

    except Exception as e:
        print(f"错误: {e}")
        raise


if __name__ == "__main__":
    main()
