"""
UHF Partial Discharge Intelligent Diagnosis Agent
环保绝缘气体 C4F7N/CF3SO2F/N2 超高频局放智能诊断 Agent

Usage (PyCharm): configure ANTHROPIC_API_KEY in environment, then Run.
"""

import os
import sys
import csv
import math
from pathlib import Path

try:
    from anthropic import Anthropic
except ImportError:
    print("Please install anthropic: pip install anthropic")
    sys.exit(1)


def load_lecroy_csv(filepath: str) -> list[float]:
    """Load LeCroy oscilloscope CSV, skipping 4-line header."""
    samples = []
    with open(filepath, "r") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i < 5:  # skip header
                continue
            if len(row) >= 2:
                try:
                    samples.append(float(row[1]))  # Amplitude column
                except ValueError:
                    continue
    return samples


def extract_features(samples: list[float]) -> dict:
    """Extract time-domain features from UHF waveform."""
    n = len(samples)
    abs_samples = [abs(s) for s in samples]
    peak = max(abs_samples)
    rms = math.sqrt(sum(s * s for s in samples) / n)
    mean_abs = sum(abs_samples) / n
    std = math.sqrt(sum((s - sum(samples) / n) ** 2 for s in samples) / n)

    # Pulse counting (simple threshold = 3 * mean_abs)
    threshold = 3 * mean_abs
    pulse_count = 0
    in_pulse = False
    for s in abs_samples:
        if s > threshold and not in_pulse:
            pulse_count += 1
            in_pulse = True
        elif s < threshold * 0.5:
            in_pulse = False

    peak_to_peak = max(samples) - min(samples)

    return {
        "samples": n,
        "peak": round(peak, 6),
        "rms": round(rms, 6),
        "mean_abs": round(mean_abs, 6),
        "std": round(std, 6),
        "peak_to_peak": round(peak_to_peak, 6),
        "pulse_count": pulse_count,
    }


def classify_discharge(features: dict) -> str:
    """Quick classification based on signal intensity. AI does the expert judgment."""
    peak = features["peak"]
    rms = features["rms"]
    if peak > 0.08 or rms > 0.015:
        return "疑似击穿/剧烈放电"
    elif peak > 0.02:
        return "疑似局部放电（中等强度）"
    else:
        return "疑似微弱局部放电"


def build_prompt(filepath: str, features: dict, classification: str) -> str:
    """Build compact prompt for Claude API."""
    return f"""你是高压绝缘诊断专家。分析以下 C4F7N/CF3SO2F/N2 三元混合气体的超高频局放波形特征：

文件名：{Path(filepath).name}
采样点数：{features['samples']}
峰值：{features['peak']} V
RMS：{features['rms']} V
峰峰值：{features['peak_to_peak']} V
标准差：{features['std']} V
脉冲计数（3σ阈值）：{features['pulse_count']}
预分类：{classification}

请输出：
1. 放电类型判断（电晕/内部/沿面/悬浮/击穿）
2. 风险等级（低/中/高/严重）
3. 诊断依据（3-5条关键特征）
4. 建议措施"""


def analyze(filepath: str, api_key: str = None) -> str:
    """Run full analysis: load → extract → classify → AI diagnose → report."""
    api_key = api_key or os.getenv("ANTHROPIC_API_KEY") or "sk-ant-把你的key填这里"
    if not api_key or "把你的key" in api_key:
        return "ERROR: 请在 main.py 第75行填入你的 ANTHROPIC_API_KEY"

    samples = load_lecroy_csv(filepath)
    features = extract_features(samples)
    classification = classify_discharge(features)
    prompt = build_prompt(filepath, features, classification)

    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=800,
        system="你是高压绝缘诊断专家，擅长分析超高频局部放电信号。回答简洁专业。",
        messages=[{"role": "user", "content": prompt}],
    )

    report_lines = [
        f"# UHF 局放诊断报告",
        f"",
        f"**文件**：`{Path(filepath).name}`",
        f"**采样点数**：{features['samples']}",
        f"",
        f"## 波形特征",
        f"",
        f"| 指标 | 值 |",
        f"|------|-----|",
        f"| 峰值 | {features['peak']} V |",
        f"| RMS | {features['rms']} V |",
        f"| 峰峰值 | {features['peak_to_peak']} V |",
        f"| 标准差 | {features['std']} V |",
        f"| 脉冲计数 | {features['pulse_count']} |",
        f"| 预分类 | {classification} |",
        f"",
        f"## AI 诊断结论",
        f"",
        response.content[0].text,
    ]
    return "\n".join(report_lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_csv>")
        print("Example: python main.py data/C1acr00034.csv")
        sys.exit(1)

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        sys.exit(1)

    print(f"Analyzing: {filepath}")
    report = analyze(filepath)

    out_path = Path(filepath).with_suffix(".report.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Report saved: {out_path}")
    print("---")
    print(report)


if __name__ == "__main__":
    main()
