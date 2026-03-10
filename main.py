#!/usr/bin/env python3
"""
Main - Meta Verifier AI complete flow
整合 generator、consistency_checker、verifier 形成完整 Meta-Verifier AI 流程
"""

import os
import json
from typing import Dict, List, Optional

# 导入各模块
try:
    from generator import generate_multiple, openai_generate, anthropic_generate
except ImportError:
    print("Warning: generator module not found. Try: pip install .")
    generate_multiple = None

try:
    from consistency_checker import check_contradiction_cached, batch_check_contradictions, load_selfcheckgpt_model
except ImportError:
    print("Warning: consistency_checker module not found. Try: pip install .")
    check_contradiction_cached = None

try:
    from verifier import meta_verify as verifier_meta_verify
except ImportError:
    print("Warning: verifier module not found. Try: pip install .")
    verifier_meta_verify = None


# API call timeout (in seconds)
API_TIMEOUT = 30


def meta_verify(
    prompt: str,
    output: Optional[str] = None,
    model_type: str = "openai",
    model: str = "gpt-4",
    n: int = 3,
    temperature: float = 0.7,
    hf_token: Optional[str] = None,
    timeout: int = API_TIMEOUT
) -> Dict[str, any]:
    """
    Main meta_verify function - 整合所有模块

    Args:
        prompt: 原始 prompt
        output: 预设 output（如果提供则跳过 generator）
        model_type: 'openai' 或 'anthropic'
        model: 具体模型名称
        n: 生成次数（默认 3）
        temperature: 温度参数
        hf_token: HuggingFace API token
        timeout: API call timeout in seconds (default: 30)

    Returns:
        Dict with complete results
    """
    result = {
        "prompt": prompt,
        "model_type": model_type,
        "model": model,
        "n": n,
        "temperature": temperature,
        "outputs": [],
        "contradictions": [],
        "verdict": {},
        "summary": ""
    }

    # Step 1: Generate multiple outputs
    if output is None:
        if generate_multiple is None:
            raise ImportError("generator module required for generation")
        print(f"Step 1: Generating {n} outputs...")
        result["outputs"] = generate_multiple(
            prompt=prompt,
            model_type=model_type,
            model=model,
            n=n,
            temperature=temperature,
            timeout=timeout
        )
    else:
        # 使用预设 output，生成 n-1 个额外输出用于对比
        if generate_multiple is None:
            raise ImportError("generator module required for generation")
        print(f"Step 1: Using pre-set output and generating {n-1} additional outputs...")
        result["outputs"] = [output] + generate_multiple(
            prompt=prompt,
            model_type=model_type,
            model=model,
            n=n-1,
            temperature=temperature,
            timeout=timeout
        )

    # Step 2: Check contradictions
    if check_contradiction_cached is None:
        raise ImportError("consistency_checker module required for contradiction detection")
    print(f"Step 2: Checking contradictions...")
    result["contradictions"] = batch_check_contradictions(
        prompt=prompt,
        outputs=result["outputs"],
        token=hf_token
    )

    # Step 3: Meta verify with LLM
    if verifier_meta_verify is None:
        raise ImportError("verifier module required for final verification")
    print(f"Step 3: Running meta verification...")
    result["verdict"] = verifier_meta_verify(
        prompt=prompt,
        outputs=result["outputs"],
        model_type=model_type,
        model=model,
        temperature=0.3,  # 较低温度用于更稳定的验证
        timeout=timeout
    )

    # Generate summary
    verdict_value = result["verdict"].get("verdict", "可疑")
    confidence = result["verdict"].get("confidence_score", 5)
    contradiction_scores = [c[2] for c in result["contradictions"]]
    max_contradiction = max(contradiction_scores) if contradiction_scores else 0

    if verdict_value == "可信" and confidence >= 7:
        summary = f"[可信] {n}个输出一致，矛盾程度低 (max: {max_contradiction:.2f})"
    elif verdict_value == "可疑":
        summary = f"[可疑] 输出存在部分矛盾 (max: {max_contradiction:.2f}), confidence: {confidence}/10"
    else:
        summary = f"[不可信] 输出存在明显矛盾 (max: {max_contradiction:.2f}), confidence: {confidence}/10"

    result["summary"] = summary

    return result


def format_output(result: Dict[str, any], verbose: bool = True) -> str:
    """
    Format output as JSON + console summary

    Args:
        result: meta_verify result dict
        verbose: 是否输出详细信息

    Returns:
        formatted string
    """
    json_output = json.dumps(result, indent=2, ensure_ascii=False)

    if verbose:
        console_summary = f"""
{'=' * 60}
Meta-Verifier AI Result Summary
{'=' * 60}

Prompt: {result['prompt']}
Model Type: {result['model_type']}
Model: {result['model']}
N Outputs: {result['n']}

Output Summary:
{result['summary']}

Detailed Verdict:
- Verdict: {result['verdict'].get('verdict', '可疑')}
- Confidence Score: {result['verdict'].get('confidence_score', 5)}/10
- Analysis: {result['verdict'].get('analysis', '')}

Contradiction Scores (max: {max([c[2] for c in result['contradictions']], default=0):.4f}):
{'=' * 60}
"""
        return console_summary + "\nJSON Output:\n" + json_output
    else:
        return json_output


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Meta Verifier AI - Complete flow")
    parser.add_argument("--prompt", required=True, help="原始 prompt")
    parser.add_argument("--input", default=None,
                        help="预设 output（如果提供则跳过 generator）")
    parser.add_argument("--model-type", choices=["openai", "anthropic"], default="openai",
                        help="API 类型 (默认 openai)")
    parser.add_argument("--model", default="gpt-4",
                        help="模型名称 (默认 gpt-4)")
    parser.add_argument("--n", type=int, default=3,
                        help="生成次数 (默认 3)")
    parser.add_argument("--temperature", type=float, default=0.7,
                        help="生成温度参数 (默认 0.7)")
    parser.add_argument("--hf-token", default=None,
                        help="HuggingFace API token")
    parser.add_argument("--timeout", type=int, default=API_TIMEOUT, help=f"API timeout in seconds (default: {API_TIMEOUT})")
    parser.add_argument("--quiet", action="store_true",
                        help="只输出 JSON，不输出 console summary")

    args = parser.parse_args()

    print(f"Meta-Verifier AI - Starting flow...")
    print(f"Prompt: {args.prompt}")
    print(f"Model Type: {args.model_type}")
    print(f"Model: {args.model}")
    print(f"N: {args.n}")
    print(f"timeout: {args.timeout}s")
    print("-" * 50)

    try:
        result = meta_verify(
            prompt=args.prompt,
            output=args.input,
            model_type=args.model_type,
            model=args.model,
            n=args.n,
            temperature=args.temperature,
            hf_token=args.hf_token,
            timeout=args.timeout
        )

        output = format_output(result, verbose=not args.quiet)
        print(output)

    except Exception as e:
        print(f"错误: {e}")
        raise


if __name__ == "__main__":
    main()
