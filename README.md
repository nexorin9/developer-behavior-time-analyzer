# Developer Behavior Time Analyzer

## 简介

Developer Behavior Time Analyzer 是一个用于分析代码提交时间分布的工具，通过量化开发者工作习惯和压力水平，帮助理解团队的工作模式。

## 功能特性

- 📊 采集 GitHub 开发者提交历史数据
- 📈 分析提交时间分布和频率
- 🌙 识别昼夜节律和工作模式
- 🎨 生成可视化图表和热力图
- 🚀 提供 REST API 接口

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python main.py --username <github_username> --repo <repository_name>
```

## 项目结构

```
developer-behavior-analyzer/
├── src/
│   ├── __init__.py
│   ├── data_collector.py    # 数据采集模块
│   ├── analyzer.py          # 数据分析模块
│   ├── visualizer.py        # 可视化模块
│   └── api.py               # API 服务（可选）
├── tests/                   # 测试脚本
├── data/                    # 采集的数据存储目录
├── results/                 # 分析结果和图表存储目录
├── main.py                  # 主程序入口
├── requirements.txt         # Python 依赖
└── README.md                # 项目说明
```

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | ```bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd``` |
| ETH / USDT | ```0x3b7b6c47491e4778157f0756102f134d05070704``` |
| SOL | ```6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd``` |

