"""
数据采集模块
从 GitHub API 采集开发者的 commit 历史数据
"""

import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time


class GitHubAPIClient:
    """GitHub API 客户端"""

    def __init__(self, token: Optional[str] = None):
        """
        初始化 GitHub API 客户端

        Args:
            token: GitHub 个人访问令牌（可选，用于提高 API 限制）
        """
        self.base_url = "https://api.github.com"
        self.token = token
        self.session = requests.Session()

        if self.token:
            self.session.headers.update({
                "Authorization": f"token {self.token}",
                "Accept": "application/vnd.github.v3+json"
            })

    def get_commits(
        self,
        owner: str,
        repo: str,
        author: str,
        since: Optional[str] = None,
        until: Optional[str] = None,
        per_page: int = 100
    ) -> List[Dict]:
        """
        获取指定仓库中指定作者的提交记录

        Args:
            owner: 仓库所有者用户名
            repo: 仓库名称
            author: 作者用户名
            since: 开始时间（ISO 8601 格式，如 "2024-01-01T00:00:00Z"）
            until: 结束时间（ISO 8601 格式）
            per_page: 每页返回的提交数量

        Returns:
            提交记录列表
        """
        commits = []
        page = 1

        while True:
            params = {
                "author": author,
                "per_page": per_page,
                "page": page
            }

            if since:
                params["since"] = since
            if until:
                params["until"] = until

            try:
                response = self.session.get(
                    f"{self.base_url}/repos/{owner}/{repo}/commits",
                    params=params
                )

                if response.status_code == 404:
                    print(f"仓库 {owner}/{repo} 不存在或无权限访问")
                    return []

                response.raise_for_status()
                data = response.json()

                if not data:
                    break

                commits.extend(data)
                page += 1

                # 如果返回的提交数少于 per_page，说明已获取最后一页
                if len(data) < per_page:
                    break

                # 避免触发 API 限制
                time.sleep(0.5)

            except requests.exceptions.RequestException as e:
                print(f"获取提交记录失败: {e}")
                return []

        return commits

    def get_user_info(self, username: str) -> Optional[Dict]:
        """
        获取用户基本信息

        Args:
            username: GitHub 用户名

        Returns:
            用户信息字典
        """
        try:
            response = self.session.get(f"{self.base_url}/users/{username}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取用户信息失败: {e}")
            return None


class CommitDataCollector:
    """提交数据采集器"""

    def __init__(self, token: Optional[str] = None):
        """
        初始化数据采集器

        Args:
            token: GitHub 个人访问令牌
        """
        self.api_client = GitHubAPIClient(token)

    def collect_commit_data(
        self,
        owner: str,
        repo: str,
        author: str,
        days: int = 365,
        output_file: str = "data/commits.json"
    ) -> bool:
        """
        采集指定开发者在指定仓库中的提交数据

        Args:
            owner: 仓库所有者用户名
            repo: 仓库名称
            author: 作者用户名
            days: 采集最近多少天的数据
            output_file: 输出文件路径

        Returns:
            是否成功采集数据
        """
        # 计算时间范围
        until = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        since = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

        print(f"开始采集数据: {since} 至 {until}")
        print(f"目标仓库: {owner}/{repo}")
        print(f"目标作者: {author}")

        # 获取提交记录
        commits = self.api_client.get_commits(
            owner=owner,
            repo=repo,
            author=author,
            since=since,
            until=until
        )

        if not commits:
            print("未找到提交记录")
            return False

        print(f"找到 {len(commits)} 条提交记录")

        # 提取和转换数据
        commit_data = []
        for commit in commits:
            commit_info = {
                "sha": commit["sha"],
                "author": commit["commit"]["author"]["name"],
                "author_email": commit["commit"]["author"]["email"],
                "committer": commit["commit"]["committer"]["name"],
                "committer_email": commit["commit"]["committer"]["email"],
                "message": commit["commit"]["message"].strip(),
                "date": commit["commit"]["author"]["date"],
                "url": commit["html_url"],
                "stats": commit.get("stats", {}),
                "files": len(commit.get("files", []))
            }
            commit_data.append(commit_info)

        # 确保输出目录存在
        output_dir = "/".join(output_file.split("/")[:-1])
        import os
        os.makedirs(output_dir, exist_ok=True)

        # 保存数据到 JSON 文件
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(commit_data, f, indent=2, ensure_ascii=False)
            print(f"数据已保存到 {output_file}")
            return True
        except IOError as e:
            print(f"保存数据失败: {e}")
            return False

    def collect_multiple_repos(
        self,
        author: str,
        repos: List[Dict[str, str]],
        days: int = 365,
        output_file: str = "data/commits.json"
    ) -> bool:
        """
        采集开发者在多个仓库中的提交数据

        Args:
            author: 作者用户名
            repos: 仓库列表，格式 [{"owner": "owner1", "repo": "repo1"}, ...]
            days: 采集最近多少天的数据
            output_file: 输出文件路径

        Returns:
            是否成功采集数据
        """
        all_commits = []

        for repo_info in repos:
            owner = repo_info["owner"]
            repo = repo_info["repo"]

            print(f"\n正在采集 {owner}/{repo} ...")

            success = self.collect_commit_data(
                owner=owner,
                repo=repo,
                author=author,
                days=days,
                output_file=output_file
            )

            if success:
                # 读取已保存的数据
                try:
                    with open(output_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    all_commits.extend(data)
                    print(f"累计: {len(all_commits)} 条提交记录")
                except IOError:
                    pass

        if not all_commits:
            print("未采集到任何数据")
            return False

        # 保存合并后的数据
        output_dir = "/".join(output_file.split("/")[:-1])
        import os
        os.makedirs(output_dir, exist_ok=True)

        try:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(all_commits, f, indent=2, ensure_ascii=False)
            print(f"\n所有数据已保存到 {output_file}")
            return True
        except IOError as e:
            print(f"保存数据失败: {e}")
            return False