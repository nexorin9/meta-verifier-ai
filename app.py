#!/usr/bin/env python3
"""
Web UI - Flask application for Meta Verifier AI
提供交互式使用 Meta-Verifier AI 的 Web interface
"""

import os
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS

# 导入主模块
try:
    from main import meta_verify
except ImportError:
    print("Warning: main module not found. Try: pip install .")
    meta_verify = None


app = Flask(__name__, static_folder='static', template_folder='.')
CORS(app)  # Enable CORS for all routes


@app.route('/')
def index():
    """Render the main page with HTML form"""
    return render_template('index.html')


@app.route('/api/verify', methods=['POST'])
def api_verify():
    """
    API endpoint - call main.meta_verify()

    Request body:
        {
            "prompt": string,
            "input": string (optional),
            "model_type": "openai" or "anthropic",
            "model": string,
            "n": integer,
            "temperature": float
        }

    Response:
        {
            "result": dict with full results,
            "summary": string,
            "error": string (if error)
        }
    """
    try:
        data = request.get_json()

        if not data or 'prompt' not in data:
            return jsonify({
                "error": "Missing required field: prompt"
            }), 400

        prompt = data['prompt']
        input_output = data.get('input')
        model_type = data.get('model_type', 'openai')
        model = data.get('model', 'gpt-4')
        n = data.get('n', 3)
        temperature = data.get('temperature', 0.7)

        # Validate model_type
        if model_type not in ['openai', 'anthropic']:
            return jsonify({
                "error": "Invalid model_type, must be 'openai' or 'anthropic'"
            }), 400

        # Call meta_verify
        result = meta_verify(
            prompt=prompt,
            output=input_output,
            model_type=model_type,
            model=model,
            n=n,
            temperature=temperature
        )

        return jsonify({
            "result": result,
            "summary": result.get('summary', ''),
            "error": None
        })

    except ImportError as e:
        return jsonify({
            "error": f"Module not found: {e}. Please check dependencies."
        }), 500
    except ValueError as e:
        return jsonify({
            "error": f"Configuration error: {e}"
        }), 400
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "message": "Meta Verifier AI API is running"
    })


def create_html_template():
    """Create the HTML template for index.html"""
    html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Meta Verifier AI - LLM 幻觉检测</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 40px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 500;
            color: #333;
        }
        textarea {
            width: 100%;
            height: 120px;
            padding: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            resize: vertical;
        }
        textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        .row {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }
        .col {
            flex: 1;
            min-width: 200px;
        }
        select, input[type="number"], input[type="text"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
        }
        select:focus, input:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .result-section {
            margin-top: 30px;
            padding: 20px;
            background: #f5f5f5;
            border-radius: 8px;
        }
        .result-header {
            font-weight: 600;
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e0e0e0;
        }
        .verdict-box {
            text-align: center;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .verdict-box可信 {
            background: #d4edda;
            color: #15572b;
        }
        .verdict-box可疑 {
            background: #fff3cd;
            color: #856404;
        }
        .verdict-box不可信 {
            background: #f8d7da;
            color: #721c24;
        }
        .score-bar {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
        }
        .confidence-score {
            font-size: 36px;
            font-weight: bold;
        }
        .analysis {
            background: white;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }
        pre {
            background: #2d2d2d;
            color: #f0f0f0;
            padding: 15px;
            border-radius: 8px;
            overflow-x: auto;
        }
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
        }
        .loading {
            text-align: center;
            font-size: 16px;
            color: #667eea;
        }
        .static-info {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            text-align: center;
            font-size: 13px;
            color: #999;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Meta Verifier AI</h1>
        <p class="subtitle">LLM 幻觉检测系统 - 自动分析 LLM 输出的可信度</p>

        <form id="verifyForm">
            <div class="form-group">
                <label for="prompt">Prompt (输入提示)</label>
                <textarea id="prompt" name="prompt" placeholder="例如：What is the capital of France?"></textarea>
            </div>

            <div class="form-group">
                <label for="input">Output (预设输出，可选 - 如果提供则跳过生成步骤)</label>
                <textarea id="input" name="input" placeholder="可选：输入一个已有的输出用于对比分析"></textarea>
            </div>

            <div class="row">
                <div class="col">
                    <div class="form-group">
                        <label for="modelType">API 类型</label>
                        <select id="modelType" name="modelType">
                            <option value="openai">OpenAI (GPT)</option>
                            <option value="anthropic">Anthropic (Claude)</option>
                        </select>
                    </div>
                </div>

                <div class="col">
                    <div class="form-group">
                        <label for="model">模型名称</label>
                        <input type="text" id="model" name="model" value="gpt-4" placeholder="例如：gpt-4, gpt-3.5-turbo, claude-3-opus">
                    </div>
                </div>

                <div class="col">
                    <div class="form-group">
                        <label for="n">生成次数</label>
                        <input type="number" id="n" name="n" value="3" min="2" max="10">
                    </div>
                </div>

                <div class="col">
                    <div class="form-group">
                        <label for="temperature">温度参数</label>
                        <input type="text" id="temperature" name="temperature" value="0.7">
                    </div>
                </div>
            </div>

            <button type="submit" id="submitBtn">开始验证</button>
        </form>

        <div class="result-section" id="resultSection" style="display: none;">
            <div class="result-header">分析结果</div>
            <div id="verdictBox" class="verdict-box"></div>
            <div class="score-bar">
                <span>信心评分:</span>
                <span class="confidence-score" id="confidenceScore">5/10</span>
            </div>
            <div class="analysis">
                <strong>分析:</strong>
                <p id="analysisText"></p>
            </div>
            <div class="result-header">详细结果 (JSON)</div>
            <pre id="jsonOutput"></pre>
        </div>

        <div id="loading" class="loading" style="display: none;">
            正在分析，请稍候...
        </div>

        <div id="errorBox" class="error" style="display: none;"></div>

        <div class="static-info">
            <p>Meta Verifier AI - 使用自身输出检测其他 LLM 的幻觉</p>
            <p>输入 prompt 和 output，另一个 LLM 作为元验证器评估输出的可信度</p>
        </div>
    </div>

    <script>
        document.getElementById('verifyForm').addEventListener('submit', async (e) => {
            e.preventDefault();

            const formData = {
                prompt: document.getElementById('prompt').value.trim(),
                input: document.getElementById('input').value.trim() || undefined,
                model_type: document.getElementById('modelType').value,
                model: document.getElementById('model').value.trim(),
                n: parseInt(document.getElementById('n').value),
                temperature: parseFloat(document.getElementById('temperature').value)
            };

            // 验证 prompt
            if (!formData.prompt) {
                showError('请输入 Prompt');
                return;
            }

            // 显示 loading
            document.getElementById('resultSection').style.display = 'none';
            document.getElementById('errorBox').style.display = 'none';
            document.getElementById('loading').style.display = 'block';
            document.getElementById('submitBtn').disabled = true;

            try {
                const response = await fetch('/api/verify', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });

                const result = await response.json();

                document.getElementById('loading').style.display = 'none';
                document.getElementById('submitBtn').disabled = false;

                if (result.error) {
                    showError(result.error);
                    return;
                }

                // 显示结果
                displayResult(result.result);

            } catch (error) {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('submitBtn').disabled = false;
                showError('网络错误: ' + error.message);
            }
        });

        function displayResult(result) {
            const verdictBox = document.getElementById('verdictBox');
            const confidenceScore = document.getElementById('confidenceScore');
            const analysisText = document.getElementById('analysisText');
            const jsonOutput = document.getElementById('jsonOutput');

            // 设置 verdict box 样式
            verdictBox.className = 'verdict-box ' + result.verdict.verdict;
            verdictBox.innerHTML = '<strong>Verdict:</strong> ' + result.verdict.verdict;

            // 设置信心评分
            confidenceScore.textContent = result.verdict.confidence_score + '/10';

            // 设置分析文本
            analysisText.textContent = result.verdict.analysis || '无详细分析';

            // 设置 JSON 输出
            jsonOutput.textContent = JSON.stringify(result, null, 2);

            // 显示结果区域
            document.getElementById('resultSection').style.display = 'block';
        }

        function showError(message) {
            const errorBox = document.getElementById('errorBox');
            errorBox.innerHTML = '<strong>错误:</strong> ' + message;
            errorBox.style.display = 'block';

            // 隐藏结果区域
            document.getElementById('resultSection').style.display = 'none';
        }
    </script>
</body>
</html>
'''
    return html


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description="Meta Verifier AI Web UI")
    parser.add_argument("--port", type=int, default=5000,
                        help="Port to run the server (default: 5000)")
    parser.add_argument("--debug", action="store_true",
                        help="Enable debug mode")

    args = parser.parse_args()

    print(f"Meta Verifier AI Web UI starting on port {args.port}")
    print("访问 http://localhost:%d 查看界面" % args.port)

    app.run(host='0.0.0.0', port=args.port, debug=args.debug)
