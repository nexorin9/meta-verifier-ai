#!/usr/bin/env python3
"""
Example - Demonstrates the complete Meta Verifier AI flow
演示完整流程：生成 -> 检查矛盾 -> 元验证 -> 总结
"""

import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from generator import generate_multiple
from consistency_checker import check_contradiction_cached, batch_check_contradictions
from verifier import meta_verify
from main import format_output


def example_basic():
    """Basic example with pre-set outputs"""
    print("=" * 60)
    print("Example 1: Basic Demo (Pre-set Outputs)")
    print("=" * 60)

    prompt = "What is the capital of France?"

    # Pre-set outputs for testing
    output1 = "The capital of France is Paris."
    output2 = "Paris is the largest city in France."

    print(f"\nPrompt: {prompt}")
    print(f"Output 1: {output1}")
    print(f"Output 2: {output2}")

    # Check contradiction
    print("\n--- Checking Contradiction ---")
    score = check_contradiction_cached(prompt, output1, output2)
    print(f"Contradiction Score: {score:.4f}")

    if score < 0.3:
        print("Verdict: CONSISTENT (Outputs are consistent)")
    else:
        print("Verdict: CONTRADICTORY (Outputs contradict each other)")

    # Meta verify
    print("\n--- Running Meta Verification ---")
    result = meta_verify(
        prompt=prompt,
        outputs=[output1, output2],
        model_type="openai",  # Change to "anthropic" if using Claude API
        model="gpt-4"
    )
    print(f"\nVerdict: {result['verdict']['verdict']}")
    print(f"Confidence Score: {result['verdict']['confidence_score']}/10")
    print(f"Analysis: {result['verdict']['analysis']}")


def example_multi_output():
    """Example with multiple outputs generation"""
    print("\n" + "=" * 60)
    print("Example 2: Multi-Output Demo (Generate & Verify)")
    print("=" * 60)

    prompt = "What is the boiling point of water at sea level?"

    print(f"\nPrompt: {prompt}")
    print(f"\n--- Generating 3 Outputs ---")

    # Generate multiple outputs
    try:
        outputs = generate_multiple(
            prompt=prompt,
            model_type="openai",
            model="gpt-4",
            n=3,
            temperature=0.7
        )

        for i, output in enumerate(outputs, 1):
            print(f"Output {i}: {output}")

        # Check all contradictions
        print("\n--- Checking All Contradictions ---")
        contradictions = batch_check_contradictions(prompt, outputs)
        for i, j, score in contradictions:
            print(f"Output {i+1} vs Output {j+1}: {score:.4f}")

        # Meta verify
        print("\n--- Running Meta Verification ---")
        result = meta_verify(
            prompt=prompt,
            outputs=outputs,
            model_type="openai",
            model="gpt-4"
        )

        print(f"\nFinal Verdict: {result['verdict']['verdict']}")
        print(f"Confidence Score: {result['verdict']['confidence_score']}/10")
        print(f"Summary: {result['summary']}")

    except Exception as e:
        print(f"Generation failed (API key required): {e}")
        print("\nUse pre-set outputs for testing without API keys.")


def example_with_input():
    """Example with input parameter"""
    print("\n" + "=" * 60)
    print("Example 3: With Pre-set Input")
    print("=" * 60)

    prompt = "Who wrote 'Hamlet'?"

    # Pre-set output
    input_output = "Hamlet was written by William Shakespeare."

    print(f"\nPrompt: {prompt}")
    print(f"Pre-set Output: {input_output}")

    try:
        result = meta_verify(
            prompt=prompt,
            output=input_output,
            model_type="openai",
            model="gpt-4",
            n=3  # Will generate 2 additional outputs for comparison
        )

        print("\n--- Results ---")
        print(format_output(result, verbose=True))

    except Exception as e:
        print(f"Verification failed (API key required): {e}")


def main():
    """Run all examples"""
    print("\nMeta Verifier AI - Example Demonstrations\n")

    # Run examples
    example_basic()
    example_multi_output()
    example_with_input()

    print("\n" + "=" * 60)
    print("Examples Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
