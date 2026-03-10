#!/usr/bin/env python3
"""
LLM Multiple Generator - 用 OpenAI 或 Anthropic API 生成多次输出
用于 Meta-Verifier AI 系统：通过多次生成检测幻觉
"""

import os
import argparse
import time
from typing import List, Optional

# 尝试导入依赖，若不存在则提示安装
try:
    import openai
except ImportError:
    openai = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None


def load_api_keys():
    """从 .env.example 加载 API keys"""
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


# API call timeout (in seconds)
API_TIMEOUT = 30


def openai_generate(prompt: str, model: str = "gpt-4", n: int = 1, temperature: float = 0.7, timeout: int = API_TIMEOUT) -> List[str]:
    """
    使用 OpenAI API 生成输出

    Args:
        prompt: 输入提示
        model: 模型名称 (gpt-4 或 gpt-3.5-turbo)
        n: 生成次数
        temperature: 温度参数
        timeout: API call timeout in seconds (default: 30)

    Returns:
        outputs list
    """
    if openai is None:
        raise ImportError("请安装 openai: pip install openai")

    api_keys = load_api_keys()
    api_key = api_keys.get("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("未找到 OPENAI_API_KEY，请在 .env 文件中设置")

    client = openai.OpenAI(api_key=api_key, timeout=timeout)

    outputs = []
    for _ in range(n):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )
            output = response.choices[0].message.content.strip()
            outputs.append(output)
        except openai.APIError as e:
            print(f"OpenAI API 调用失败: {e}")
            raise
        except openai.Timeout as e:
            print(f"OpenAI API 调用超时 (timeout={timeout}s): {e}")
            raise
        except Exception as e:
            print(f"OpenAI API 调用失败: {e}")
            raise

    return outputs


def anthropic_generate(prompt: str, model: str = "claude-3-opus-20240229", n: int = 1, temperature: float = 0.7, timeout: int = API_TIMEOUT) -> List[str]:
    """
    使用 Anthropic API 生成输出

    Args:
        prompt: 输入提示
        model: 模型名称 (claude-3-opus-20240229 或其他)
        n: 生成次数
        temperature: 温度参数
        timeout: API call timeout in seconds (default: 30)

    Returns:
        outputs list
    """
    if Anthropic is None:
        raise ImportError("请安装 anthropic: pip install anthropic")

    api_keys = load_api_keys()
    api_key = api_keys.get("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("未找到 ANTHROPIC_API_KEY，请在 .env 文件中设置")

    client = Anthropic(api_key=api_key, timeout=timeout)

    outputs = []
    for _ in range(n):
        try:
            response = client.messages.create(
                model=model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )
            output = response.content[0].text.strip()
            outputs.append(output)
        except Exception as e:
            print(f"Anthropic API 调用失败: {e}")
            raise

    return outputs


def generate_multiple(prompt: str, model_type: str = "openai", model: str = "gpt-4", n: int = 3, temperature: float = 0.7, timeout: int = API_TIMEOUT) -> List[str]:
    """
    循环调用生成器 n 次，返回 outputs list

    Args:
        prompt: 输入提示
        model_type: 'openai' 或 'anthropic'
        model: 具体模型名称
        n: 生成次数
        temperature: 温度参数
        timeout: API call timeout in seconds (default: 30)

    Returns:
        outputs list
    """
    if model_type == "openai":
        return openai_generate(prompt, model=model, n=n, temperature=temperature, timeout=timeout)
    elif model_type == "anthropic":
        return anthropic_generate(prompt, model=model, n=n, temperature=temperature, timeout=timeout)
    else:
        raise ValueError(f"未知模型类型: {model_type}. 请使用 'openai' 或 'anthropic'")


def main():
    parser = argparse.ArgumentParser(description="LLM Multiple Generator - 生成多次输出用于幻觉检测")
    parser.add_argument("--prompt", required=True, help="输入提示")
    parser.add_argument("--model", default="gpt-4",
                        help="模型名称 (openai: gpt-4/gpt-3.5-turbo; anthropic: claude-3-opus等)")
    parser.add_argument("--n", type=int, default=3, help="生成次数 (默认 3)")
    parser.add_argument("--temperature", type=float, default=0.7, help="温度参数 (默认 0.7)")
    parser.add_argument("--timeout", type=int, default=API_TIMEOUT, help=f"API timeout in seconds (default: {API_TIMEOUT})")
    parser.add_argument("--model-type", choices=["openai", "anthropic"], default="openai",
                        help="API 类型 (默认 openai)")

    args = parser.parse_args()

    print(f"Prompt: {args.prompt}")
    print(f"Model Type: {args.model_type}")
    print(f"Model: {args.model}")
    print(f"n: {args.n}")
    print(f"temperature: {args.temperature}")
    print(f"timeout: {args.timeout}s")
    print("-" * 50)

    try:
        outputs = generate_multiple(
            prompt=args.prompt,
            model_type=args.model_type,
            model=args.model,
            n=args.n,
            temperature=args.temperature,
            timeout=args.timeout
        )

        for i, output in enumerate(outputs, 1):
            print(f"\n[Output {i}]:")
            print(output)

        print("\n" + "-" * 50)
        print(f"成功生成 {len(outputs)} 个输出")

    except Exception as e:
        print(f"错误: {e}")
        raise


if __name__ == "__main__":
    main()
