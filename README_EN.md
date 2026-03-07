# Developer Behavior Time Analyzer

## Introduction

Developer Behavior Time Analyzer is a tool for analyzing code commit time distribution. By quantifying developer work habits and stress levels, it helps understand team work patterns.

## Features

- 📊 Collect GitHub developer commit history data
- 📈 Analyze commit time distribution and frequency
- 🌙 Identify circadian rhythms and work patterns
- 🎨 Generate visualization charts and heatmaps
- 🚀 Provide REST API interface

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py --username <github_username> --repo <repository_name>
```

## Project Structure

```
developer-behavior-analyzer/
├── src/
│   ├── __init__.py
│   ├── data_collector.py    # Data collection module
│   ├── analyzer.py          # Data analysis module
│   ├── visualizer.py        # Visualization module
│   └── api.py               # API service (optional)
├── tests/                   # Test scripts
├── data/                    # Data storage directory
├── results/                 # Analysis results and charts storage directory
├── main.py                  # Main program entry point
├── requirements.txt         # Python dependencies
└── README.md                # Project documentation
```

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)
