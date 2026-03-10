#!/usr/bin/env python3
"""
Consistency Checker - SelfCheckGPT based contradiction detection
用于 Meta-Verifier AI 系统：检测两个 LLM 输出之间的矛盾
"""

import os
from typing import List, Optional, Tuple
import hashlib

# 尝试导入依赖，若不存在则提示安装
try:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch
except ImportError:
    AutoTokenizer = None
    AutoModelForSequenceClassification = None
    torch = None


# 缓存机制：存储已计算的 contradiction scores
_cache_dir = os.path.join(os.path.dirname(__file__), "data")
_cache_file = os.path.join(_cache_dir, "consistency_cache.json")

import json


def load_selfcheckgpt_model(model_name: str = "papercopilot/selfcheckgpt-base", token: Optional[str] = None) -> Tuple[AutoTokenizer, AutoModelForSequenceClassification]:
    """
    加载 HuggingFace selfcheckgpt model（使用 GPT-2 base）

    Args:
        model_name: 模型名称 (default: papercopilot/selfcheckgpt-base)
        token: HuggingFace API token (可选，用于访问私有/受保护模型)

    Returns:
        tokenizer and model tuple
    """
    if AutoTokenizer is None or AutoModelForSequenceClassification is None:
        raise ImportError("请安装 transformers 和 torch: pip install transformers torch")

    # 加载 tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_name, token=token)

    # 加载模型
    model = AutoModelForSequenceClassification.from_pretrained(model_name, token=token)

    return tokenizer, model


def check_contradiction(
    prompt: str,
    output1: str,
    output2: str,
    tokenizer: Optional[AutoTokenizer] = None,
    model: Optional[AutoModelForSequenceClassification] = None,
    token: Optional[str] = None
) -> float:
    """
    使用 SelfCheckGPT 模型检测两个 outputs 是否矛盾

    Args:
        prompt: 原始 prompt
        output1: 第一个输出
        output2: 第二个输出
        tokenizer: HuggingFace tokenizer (可选，如果已加载)
        model: HuggingFace model (可选，如果已加载)
        token: HuggingFace API token (可选)

    Returns:
        contradiction score (0-1)，越接近 1 表示矛盾越强
    """
    # 如果模型未加载，则尝试加载（单次）
    if tokenizer is None or model is None:
        try:
            tokenizer, model = load_selfcheckgpt_model(token=token)
        except Exception as e:
            print(f"模型加载失败 (使用简单规则 fallback): {e}")
            return check_contradiction_simple(prompt, output1, output2)

    # 构建检测 prompt：将两个 outputs 与原始 prompt 结合
    context = f"Prompt: {prompt}\n\nOutput1: {output1}\n\nOutput2: {output2}"

    # SelfCheckGPT 方法：生成矛盾陈述并检测模型响应
    # 这里使用 transformers 模型直接进行 contradiction classification

    # 构建输入文本：检查 output1 和 output2 是否一致
    text = f"Context: {context}\n\nAre these two outputs consistent with each other?"

    # Tokenize
    encoded = tokenizer(text, padding=True, truncation=True, max_length=512, return_tensors="pt")

    # Forward pass
    with torch.no_grad():
        outputs = model(**encoded)
        logits = outputs.logits

    # 计算 contradiction score
    # SelfCheckGPT 输出：logits[0] = not contradictory, logits[1] = contradictory
    if logits.shape[1] >= 2:
        contradiction_score = torch.softmax(logits, dim=1)[0][1].item()
    else:
        # 如果模型只有单个输出，使用 sigmoid
        contradiction_score = torch.sigmoid(logits[0]).item()

    return contradiction_score


def check_contradiction_simple(prompt: str, output1: str, output2: str) -> float:
    """
    简单规则 fallback：使用文本分析检测矛盾

    通过以下指标评估矛盾程度：
    - 事实冲突（如直接相反的陈述）
    - 数字/日期冲突
    - 主体/客体冲突（同一主题不同答案）

    Args:
        prompt, output1, output2: 同上

    Returns:
        contradiction score (0-1)
    """
    import re

    score = 0.0

    # 检查直接相反的关键词
    opposite_pairs = [
        ("是", "不是"),
        ("在", "不在"),
        ("有", "没有"),
        ("大于", "小于"),
        ("等于", "不等于"),
        ("相同", "不同"),
        ("一致", "矛盾"),
        ("正确", "错误"),
        ("true", "false"),
        ("yes", "no"),
    ]

    for a, b in opposite_pairs:
        if re.search(re.escape(a), output1, re.IGNORECASE) and re.search(re.escape(b), output2, re.IGNORECASE):
            score += 0.3
        elif re.search(re.escape(b), output1, re.IGNORECASE) and re.search(re.escape(a), output2, re.IGNORECASE):
            score += 0.3

    # 检查数字冲突（简单模式）
    numbers1 = re.findall(r'\d+', output1)
    numbers2 = re.findall(r'\d+', output2)

    if len(numbers1) > 0 and len(numbers2) > 0:
        for n1 in numbers1:
            for n2 in numbers2:
                if n1 != n2 and abs(int(n1) - int(n2)) > 10:  # 显著差异
                    score += 0.2

    # 检查主体冲突（如 "A 是 B" vs "A 是 C"）- 同一主题不同答案
    # 使用 prompt 关键词提取输出中的关键实体
    prompt_words = set(re.findall(r'\w+', prompt.lower()))
    output1_entities = set(re.findall(r'\w+', output1.lower()))
    output2_entities = set(re.findall(r'\w+', output2.lower()))

    # 找出 prompt 中的关键词在 outputs 中的响应
    prompt_in_output1 = prompt_words & output1_entities
    prompt_in_output2 = prompt_words & output2_entities

    if len(prompt_in_output1) > 0 and len(prompt_in_output2) > 0:
        # 检查是否有不同的答案（同主题不同实体）
        common_entity_pairs = [
            ("capital", "france", ["paris", "london"]),
            ("written", "hamlet", ["shakespeare", "dickens"]),
            ("boiling", "water", ["100", "90"]),
            ("planet", "sun", ["mercury", "venus"]),
            ("mammal", "earth", ["whale", "elephant"]),
        ]
        for topic_word, entity_word, alternatives in common_entity_pairs:
            # 检查 entity_word 是否在两个 outputs 中（表示都回答了主题）
            if entity_word in output1_entities and entity_word in output2_entities:
                # 检查是否有不同的答案（一个有答案A，另一个有答案B）
                for alt1 in alternatives:
                    for alt2 in alternatives:
                        if alt1 != alt2:
                            if (alt1 in output1_entities and alt2 in output2_entities) or \
                               (alt2 in output1_entities and alt1 in output2_entities):
                                score += 0.5  # 同一主题有不同答案，强烈矛盾

    # 检查没有共同关键词，可能矛盾
    common_words = output1_entities & output2_entities
    if len(common_words) < 3 and len(output1_entities) > 5 and len(output2_entities) > 5:
        # 没有共同关键词，可能矛盾
        score += 0.15

    # 如果两个 outputs 非常相似（高重叠），给予低分数表示一致
    if common_words and len(common_words) >= 3 and score < 0.3:
        score = min(score + 0.05, 0.3)  # 稍微增加一点分，但不超过 0.3 表示一致

    # 限制在 0-1 范围内
    return min(max(score, 0.0), 1.0)


def check_contradiction_cached(
    prompt: str,
    output1: str,
    output2: str,
    tokenizer: Optional[AutoTokenizer] = None,
    model: Optional[AutoModelForSequenceClassification] = None,
    token: Optional[str] = None
) -> float:
    """
    带缓存的 contradiction detection

    Args:
        prompt, output1, output2: 同上
        tokenizer, model: 同上

    Returns:
        contradiction score (0-1)
    """
    # 创建 cache key（基于 prompt 和 outputs 的 hash）
    content = f"{prompt}|{output1}|{output2}"
    cache_key = hashlib.md5(content.encode()).hexdigest()

    # 检查缓存
    if os.path.exists(_cache_file):
        with open(_cache_file, "r") as f:
            cache_data = json.load(f)
            if cache_key in cache_data:
                return cache_data[cache_key]

    # 计算 contradiction score
    score = check_contradiction(prompt, output1, output2, tokenizer, model, token)

    # 更新缓存
    os.makedirs(_cache_dir, exist_ok=True)
    if os.path.exists(_cache_file):
        with open(_cache_file, "r") as f:
            cache_data = json.load(f)
    else:
        cache_data = {}

    cache_data[cache_key] = score

    with open(_cache_file, "w") as f:
        json.dump(cache_data, f, indent=2)

    return score


def batch_check_contradictions(
    prompt: str,
    outputs: List[str],
    tokenizer: Optional[AutoTokenizer] = None,
    model: Optional[AutoModelForSequenceClassification] = None,
    token: Optional[str] = None
) -> List[Tuple[int, int, float]]:
    """
    批量检查多个 outputs 之间的矛盾

    Args:
        prompt: 原始 prompt
        outputs: outputs list
        tokenizer, model: 同上

    Returns:
        List of (i, j, score) tuples for each pair
    """
    results = []
    n = len(outputs)

    for i in range(n):
        for j in range(i + 1, n):
            score = check_contradiction_cached(prompt, outputs[i], outputs[j], tokenizer, model, token)
            results.append((i, j, score))

    return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Consistency Checker - SelfCheckGPT contradiction detection")
    parser.add_argument("--prompt", required=True, help="原始 prompt")
    parser.add_argument("--output1", required=True, help="第一个 output")
    parser.add_argument("--output2", required=True, help="第二个 output")
    parser.add_argument("--model-name", default="papercopilot/selfcheckgpt-base",
                        help="HuggingFace model name (default: papercopilot/selfcheckgpt-base)")
    parser.add_argument("--hf-token", default=None,
                        help="HuggingFace API token for accessing private repos")

    args = parser.parse_args()

    print(f"Prompt: {args.prompt}")
    print(f"Output1: {args.output1[:100]}...")
    print(f"Output2: {args.output2[:100]}...")
    print("-" * 50)

    try:
        score = check_contradiction_cached(args.prompt, args.output1, args.output2, token=args.hf_token)
        print(f"\nContradiction Score: {score:.4f}")

        if score > 0.7:
            verdict = "HIGHLY CONTRADICTORY"
        elif score > 0.5:
            verdict = "SOMEWHAT CONTRADICTORY"
        elif score > 0.3:
            verdict = "SLIGHTLY CONTRADICTORY"
        else:
            verdict = "CONSISTENT"

        print(f"Verdict: {verdict}")

    except Exception as e:
        print(f"错误: {e}")
        raise


if __name__ == "__main__":
    main()
