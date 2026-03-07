"""
可视化模块测试
测试图表生成功能
"""

import unittest
import json
import os
import tempfile
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt

# 添加 src 目录到路径
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from visualizer import CommitVisualizer


class TestCommitVisualizer(unittest.TestCase):
    """测试提交可视化器"""

    def setUp(self):
        """设置测试环境"""
        # 创建临时数据文件
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "test_commits.json")

        # 创建测试数据
        test_data = []
        base_time = "2024-01-01T12:00:00Z"

        for i in range(20):
            commit = {
                "sha": f"commit{i}",
                "author": "Test User",
                "message": f"Test commit {i}",
                "date": base_time,
                "url": f"https://github.com/test/commit/commit{i}",
                "stats": {"additions": 10, "deletions": 5, "total": 15},
                "files": 1
            }
            test_data.append(commit)

        # 保存测试数据
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(test_data, f)

        self.visualizer = CommitVisualizer(data_file=self.data_file, output_dir=self.temp_dir)

    def tearDown(self):
        """清理测试环境"""
        # 删除临时文件
        if os.path.exists(self.data_file):
            os.remove(self.data_file)
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def test_load_data(self):
        """测试加载数据"""
        success = self.visualizer.load_data()
        self.assertTrue(success)
        self.assertEqual(len(self.visualizer.commits), 20)

    def test_load_nonexistent_file(self):
        """测试加载不存在的文件"""
        visualizer = CommitVisualizer(data_file="nonexistent.json")
        success = visualizer.load_data()
        self.assertFalse(success)

    def test_create_commit_heatmap(self):
        """测试创建提交时间热力图"""
        self.visualizer.load_data()
        heatmap_path = os.path.join(self.temp_dir, "heatmap.png")

        try:
            self.visualizer.create_commit_heatmap(save_path=heatmap_path)
            self.assertTrue(os.path.exists(heatmap_path))

            # 验证文件大小（应该有内容）
            file_size = os.path.getsize(heatmap_path)
            self.assertGreater(file_size, 0)
        except Exception as e:
            self.fail(f"创建热力图失败: {e}")

    def test_create_frequency_curve(self):
        """测试创建频率曲线图"""
        self.visualizer.load_data()
        curve_path = os.path.join(self.temp_dir, "frequency_curve.png")

        try:
            self.visualizer.create_frequency_curve(save_path=curve_path)
            self.assertTrue(os.path.exists(curve_path))

            # 验证文件大小
            file_size = os.path.getsize(curve_path)
            self.assertGreater(file_size, 0)
        except Exception as e:
            self.fail(f"创建频率曲线图失败: {e}")

    def test_create_weekend_vs_weekday(self):
        """测试创建工作日vs周末对比图"""
        self.visualizer.load_data()
        comparison_path = os.path.join(self.temp_dir, "weekend_weekday.png")

        try:
            self.visualizer.create_weekend_vs_weekday(save_path=comparison_path)
            self.assertTrue(os.path.exists(comparison_path))

            # 验证文件大小
            file_size = os.path.getsize(comparison_path)
            self.assertGreater(file_size, 0)
        except Exception as e:
            self.fail(f"创建对比图失败: {e}")

    def test_create_commit_interval_distribution(self):
        """测试创建提交间隔分布图"""
        self.visualizer.load_data()
        intervals_path = os.path.join(self.temp_dir, "intervals.png")

        try:
            self.visualizer.create_commit_interval_distribution(save_path=intervals_path)
            self.assertTrue(os.path.exists(intervals_path))

            # 验证文件大小
            file_size = os.path.getsize(intervals_path)
            self.assertGreater(file_size, 0)
        except Exception as e:
            self.fail(f"创建间隔分布图失败: {e}")

    def test_create_all_charts(self):
        """测试创建所有图表"""
        self.visualizer.load_data()

        try:
            self.visualizer.create_all_charts()

            # 验证所有图表都已创建
            expected_files = [
                "heatmap.png",
                "frequency_curve.png",
                "weekend_weekday.png",
                "intervals.png"
            ]

            for filename in expected_files:
                filepath = os.path.join(self.temp_dir, filename)
                self.assertTrue(
                    os.path.exists(filepath),
                    f"图表 {filename} 未创建"
                )

                # 验证文件大小
                file_size = os.path.getsize(filepath)
                self.assertGreater(file_size, 0, f"图表 {filename} 为空")
        except Exception as e:
            self.fail(f"创建所有图表失败: {e}")

    def test_create_charts_with_empty_data(self):
        """测试空数据时创建图表"""
        empty_commits = []
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(empty_commits, f)

        visualizer = CommitVisualizer(data_file=self.data_file, output_dir=self.temp_dir)

        # 空数据时应该不报错，但不创建文件
        try:
            visualizer.create_all_charts()

            # 验证没有创建图表文件
            expected_files = [
                "heatmap.png",
                "frequency_curve.png",
                "weekend_weekday.png",
                "intervals.png"
            ]

            for filename in expected_files:
                filepath = os.path.join(self.temp_dir, filename)
                self.assertFalse(
                    os.path.exists(filepath),
                    f"空数据时不应创建图表 {filename}"
                )
        except Exception as e:
            self.fail(f"空数据测试失败: {e}")


class TestVisualizerOutput(unittest.TestCase):
    """测试可视化器输出质量"""

    def setUp(self):
        """设置测试环境"""
        # 创建临时数据文件
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "test_commits.json")

        # 创建测试数据（包含不同时间段）
        test_data = []
        base_time = "2024-01-01T00:00:00Z"

        for i in range(50):
            hour = (i * 3) % 24  # 覆盖不同小时
            day_of_week = i % 7  # 覆盖不同星期

            commit = {
                "sha": f"commit{i}",
                "author": "Test User",
                "message": f"Test commit {i}",
                "date": f"2024-01-01T{hour:02d}:00:00Z",
                "url": f"https://github.com/test/commit/commit{i}",
                "stats": {"additions": 10, "deletions": 5, "total": 15},
                "files": 1
            }
            test_data.append(commit)

        # 保存测试数据
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(test_data, f)

        self.visualizer = CommitVisualizer(data_file=self.data_file, output_dir=self.temp_dir)

    def tearDown(self):
        """清理测试环境"""
        # 删除临时文件
        if os.path.exists(self.data_file):
            os.remove(self.data_file)
        if os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def test_heatmap_structure(self):
        """测试热力图结构"""
        self.visualizer.load_data()
        heatmap_path = os.path.join(self.temp_dir, "heatmap.png")

        try:
            self.visualizer.create_commit_heatmap(save_path=heatmap_path)

            # 验证图表可以正常打开
            plt.figure()
            img = plt.imread(heatmap_path)
            plt.close()

            self.assertEqual(img.shape[2], 3)  # RGB 图像
            self.assertGreater(img.shape[0], 0)  # 有高度
            self.assertGreater(img.shape[1], 0)  # 有宽度
        except Exception as e:
            self.fail(f"热力图结构验证失败: {e}")

    def test_curve_chart_structure(self):
        """测试曲线图结构"""
        self.visualizer.load_data()
        curve_path = os.path.join(self.temp_dir, "frequency_curve.png")

        try:
            self.visualizer.create_frequency_curve(save_path=curve_path)

            # 验证图表可以正常打开
            plt.figure()
            img = plt.imread(curve_path)
            plt.close()

            self.assertEqual(img.shape[2], 3)  # RGB 图像
            self.assertGreater(img.shape[0], 0)
            self.assertGreater(img.shape[1], 0)
        except Exception as e:
            self.fail(f"曲线图结构验证失败: {e}")

    def test_comparison_chart_structure(self):
        """测试对比图结构"""
        self.visualizer.load_data()
        comparison_path = os.path.join(self.temp_dir, "weekend_weekday.png")

        try:
            self.visualizer.create_weekend_vs_weekday(save_path=comparison_path)

            # 验证图表可以正常打开
            plt.figure()
            img = plt.imread(comparison_path)
            plt.close()

            self.assertEqual(img.shape[2], 3)  # RGB 图像
            self.assertGreater(img.shape[0], 0)
            self.assertGreater(img.shape[1], 0)
        except Exception as e:
            self.fail(f"对比图结构验证失败: {e}")


if __name__ == "__main__":
    unittest.main()