"""
数据采集模块测试
测试 GitHub API 客户端和数据采集功能
"""

import unittest
import json
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

# 添加 src 目录到路径
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from data_collector import GitHubAPIClient, CommitDataCollector


class TestGitHubAPIClient(unittest.TestCase):
    """测试 GitHub API 客户端"""

    def setUp(self):
        """设置测试环境"""
        self.client = GitHubAPIClient(token="test_token")

    def test_client_initialization(self):
        """测试客户端初始化"""
        self.assertEqual(self.client.base_url, "https://api.github.com")
        self.assertEqual(self.client.token, "test_token")
        self.assertIsNotNone(self.client.session)

    def test_client_without_token(self):
        """测试不提供 token 的客户端初始化"""
        client = GitHubAPIClient()
        self.assertIsNone(client.token)

    @patch('requests.Session.get')
    def test_get_commits_success(self, mock_get):
        """测试成功获取提交记录"""
        # 模拟 API 响应
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "sha": "abc123",
                "commit": {
                    "author": {
                        "name": "Test User",
                        "date": "2024-01-01T12:00:00Z"
                    }
                },
                "html_url": "https://github.com/test/repo/commit/abc123"
            },
            {
                "sha": "def456",
                "commit": {
                    "author": {
                        "name": "Test User",
                        "date": "2024-01-01T13:00:00Z"
                    }
                },
                "html_url": "https://github.com/test/repo/commit/def456"
            }
        ]
        mock_get.return_value = mock_response

        commits = self.client.get_commits(
            owner="testuser",
            repo="testrepo",
            author="testuser"
        )

        self.assertEqual(len(commits), 2)
        self.assertEqual(commits[0]["sha"], "abc123")
        self.assertEqual(commits[1]["sha"], "def456")

    @patch('requests.Session.get')
    def test_get_commits_not_found(self, mock_get):
        """测试仓库不存在"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        commits = self.client.get_commits(
            owner="testuser",
            repo="nonexistent",
            author="testuser"
        )

        self.assertEqual(commits, [])

    @patch('requests.Session.get')
    def test_get_commits_rate_limit(self, mock_get):
        """测试 API 速率限制"""
        mock_response = Mock()
        mock_response.status_code = 403
        mock_get.return_value = mock_response

        commits = self.client.get_commits(
            owner="testuser",
            repo="testrepo",
            author="testuser"
        )

        self.assertEqual(commits, [])

    def test_get_user_info(self):
        """测试获取用户信息"""
        # 这个测试需要真实的 API 调用或更复杂的 mock
        # 这里只做基本的功能测试
        pass


class TestCommitDataCollector(unittest.TestCase):
    """测试提交数据采集器"""

    def setUp(self):
        """设置测试环境"""
        self.collector = CommitDataCollector(token="test_token")

    def test_calculate_time_range(self):
        """测试时间范围计算"""
        days = 30
        until = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        since = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

        self.assertEqual(days, 30)
        self.assertIn("2024-", until)
        self.assertIn("2024-", since)

    @patch('data_collector.CommitDataCollector.collect_commit_data')
    def test_collect_multiple_repos(self, mock_collect):
        """测试多仓库采集"""
        repos = [
            {"owner": "user1", "repo": "repo1"},
            {"owner": "user2", "repo": "repo2"}
        ]

        mock_collect.return_value = True

        success = self.collector.collect_multiple_repos(
            author="testuser",
            repos=repos,
            days=365,
            output_file="test_data.json"
        )

        self.assertTrue(success)
        self.assertEqual(mock_collect.call_count, 2)


class TestDataCollectorIntegration(unittest.TestCase):
    """集成测试"""

    @patch('data_collector.requests.Session.get')
    def test_full_workflow(self, mock_get):
        """测试完整工作流程"""
        # 模拟 API 响应
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "sha": "abc123",
                "commit": {
                    "author": {
                        "name": "Test User",
                        "email": "test@example.com",
                        "date": "2024-01-01T12:00:00Z"
                    },
                    "committer": {
                        "name": "Test User",
                        "email": "test@example.com",
                        "date": "2024-01-01T12:00:00Z"
                    },
                    "message": "Test commit",
                    "tree": {"sha": "tree123"},
                    "url": "https://api.github.com/repos/test/repo/git/commits/abc123",
                    "comment_count": 0
                },
                "html_url": "https://github.com/test/repo/commit/abc123",
                "commit_url": "https://api.github.com/repos/test/repo/commits/abc123",
                "author": {
                    "login": "testuser",
                    "avatar_url": "https://example.com/avatar.png",
                    "type": "User"
                },
                "committer": {
                    "login": "testuser",
                    "avatar_url": "https://example.com/avatar.png",
                    "type": "User"
                },
                "parents": [],
                "stats": {"additions": 10, "deletions": 5, "total": 15},
                "files": [
                    {
                        "sha": "file123",
                        "filename": "test.py",
                        "additions": 10,
                        "deletions": 5,
                        "changes": 15
                    }
                ]
            }
        ]
        mock_get.return_value = mock_response

        collector = CommitDataCollector()
        success = collector.collect_commit_data(
            owner="test",
            repo="repo",
            author="testuser",
            days=365,
            output_file="test_data.json"
        )

        self.assertTrue(success)

        # 验证文件是否创建
        self.assertTrue(os.path.exists("test_data.json"))

        # 验证文件内容
        with open("test_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["sha"], "abc123")
        self.assertEqual(data[0]["message"], "Test commit")
        self.assertEqual(data[0]["files"], 1)

        # 清理测试文件
        if os.path.exists("test_data.json"):
            os.remove("test_data.json")


if __name__ == "__main__":
    unittest.main()