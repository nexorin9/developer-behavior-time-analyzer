#!/usr/bin/env python
"""
主程序
集成数据采集、分析和可视化模块，提供命令行接口
"""

import argparse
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
    parser = argparse.ArgumentParser(
        description="Developer Behavior Time Analyzer - 分析开发者提交习惯",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 采集单个仓库的数据
  python main.py --username <username> --repo <repo> --days 365

  # 采集多个仓库的数据
  python main.py --username <username> --repos repo1,repo2 --days 365

  # 采集并分析数据
  python main.py --username <username> --repo <repo> --analyze

  # 采集、分析并生成图表
  python main.py --username <username> --repo <repo> --visualize
        """
    )

    parser.add_argument(
        "--username",
        type=str,
        help="GitHub 用户名"
    )

    parser.add_argument(
        "--repo",
        type=str,
        help="仓库名称（单个仓库）"
    )

    parser.add_argument(
        "--repos",
        type=str,
        help="多个仓库名称，用逗号分隔（例如：repo1,repo2）"
    )

    parser.add_argument(
        "--days",
        type=int,
        default=365,
        help="采集最近多少天的数据（默认：365）"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data/commits.json",
        help="输出数据文件路径（默认：data/commits.json）"
    )

    parser.add_argument(
        "--analyze",
        action="store_true",
        help="执行数据分析"
    )

    parser.add_argument(
        "--visualize",
        action="store_true",
        help="生成可视化图表"
    )

    parser.add_argument(
        "--api-token",
        type=str,
        help="GitHub API Token（可选，用于提高 API 限制）"
    )

    args = parser.parse_args()

    # 验证参数
    if not args.username:
        print("错误：必须提供 --username 参数")
        parser.print_help()
        sys.exit(1)

    if not args.repo and not args.repos:
        print("错误：必须提供 --repo 或 --repos 参数")
        parser.print_help()
        sys.exit(1)

    # 显示启动信息
    print("=" * 60)
    print("Developer Behavior Time Analyzer")
    print("=" * 60)
    print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 步骤1: 数据采集
    if args.visualize or args.analyze:
        print("步骤 1: 数据采集")
        print("-" * 60)

        collector = CommitDataCollector(token=args.api_token)

        if args.repos:
            # 多仓库采集
            repos = [r.strip() for r in args.repos.split(",")]
            repo_list = [{"owner": args.username, "repo": r} for r in repos]

            success = collector.collect_multiple_repos(
                author=args.username,
                repos=repo_list,
                days=args.days,
                output_file=args.output
            )
        else:
            # 单仓库采集
            success = collector.collect_commit_data(
                owner=args.username,
                repo=args.repo,
                author=args.username,
                days=args.days,
                output_file=args.output
            )

        if not success:
            print("数据采集失败")
            sys.exit(1)

        print()
    else:
        print("跳过数据采集（仅查看帮助）")
        print()

    # 步骤2: 数据分析
    if args.analyze or args.visualize:
        print("步骤 2: 数据分析")
        print("-" * 60)

        analyzer = CommitAnalyzer(data_file=args.output)

        if not analyzer.load_data():
            print("无法加载数据")
            sys.exit(1)

        # 执行分析
        results = analyzer.analyze_all()

        # 保存分析结果
        output_dir = "/".join(args.output.split("/")[:-1])
        os.makedirs(output_dir, exist_ok=True)
        analyzer.save_results(results, "results/analysis.json")

        # 打印关键指标
        print("\n关键指标:")
        print("-" * 60)

        if results["daily_rhythm"]:
            rhythm = results["daily_rhythm"]
            print(f"✓ 高峰时段: {rhythm['peak_hour']}:00")
            print(f"✓ 平均工作时长: {rhythm['avg_active_hours']:.2f} 小时/天")
            print(f"✓ 周末工作率: {rhythm['weekend_rate']:.2%}")

        if results["commit_intervals"]:
            intervals = results["commit_intervals"]
            print(f"✓ 平均提交间隔: {intervals['mean']:.2f} 小时")
            print(f"✓ 中位数提交间隔: {intervals['median']:.2f} 小时")

        print()

    # 步骤3: 可视化
    if args.visualize:
        print("步骤 3: 生成可视化图表")
        print("-" * 60)

        visualizer = CommitVisualizer(data_file=args.output)

        if not visualizer.load_data():
            print("无法加载数据")
            sys.exit(1)

        visualizer.create_all_charts()
        print()

    # 完成
    print("=" * 60)
    print("处理完成！")
    print("=" * 60)
    print(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()