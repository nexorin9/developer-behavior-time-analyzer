"""
API 服务模块
使用 FastAPI 提供 REST API，允许通过 HTTP 请求查询开发者行为数据
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import json
import os
from datetime import datetime, timedelta
import threading
import time

# 添加 src 目录到路径
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from data_collector import CommitDataCollector
from analyzer import CommitAnalyzer


# 创建 FastAPI 应用
app = FastAPI(
    title="Developer Behavior Time Analyzer API",
    description="分析开发者提交习惯的 REST API",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 数据模型
class CommitData(BaseModel):
    """提交数据模型"""
    sha: str
    author: str
    message: str
    date: str
    url: str
    stats: Dict
    files: int


class CommitRequest(BaseModel):
    """提交请求模型"""
    owner: str = Field(..., description="仓库所有者用户名")
    repo: str = Field(..., description="仓库名称")
    author: str = Field(..., description="作者用户名")
    days: int = Field(default=365, description="采集最近多少天的数据")
    api_token: Optional[str] = Field(None, description="GitHub API Token")


class AnalysisRequest(BaseModel):
    """分析请求模型"""
    data_file: str = Field(..., description="数据文件路径")


class DeveloperBehavior(BaseModel):
    """开发者行为模型"""
    username: str
    peak_hour: Optional[int] = None
    avg_active_hours: Optional[float] = None
    weekend_rate: Optional[float] = None
    total_commits: Optional[int] = None


# 全局缓存
cache = {}
cache_lock = threading.Lock()


def load_analysis_results(data_file: str) -> Dict:
    """从文件加载分析结果"""
    if not os.path.exists(data_file):
        raise HTTPException(status_code=404, detail="数据文件不存在")

    with open(data_file, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "Developer Behavior Time Analyzer API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/api/v1/commits/collect", response_model=Dict)
async def collect_commits(
    request: CommitRequest,
    background_tasks: BackgroundTasks
):
    """
    采集开发者提交数据

    - **owner**: 仓库所有者用户名
    - **repo**: 仓库名称
    - **author**: 作者用户名
    - **days**: 采集最近多少天的数据（默认 365）
    - **api_token**: GitHub API Token（可选）
    """
    try:
        # 创建采集器
        collector = CommitDataCollector(token=request.api_token)

        # 生成输出文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"data/commits_{request.owner}_{request.repo}_{timestamp}.json"

        # 采集数据
        success = collector.collect_commit_data(
            owner=request.owner,
            repo=request.repo,
            author=request.author,
            days=request.days,
            output_file=output_file
        )

        if not success:
            raise HTTPException(status_code=500, detail="数据采集失败")

        return {
            "success": True,
            "message": "数据采集成功",
            "data_file": output_file,
            "commits_count": len(collector.commits) if hasattr(collector, 'commits') else 0
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"采集失败: {str(e)}")


@app.get("/api/v1/commits/list", response_model=List[CommitData])
async def list_commits(
    owner: str,
    repo: str,
    author: str,
    since: Optional[str] = None,
    until: Optional[str] = None
):
    """
    获取提交记录列表

    - **owner**: 仓库所有者用户名
    - **repo**: 仓库名称
    - **author**: 作者用户名
    - **since**: 开始时间（ISO 8601 格式，如 "2024-01-01T00:00:00Z"）
    - **until**: 结束时间（ISO 8601 格式）
    """
    try:
        # 这里需要实现实际的 API 调用
        # 暂时返回示例数据
        return []

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取提交列表失败: {str(e)}")


@app.post("/api/v1/analysis")
async def analyze_commits(request: AnalysisRequest):
    """
    分析提交数据

    - **data_file**: 数据文件路径
    """
    try:
        # 检查缓存
        cache_key = f"analysis_{request.data_file}"

        with cache_lock:
            if cache_key in cache and (datetime.now() - cache[cache_key]['timestamp']).total_seconds() < 300:
                return cache[cache_key]['data']

        # 加载数据并分析
        analyzer = CommitAnalyzer(data_file=request.data_file)

        if not analyzer.load_data():
            raise HTTPException(status_code=404, detail="无法加载数据")

        results = analyzer.analyze_all()

        # 保存分析结果
        output_file = "results/analysis.json"
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        analyzer.save_results(results, output_file)

        # 更新缓存
        with cache_lock:
            cache[cache_key] = {
                'data': results,
                'timestamp': datetime.now()
            }

        # 清理旧缓存（保留最近 5 个）
        if len(cache) > 5:
            sorted_keys = sorted(
                cache.keys(),
                key=lambda k: cache[k]['timestamp'],
                reverse=True
            )
            for key in sorted_keys[5:]:
                del cache[key]

        return {
            "success": True,
            "message": "分析完成",
            "analysis_file": output_file,
            "results": results
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@app.get("/api/v1/analysis/{username}", response_model=DeveloperBehavior)
async def get_developer_behavior(username: str):
    """
    获取开发者行为摘要

    - **username**: GitHub 用户名
    """
    try:
        data_file = "data/commits.json"

        if not os.path.exists(data_file):
            raise HTTPException(status_code=404, detail="数据文件不存在")

        with open(data_file, "r", encoding="utf-8") as f:
            commits = json.load(f)

        if not commits:
            raise HTTPException(status_code=404, detail="没有提交数据")

        # 计算摘要
        df = pd.DataFrame(commits)
        df["date"] = pd.to_datetime(df["date"])
        df["hour"] = df["date"].dt.hour
        df["day_of_week"] = df["date"].dt.dayofweek

        total_commits = len(commits)

        # 高峰时段
        hourly_counts = df.groupby("hour").size()
        peak_hour = int(hourly_counts.idxmax()) if len(hourly_counts) > 0 else None

        # 平均工作时长
        active_hours = hourly_counts[hourly_counts > 0]
        avg_active_hours = float(active_hours.mean()) if len(active_hours) > 0 else 0

        # 周末工作率
        weekend_commits = df[df["day_of_week"] >= 5]
        weekend_rate = len(weekend_commits) / total_commits if total_commits > 0 else 0

        return DeveloperBehavior(
            username=username,
            peak_hour=peak_hour,
            avg_active_hours=avg_active_hours,
            weekend_rate=weekend_rate,
            total_commits=total_commits
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取行为数据失败: {str(e)}")


@app.get("/api/v1/stats/summary")
async def get_stats_summary():
    """
    获取统计数据摘要
    """
    try:
        data_file = "data/commits.json"

        if not os.path.exists(data_file):
            raise HTTPException(status_code=404, detail="数据文件不存在")

        with open(data_file, "r", encoding="utf-8") as f:
            commits = json.load(f)

        if not commits:
            raise HTTPException(status_code=404, detail="没有提交数据")

        df = pd.DataFrame(commits)
        df["date"] = pd.to_datetime(df["date"])
        df["hour"] = df["date"].dt.hour

        # 统计信息
        stats = {
            "total_commits": len(commits),
            "date_range": {
                "start": df["date"].min().isoformat(),
                "end": df["date"].max().isoformat()
            },
            "hourly_stats": {
                "peak_hour": int(df.groupby("hour").size().idxmax()),
                "average_per_hour": float(df.groupby("hour").size().mean()),
                "total_hours_with_commits": int((df.groupby("hour").size() > 0).sum())
            },
            "file_stats": {
                "total_files": int(df["files"].sum()),
                "average_files_per_commit": float(df["files"].mean())
            }
        }

        return stats

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计数据失败: {str(e)}")


# 启动事件
@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print("Developer Behavior Time Analyzer API 启动成功")
    print("访问 http://localhost:8000/docs 查看 API 文档")


# 关闭事件
@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    print("Developer Behavior Time Analyzer API 关闭")