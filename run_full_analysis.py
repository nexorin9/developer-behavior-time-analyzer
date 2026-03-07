#!/usr/bin/env python
"""
完整数据采集和分析脚本
执行完整的数据采集、分析和可视化流程
"""

import json
import sys
import os
from datetime import datetime

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from data_collector import CommitDataCollector
from analyzer import CommitAnalyzer
from visualizer import CommitVisualizer


def main():
    """主函数"""
    print("=" * 80)
    print("Developer Behavior Time Analyzer - 完整分析流程")
    print("=" * 80)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 配置数据采集目标
    config = {
        "developers": [
            {"username": "torvalds", "repos": ["linux"]},
            {"username": "openai", "repos": ["openai-cookbook"]},
            {"username": "tensorflow", "repos": ["tensorflow"]},
            {"username": "pytorch", "repos": ["pytorch"]},
            {"username": "vercel", "repos": ["next.js"]},
            {"username": "facebook", "repos": ["react"]},
            {"username": "vuejs", "repos": ["vue"]},
            {"username": "nodejs", "repos": ["node"]},
            {"username": "microsoft", "repos": ["TypeScript"]},
            {"username": "elastic", "repos": ["elasticsearch"]},
            {"username": "grafana", "repos": ["grafana"]},
            {"username": "prometheus", "repos": ["prometheus"]},
            {"username": "hashicorp", "repos": ["terraform"]},
            {"username": "golang", "repos": ["go"]},
            {"username": "rust-lang", "repos": ["rust"]},
            {"username": "flutter", "repos": ["flutter"]},
            {"username": "apache", "repos": ["airflow"]},
            {"username": "kubernetes", "repos": ["kubernetes"]},
            {"username": "docker", "repos": ["docker"]},
            {"username": "aws", "repos": ["aws-sdk-for-python"]},
        ],
        "time_range_days": 365,
        "output_file": "data/commits.json",
        "analyze": True,
        "visualize": True,
    }

    print(f"配置信息:")
    print(f"  - 目标开发者: {len(config['developers'])}")
    print(f"  - 时间范围: {config['time_range_days']} 天")
    print(f"  - 输出文件: {config['output_file']}")
    print(f"  - 执行分析: {config['analyze']}")
    print(f"  - 生成图表: {config['visualize']}")
    print()

    # 步骤1: 数据采集
    if config["analyze"] or config["visualize"]:
        print("步骤 1: 数据采集")
        print("-" * 80)

        collector = CommitDataCollector(token=None)

        # 检查是否已有数据文件
        if os.path.exists(config["output_file"]):
            print(f"发现已有数据文件: {config['output_file']}")
            try:
                with open(config["output_file"], "r", encoding="utf-8") as f:
                    all_commits = json.load(f)
                print(f"\n✓ 加载已有数据，共 {len(all_commits)} 条提交记录")
                print(f"  数据已保存到: {config['output_file']}")
            except IOError as e:
                print(f"读取数据失败: {e}")
                sys.exit(1)
        else:
            # 准备仓库列表
            repo_list = []
            for dev in config["developers"]:
                for repo in dev["repos"]:
                    repo_list.append({"owner": dev["username"], "repo": repo})

            print(f"准备采集 {len(repo_list)} 个仓库的数据...")

            success = collector.collect_multiple_repos(
                author=config["developers"][0]["username"],  # 使用第一个开发者作为作者
                repos=repo_list,
                days=config["time_range_days"],
                output_file=config["output_file"]
            )

            if not success:
                print("数据采集失败")
                sys.exit(1)

            # 读取采集的数据
            try:
                with open(config["output_file"], "r", encoding="utf-8") as f:
                    all_commits = json.load(f)
                print(f"\n✓ 数据采集完成，共 {len(all_commits)} 条提交记录")
                print(f"  数据已保存到: {config['output_file']}")
            except IOError as e:
                print(f"读取数据失败: {e}")
                sys.exit(1)

        print()
    else:
        print("跳过数据采集（仅查看帮助）")
        print()

    # 步骤2: 数据分析
    if config["analyze"]:
        print("步骤 2: 数据分析")
        print("-" * 80)

        analyzer = CommitAnalyzer(data_file=config["output_file"])

        if not analyzer.load_data():
            print("无法加载数据")
            sys.exit(1)

        # 执行分析
        print("正在分析...")
        results = analyzer.analyze_all()

        # 保存分析结果
        os.makedirs("results", exist_ok=True)
        analyzer.save_results(results, "results/analysis.json")

        # 打印关键指标
        print("\n关键指标:")
        print("-" * 80)

        if results.get("daily_rhythm"):
            rhythm = results["daily_rhythm"]
            print(f"✓ 高峰时段: {rhythm['peak_hour']}:00")
            print(f"✓ 平均工作时长: {rhythm['avg_active_hours']:.2f} 小时/天")
            print(f"✓ 周末工作率: {rhythm['weekend_rate']:.2%}")

        if results.get("commit_intervals"):
            intervals = results["commit_intervals"]
            print(f"✓ 平均提交间隔: {intervals['mean']:.2f} 小时")
            print(f"✓ 中位数提交间隔: {intervals['median']:.2f} 小时")

        if results.get("weekly_frequency"):
            weekly = results["weekly_frequency"]
            print(f"✓ 周提交最多: {weekly['most_active_day']} ({weekly['most_active_count']} 次)")
            print(f"✓ 周提交最少: {weekly['least_active_day']} ({weekly['least_active_count']} 次)")

        print()

    # 步骤3: 可视化
    if config["visualize"]:
        print("步骤 3: 生成可视化图表")
        print("-" * 80)

        visualizer = CommitVisualizer(data_file=config["output_file"])

        if not visualizer.load_data():
            print("无法加载数据")
            sys.exit(1)

        print("正在创建图表...")
        visualizer.create_all_charts()
        print()

    # 完成信息
    print("=" * 80)
    print("处理完成！")
    print("=" * 80)
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("输出文件:")
    print(f"  - 数据文件: {config['output_file']}")
    print(f"  - 分析结果: results/analysis.json")
    print(f"  - 可视化图表: results/")

    # 验证结果
    print("\n结果验证:")
    print("-" * 80)

    # 检查文件是否存在
    files_to_check = [
        config["output_file"],
        "results/analysis.json",
        "results/heatmap.png",
        "results/frequency_curve.png",
        "results/weekend_weekday.png",
        "results/intervals.png"
    ]

    all_exist = True
    for file_path in files_to_check:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path) / 1024  # KB
            print(f"  ✓ {file_path} ({size:.2f} KB)")
        else:
            print(f"  ✗ {file_path} (不存在)")
            all_exist = False

    if all_exist:
        print("\n✓ 所有结果文件已成功生成！")
    else:
        print("\n⚠ 部分结果文件未生成，请检查错误信息")


if __name__ == "__main__":
    main()