# 基于 AI Agent 的环保绝缘气体 UHF 局部放电智能诊断系统

针对新型环保绝缘气体 **C4F7N/CF3SO2F/N2** 三元混合物，利用等离子体大赛超高频检测数据，构建 Claude Agent 驱动的绝缘缺陷智能诊断系统。

## 项目结构

```
├── main.py              # 核心诊断脚本
├── requirements.txt     # Python 依赖
├── report.md            # 诊断报告示例（基于实测数据）
├── demo.html            # Web 演示界面
└── data/                # 原始 UHF 波形数据（370 组 CSV）
```

## 技术路线

```
LeCroy CSV 波形 → Python 特征提取 → Claude API Agent 推理 → 结构化诊断报告
```

- **Python** 负责确定性信号处理（特征提取、统计计算）
- **Claude Agent** 负责专家推理（放电类型判断、风险评估、建议生成）

## 实验条件

| 参数 | 值 |
|------|-----|
| 气体配比 | 7% C4F7N / 16% CF3SO2F / 77% N2 |
| 电极 | 棒-板，间隙 10mm |
| 气压范围 | 0.1 - 0.5 MPa |
| 微水含量 | 34.9 - 958.9 ppm（5 轮） |
| 数据量 | 370 组 UHF 波形 + 15 种分解产物 |

## 快速开始

### 1. 安装依赖

```bash
pip install anthropic
```

### 2. 配置 API Key

在 PyCharm 中设置环境变量 `ANTHROPIC_API_KEY`，或在终端：

```bash
export ANTHROPIC_API_KEY=your_key_here
```

### 3. 运行诊断

```bash
python main.py "三元气体——特高频数据/第一次局放/0.1MPa—局放/C1acr00034.csv"
```

输出：同级目录下生成 `.report.md` 诊断报告。

### 4. 查看在线演示

访问 GitHub Pages: `https://wcp3219469308-del.github.io/SmartGrid-Fault-Detection-Agent/demo.html`

## Token 消耗

| 操作 | Token |
|------|:----:|
| 单次诊断 | ~2,000 |
| 10 组样本分析 | ~20,000 |
| 全部 370 组 | ~700,000 |

## 许可证

MIT
