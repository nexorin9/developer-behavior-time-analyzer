"""
数据分析模块
分析提交时间分布，计算各种指标
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import numpy as np
import pandas as pd


class CommitAnalyzer:
    """提交数据分析师"""

    def __init__(self, data_file: str = "data/commits.json"):
        """
        初始化分析器

        Args:
            data_file: 数据文件路径
        """
        self.data_file = data_file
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

    def calculate_commit_frequency(self) -> Dict[str, int]:
        """
        计算提交频率

        Returns:
            按时间段分类的提交频率统计
        """
        if not self.commits:
            return {}

        # 转换为 pandas DataFrame
        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])

        # 按小时统计
        df["hour"] = df["date"].dt.hour
        hourly_counts = df["hour"].value_counts().sort_index()

        # 按天统计
        df["date_str"] = df["date"].dt.date
        daily_counts = df["date_str"].value_counts().sort_index()

        # 按周统计
        df["week"] = df["date"].dt.isocalendar().week
        weekly_counts = df.groupby("week").size().sort_index()
        weekly_counts = {int(k): int(v) for k, v in weekly_counts.items()}

        return {
            "hourly": {int(k): int(v) for k, v in hourly_counts.items()},
            "daily": {str(k): int(v) for k, v in daily_counts.items()},
            "weekly": weekly_counts
        }

    def analyze_daily_rhythm(self) -> Dict:
        """
        分析昼夜节律

        Returns:
            昼夜节律分析结果
        """
        if not self.commits:
            return {}

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df["hour"] = df["date"].dt.hour
        df["day_of_week"] = df["date"].dt.dayofweek  # 0=周一, 6=周日

        # 按小时统计提交数
        hourly_counts = df.groupby("hour").size()

        # 计算高峰时段
        peak_hour = hourly_counts.idxmax()
        peak_count = hourly_counts.max()

        # 计算低谷时段
        trough_hour = hourly_counts.idxmin()
        trough_count = hourly_counts.min()

        # 计算平均工作时长（有提交的时段）
        active_hours = hourly_counts[hourly_counts > 0]
        avg_active_hours = active_hours.mean() if len(active_hours) > 0 else 0

        # 计算周末工作率
        weekend_commits = df[df["day_of_week"] >= 5]
        weekend_rate = len(weekend_commits) / len(df) if len(df) > 0 else 0

        # 计算工作日 vs 周末提交分布
        weekday_commits = df[df["day_of_week"] < 5]
        weekday_rate = len(weekday_commits) / len(df) if len(df) > 0 else 0

        # 转换 hourly_distribution 为普通字典
        hourly_dist = {str(k): int(v) for k, v in hourly_counts.items()}

        return {
            "peak_hour": peak_hour,
            "peak_count": peak_count,
            "trough_hour": trough_hour,
            "trough_count": trough_count,
            "avg_active_hours": avg_active_hours,
            "weekend_rate": weekend_rate,
            "weekday_rate": weekday_rate,
            "hourly_distribution": hourly_dist
        }

    def calculate_weekend_work_rate(self) -> Dict:
        """
        计算周末工作率

        Returns:
            周末工作率分析结果
        """
        if not self.commits:
            return {}

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df["day_of_week"] = df["date"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"] >= 5

        # 总提交数
        total_commits = len(df)

        # 周末提交数
        weekend_commits = df[df["is_weekend"]]
        weekend_count = len(weekend_commits)

        # 工作日提交数
        weekday_commits = df[~df["is_weekend"]]
        weekday_count = len(weekday_commits)

        # 周末工作率
        weekend_rate = weekend_count / total_commits if total_commits > 0 else 0

        # 每天周末提交数
        weekend_by_day = weekend_commits.groupby(weekend_commits["date"].dt.date).size()
        weekend_by_day = {str(k): int(v) for k, v in weekend_by_day.items()}

        # 每天工作日提交数
        weekday_by_day = weekday_commits.groupby(weekday_commits["date"].dt.date).size()
        weekday_by_day = {str(k): int(v) for k, v in weekday_by_day.items()}

        return {
            "total_commits": total_commits,
            "weekend_commits": weekend_count,
            "weekday_commits": weekday_count,
            "weekend_rate": weekend_rate,
            "weekday_rate": 1 - weekend_rate if total_commits > 0 else 0,
            "weekend_by_day": weekend_by_day,
            "weekday_by_day": weekday_by_day
        }

    def analyze_commit_intervals(self) -> Dict:
        """
        分析提交间隔

        Returns:
            提交间隔分析结果
        """
        if not self.commits:
            return {}

        df = pd.DataFrame(self.commits)
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date")

        # 计算相邻提交之间的时间差（小时）
        df["next_commit"] = df["date"].shift(-1)
        df["time_diff_hours"] = (df["next_commit"] - df["date"]).dt.total_seconds() / 3600

        # 移除最后一条记录（没有下一个提交）
        df = df.dropna(subset=["time_diff_hours"])

        # 统计间隔分布
        intervals = df["time_diff_hours"]
        stats = {
            "mean": float(intervals.mean()),
            "median": float(intervals.median()),
            "min": float(intervals.min()),
            "max": float(intervals.max()),
            "std": float(intervals.std()),
            "percentiles": {
                "25": float(intervals.quantile(0.25)),
                "50": float(intervals.quantile(0.50)),
                "75": float(intervals.quantile(0.75)),
                "90": float(intervals.quantile(0.90)),
                "95": float(intervals.quantile(0.95)),
                "99": float(intervals.quantile(0.99))
            }
        }

        # 间隔分类
        short_intervals = len(intervals[intervals < 1])  # < 1小时
        medium_intervals = len(intervals[(intervals >= 1) & (intervals < 24)])  # 1-24小时
        long_intervals = len(intervals[intervals >= 24])  # >= 24小时

        stats["interval_distribution"] = {
            "short_interval_count": int(short_intervals),
            "medium_interval_count": int(medium_intervals),
            "long_interval_count": int(long_intervals),
            "short_interval_rate": short_intervals / len(intervals) if len(intervals) > 0 else 0,
            "medium_interval_rate": medium_intervals / len(intervals) if len(intervals) > 0 else 0,
            "long_interval_rate": long_intervals / len(intervals) if len(intervals) > 0 else 0
        }

        return stats

    def analyze_all(self) -> Dict:
        """
        执行所有分析

        Returns:
            完整的分析结果
        """
        if not self.commits:
            return {}

        results = {
            "commit_frequency": self.calculate_commit_frequency(),
            "daily_rhythm": self.analyze_daily_rhythm(),
            "weekend_work_rate": self.calculate_weekend_work_rate(),
            "commit_intervals": self.analyze_commit_intervals()
        }

        return results

    def save_results(self, results: Dict, output_file: str = "results/analysis.json"):
        """
        保存分析结果

        Args:
            results: 分析结果
            output_file: 输出文件路径
        """
        import os
        import json
        import numpy as np
        from datetime import date, datetime, timedelta

        # 转换 numpy 类型为 Python 原生类型
        def convert_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, date):
                return obj.isoformat()
            elif isinstance(obj, datetime):
                return obj.isoformat()
            elif isinstance(obj, timedelta):
                return str(obj)
            elif isinstance(obj, dict):
                return {k: convert_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_types(item) for item in obj]
            return obj

        converted_results = convert_types(results)

        os.makedirs("/".join(output_file.split("/")[:-1]), exist_ok=True)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(converted_results, f, indent=2, ensure_ascii=False)

        print(f"分析结果已保存到 {output_file}")