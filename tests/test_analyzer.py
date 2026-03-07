"""
数据分析模块测试
测试各种分析方法
"""

import unittest
import json
import os
import tempfile
from datetime import datetime, timedelta

# 添加 src 目录到路径
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analyzer import CommitAnalyzer


class TestCommitAnalyzer(unittest.TestCase):
    """测试提交分析器"""

    def setUp(self):
        """设置测试环境"""
        # 创建临时数据文件
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "test_commits.json")

        # 创建测试数据
        test_data = []
        base_time = datetime.utcnow()

        for i in range(10):
            commit = {
                "sha": f"commit{i}",
                "author": "Test User",
                "author_email": "test@example.com",
                "committer": "Test User",
                "committer_email": "test@example.com",
                "message": f"Test commit {i}",
                "date": (base_time - timedelta(hours=i * 2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "url": f"https://github.com/test/commit/commit{i}",
                "stats": {"additions": 10, "deletions": 5, "total": 15},
                "files": 1
            }
            test_data.append(commit)

        # 保存测试数据
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(test_data, f)

        self.analyzer = CommitAnalyzer(data_file=self.data_file)

    def tearDown(self):
        """清理测试环境"""
        # 删除临时文件
        if os.path.exists(self.data_file):
            os.remove(self.data_file)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)

    def test_load_data(self):
        """测试加载数据"""
        success = self.analyzer.load_data()
        self.assertTrue(success)
        self.assertEqual(len(self.analyzer.commits), 10)

    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        analyzer = CommitAnalyzer(data_file="nonexistent.json")
        success = analyzer.load_data()
        self.assertFalse(success)

    def test_calculate_commit_frequency(self):
        """测试提交频率计算"""
        self.analyzer.load_data()
        freq = self.analyzer.calculate_commit_frequency()

        # 验证返回的数据结构
        self.assertIn("hourly", freq)
        self.assertIn("daily", freq)
        self.assertIn("weekly", freq)

        # 验证数据类型
        self.assertIsInstance(freq["hourly"], dict)
        self.assertIsInstance(freq["daily"], dict)
        self.assertIsInstance(freq["weekly"], dict)

    def test_analyze_daily_rhythm(self):
        """测试昼夜节律分析"""
        self.analyzer.load_data()
        rhythm = self.analyzer.analyze_daily_rhythm()

        # 验证返回的数据结构
        self.assertIn("peak_hour", rhythm)
        self.assertIn("trough_hour", rhythm)
        self.assertIn("avg_active_hours", rhythm)
        self.assertIn("weekend_rate", rhythm)
        self.assertIn("weekday_rate", rhythm)

        # 验证数据类型
        self.assertIsInstance(rhythm["peak_hour"], int)
        self.assertIsInstance(rhythm["weekend_rate"], float)
        self.assertIsInstance(rhythm["weekday_rate"], float)

    def test_calculate_weekend_work_rate(self):
        """测试周末工作率计算"""
        self.analyzer.load_data()
        weekend = self.analyzer.calculate_weekend_work_rate()

        # 验证返回的数据结构
        self.assertIn("total_commits", weekend)
        self.assertIn("weekend_commits", weekend)
        self.assertIn("weekday_commits", weekend)
        self.assertIn("weekend_rate", weekend)

        # 验证数据一致性
        self.assertEqual(
            weekend["total_commits"],
            weekend["weekend_commits"] + weekend["weekday_commits"]
        )

    def test_analyze_commit_intervals(self):
        """测试提交间隔分析"""
        self.analyzer.load_data()
        intervals = self.analyzer.analyze_commit_intervals()

        # 验证返回的数据结构
        self.assertIn("mean", intervals)
        self.assertIn("median", intervals)
        self.assertIn("min", intervals)
        self.assertIn("max", intervals)
        self.assertIn("percentiles", intervals)

        # 验证数据类型
        self.assertIsInstance(intervals["mean"], float)
        self.assertIsInstance(intervals["median"], float)
        self.assertIsInstance(intervals["min"], float)
        self.assertIsInstance(intervals["max"], float)

        # 验证百分位数数据
        self.assertIn("25", intervals["percentiles"])
        self.assertIn("50", intervals["percentiles"])
        self.assertIn("75", intervals["percentiles"])
        self.assertIn("90", intervals["percentiles"])
        self.assertIn("95", intervals["percentiles"])
        self.assertIn("99", intervals["percentiles"])

    def test_analyze_all(self):
        """测试所有分析"""
        self.analyzer.load_data()
        results = self.analyzer.analyze_all()

        # 验证返回的数据结构
        self.assertIn("commit_frequency", results)
        self.assertIn("daily_rhythm", results)
        self.assertIn("weekend_work_rate", results)
        self.assertIn("commit_intervals", results)

        # 验证所有分析结果
        self.assertIsInstance(results["commit_frequency"], dict)
        self.assertIsInstance(results["daily_rhythm"], dict)
        self.assertIsInstance(results["weekend_work_rate"], dict)
        self.assertIsInstance(results["commit_intervals"], dict)

    def test_save_results(self):
        """测试保存分析结果"""
        self.analyzer.load_data()
        results = self.analyzer.analyze_all()

        output_file = os.path.join(self.temp_dir, "analysis.json")
        success = self.analyzer.save_results(results, output_file)

        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_file))

        # 验证文件内容
        with open(output_file, "r", encoding="utf-8") as f:
            saved_results = json.load(f)

        self.assertEqual(saved_results["commit_frequency"]["hourly"], results["commit_frequency"]["hourly"])


class TestAnalyzerEdgeCases(unittest.TestCase):
    """测试边界情况"""

    def test_empty_data(self):
        """测试空数据"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        temp_file.write("[]")
        temp_file.close()

        try:
            analyzer = CommitAnalyzer(data_file=temp_file.name)
            analyzer.load_data()

            # 空数据时所有分析应该返回空或合理值
            results = analyzer.analyze_all()

            self.assertIsInstance(results["commit_frequency"], dict)
            self.assertIsInstance(results["daily_rhythm"], dict)
            self.assertIsInstance(results["weekend_work_rate"], dict)
            self.assertIsInstance(results["commit_intervals"], dict)
        finally:
            os.unlink(temp_file.name)

    def test_single_commit(self):
        """测试单条提交数据"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        single_commit = {
            "sha": "abc123",
            "author": "Test User",
            "message": "Test commit",
            "date": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "url": "https://github.com/test/commit/abc123",
            "stats": {"additions": 10, "deletions": 5, "total": 15},
            "files": 1
        }
        json.dump([single_commit], temp_file)
        temp_file.close()

        try:
            analyzer = CommitAnalyzer(data_file=temp_file.name)
            analyzer.load_data()

            results = analyzer.analyze_all()

            # 单条提交时应该有合理的结果
            self.assertIsInstance(results["commit_frequency"], dict)
            self.assertIsInstance(results["daily_rhythm"], dict)
        finally:
            os.unlink(temp_file.name)


if __name__ == "__main__":
    unittest.main()