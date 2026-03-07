"""
可视化模块
生成提交时间热力图、频率曲线图、工作习惯聚类图等可视化图表
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, Optional
import os


class CommitVisualizer:
    """提交数据可视化器"""

    def __init__(self, data_file: str = "data/commits.json", output_dir: str = "results"):
        """
        初始化可视化器

        Args:
            data_file: 数据文件路径
            output_dir: 输出目录
        """
        self.data_file = data_file
        self.output_dir = output_dir
        self.commits = []

    def load_data(self) -> bool:
        """
        加载提交数据

        Returns:
            是否成功加载
        """
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                self.commits = json.load(f)
            print(f"加载了 {len(self.commits)} 条提交记录")
            return True
        except FileNotFoundError:
            print(f"数据文件不存在: {self.data_file}")
            return False
        except json.JSONDecodeError as e:
            print(f"数据文件格式错误: {e}")
            return False

    def create_commit_heatmap(self, save_path: Optional[str] = None) -> None:
        """
        创建提交时间热力图

        Args:
            save_path: 保存路径（默认为 results/heatmap.png）
        """
        if not self.commits:
            return

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df["hour"] = df["date"].dt.hour
        df["day_of_week"] = df["date"].dt.dayofweek

        # 创建按小时和星期几的计数矩阵
        heatmap_data = df.groupby(["day_of_week", "hour"]).size().unstack(fill_value=0)

        # 设置星期几的标签
        days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        heatmap_data.index = days

        # 创建热力图
        plt.figure(figsize=(12, 6))
        sns.heatmap(
            heatmap_data,
            cmap="YlOrRd",
            cbar_kws={"label": "提交数量"}
        )
        plt.title("代码提交时间热力图", fontsize=14, fontweight='bold')
        plt.xlabel("小时", fontsize=12)
        plt.ylabel("星期", fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()

        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, "heatmap.png")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"热力图已保存到 {save_path}")
        plt.close()

    def create_frequency_curve(self, save_path: Optional[str] = None) -> None:
        """
        创建提交频率曲线图

        Args:
            save_path: 保存路径（默认为 results/frequency_curve.png）
        """
        if not self.commits:
            return

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df["date_str"] = df["date"].dt.date

        # 按天统计提交数
        daily_counts = df.groupby("date_str").size()

        # 创建曲线图
        plt.figure(figsize=(14, 6))
        plt.plot(
            daily_counts.index,
            daily_counts.values,
            linewidth=1.5,
            color='#2E86AB',
            alpha=0.8
        )

        # 添加平均线
        mean_count = daily_counts.mean()
        plt.axhline(
            y=mean_count,
            color='#E74C3C',
            linestyle='--',
            linewidth=2,
            label=f'平均值: {mean_count:.2f}'
        )

        # 添加标准差范围
        std_count = daily_counts.std()
        plt.fill_between(
            daily_counts.index,
            mean_count - std_count,
            mean_count + std_count,
            alpha=0.2,
            color='#E74C3C'
        )

        plt.title("提交频率曲线图", fontsize=14, fontweight='bold')
        plt.xlabel("日期", fontsize=12)
        plt.ylabel("每日提交数", fontsize=12)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, "frequency_curve.png")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"频率曲线图已保存到 {save_path}")
        plt.close()

    def create_weekend_vs_weekday(self, save_path: Optional[str] = None) -> None:
        """
        创建工作日vs周末提交对比图

        Args:
            save_path: 保存路径（默认为 results/weekend_weekday.png）
        """
        if not self.commits:
            return

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df["day_of_week"] = df["date"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"] >= 5

        # 按天统计
        daily_stats = df.groupby(["date", "is_weekend"]).size().unstack(fill_value=0)
        daily_stats.columns = ["工作日", "周末"]

        # 创建堆叠柱状图
        fig, ax = plt.subplots(figsize=(14, 6))

        x = np.arange(len(daily_stats))
        width = 0.35

        ax.bar(
            x - width/2,
            daily_stats["工作日"],
            width,
            label="工作日",
            color='#3498DB',
            alpha=0.8
        )

        ax.bar(
            x + width/2,
            daily_stats["周末"],
            width,
            label="周末",
            color='#E74C3C',
            alpha=0.8
        )

        ax.set_title("工作日 vs 周末提交对比", fontsize=14, fontweight='bold')
        ax.set_xlabel("日期", fontsize=12)
        ax.set_ylabel("提交数", fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(daily_stats.index, rotation=45)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, "weekend_weekday.png")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"周末vs工作日对比图已保存到 {save_path}")
        plt.close()

    def create_commit_interval_distribution(self, save_path: Optional[str] = None) -> None:
        """
        创建提交间隔分布直方图

        Args:
            save_path: 保存路径（默认为 results/intervals.png）
        """
        if not self.commits:
            return

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        # 计算相邻提交之间的时间差（小时）
        df["next_commit"] = df["date"].shift(-1)
        df["time_diff_hours"] = (df["next_commit"] - df["date"]).dt.total_seconds() / 3600
        df = df.dropna(subset=["time_diff_hours"])

        # 创建直方图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # 直方图
        ax1.hist(
            df["time_diff_hours"],
            bins=30,
            color='#2E86AB',
            alpha=0.7,
            edgecolor='black'
        )
        ax1.set_title("提交间隔分布", fontsize=12, fontweight='bold')
        ax1.set_xlabel("间隔时间（小时）", fontsize=10)
        ax1.set_ylabel("频数", fontsize=10)
        ax1.grid(True, alpha=0.3)

        # 箱线图
        ax2.boxplot(
            df["time_diff_hours"],
            vert=True,
            patch_artist=True,
            widths=0.5
        )
        ax2.set_title("提交间隔箱线图", fontsize=12, fontweight='bold')
        ax2.set_ylabel("间隔时间（小时）", fontsize=10)
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()

        # 保存图表
        if save_path is None:
            save_path = os.path.join(self.output_dir, "intervals.png")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"提交间隔分布图已保存到 {save_path}")
        plt.close()

    def create_all_charts(self) -> None:
        """
        创建所有可视化图表
        """
        if not self.commits:
            print("没有数据，无法创建图表")
            return

        print("开始创建可视化图表...")

        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)

        # 创建各种图表
        self.create_commit_heatmap()
        self.create_frequency_curve()
        self.create_weekend_vs_weekday()
        self.create_commit_interval_distribution()

        print("所有图表已创建完成！")