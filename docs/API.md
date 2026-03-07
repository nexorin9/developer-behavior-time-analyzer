# Developer Behavior Time Analyzer - API 文档

## API 版本

当前版本：v1

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API 版本**: `/api/v1`
- **Content-Type**: `application/json`

---

## 数据模型

### CommitData

提交数据模型

```json
{
  "sha": "abc123def456",
  "author": "John Doe",
  "author_email": "john@example.com",
  "committer": "John Doe",
  "committer_email": "john@example.com",
  "message": "Fix bug in module X",
  "date": "2024-01-01T12:00:00Z",
  "url": "https://github.com/user/repo/commit/abc123",
  "stats": {
    "additions": 10,
    "deletions": 5,
    "total": 15
  },
  "files": 1
}
```

### DeveloperBehavior

开发者行为摘要模型

```json
{
  "username": "johndoe",
  "peak_hour": 14,
  "avg_active_hours": 6.5,
  "weekend_rate": 0.15,
  "total_commits": 1523
}
```

### AnalysisResults

分析结果模型

```json
{
  "commit_frequency": {
    "hourly": {
      "9": 15,
      "10": 20,
      "11": 18
    },
    "daily": {
      "2024-01-01": 45,
      "2024-01-02": 52
    },
    "weekly": {
      "1": 320,
      "2": 350
    }
  },
  "daily_rhythm": {
    "peak_hour": 14,
    "peak_count": 25,
    "trough_hour": 3,
    "trough_count": 5,
    "avg_active_hours": 6.5,
    "weekend_rate": 0.15,
    "weekday_rate": 0.85
  },
  "weekend_work_rate": {
    "total_commits": 1523,
    "weekend_commits": 228,
    "weekday_commits": 1295,
    "weekend_rate": 0.15,
    "weekday_rate": 0.85
  },
  "commit_intervals": {
    "mean": 4.2,
    "median": 3.5,
    "min": 0.1,
    "max": 72.0,
    "std": 3.8,
    "percentiles": {
      "25": 1.5,
      "50": 3.5,
      "75": 6.5,
      "90": 12.0,
      "95": 18.0,
      "99": 36.0
    }
  }
}
```

### StatsSummary

统计数据摘要模型

```json
{
  "total_commits": 1523,
  "date_range": {
    "start": "2024-01-01T00:00:00Z",
    "end": "2024-12-31T23:59:59Z"
  },
  "hourly_stats": {
    "peak_hour": 14,
    "average_per_hour": 8.5,
    "total_hours_with_commits": 16
  },
  "file_stats": {
    "total_files": 1250,
    "average_files_per_commit": 0.82
  }
}
```

---

## 端点列表

### 1. 健康检查

检查 API 服务状态

**端点**: `GET /health`

**响应示例**:

```json
{
  "status": "healthy"
}
```

**状态码**:
- `200 OK`: 服务正常

---

### 2. 采集提交数据

采集开发者的提交历史数据

**端点**: `POST /api/v1/commits/collect`

**请求体**:

```json
{
  "owner": "torvalds",
  "repo": "linux",
  "author": "torvalds",
  "days": 365,
  "api_token": "ghp_xxxxxxxxxxxx"
}
```

**参数说明**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| owner | string | 是 | 仓库所有者用户名 |
| repo | string | 是 | 仓库名称 |
| author | string | 是 | 作者用户名 |
| days | integer | 否 | 采集最近多少天的数据 | 默认: 365 |
| api_token | string | 否 | GitHub API Token |

**响应示例**:

```json
{
  "success": true,
  "message": "数据采集成功",
  "data_file": "data/commits_torvalds_linux_20240101_120000.json",
  "commits_count": 1523
}
```

**状态码**:
- `200 OK`: 采集成功
- `400 Bad Request`: 请求参数错误
- `500 Internal Server Error`: 采集失败

---

### 3. 获取提交列表

获取指定仓库中指定作者的提交记录

**端点**: `GET /api/v1/commits/list`

**查询参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| owner | string | 是 | 仓库所有者用户名 |
| repo | string | 是 | 仓库名称 |
| author | string | 是 | 作者用户名 |
| since | string | 否 | 开始时间（ISO 8601 格式） |
| until | string | 否 | 结束时间（ISO 8601 格式） |

**响应示例**:

```json
[
  {
    "sha": "abc123",
    "author": "John Doe",
    "message": "Fix bug",
    "date": "2024-01-01T12:00:00Z",
    "url": "https://github.com/user/repo/commit/abc123"
  }
]
```

**状态码**:
- `200 OK`: 获取成功
- `404 Not Found`: 仓库或数据不存在
- `500 Internal Server Error`: 服务器错误

---

### 4. 分析提交数据

分析已采集的提交数据

**端点**: `POST /api/v1/analysis`

**请求体**:

```json
{
  "data_file": "data/commits.json"
}
```

**参数说明**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| data_file | string | 是 | 数据文件路径 |

**响应示例**:

```json
{
  "success": true,
  "message": "分析完成",
  "analysis_file": "results/analysis.json",
  "results": {
    "commit_frequency": {...},
    "daily_rhythm": {...},
    "weekend_work_rate": {...},
    "commit_intervals": {...}
  }
}
```

**状态码**:
- `200 OK`: 分析成功
- `404 Not Found`: 数据文件不存在
- `500 Internal Server Error`: 分析失败

**缓存机制**:
- 分析结果会缓存 5 分钟
- 相同请求会返回缓存结果

---

### 5. 获取开发者行为摘要

获取指定开发者的行为摘要

**端点**: `GET /api/v1/analysis/{username}`

**路径参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| username | string | 是 | GitHub 用户名 |

**响应示例**:

```json
{
  "username": "torvalds",
  "peak_hour": 14,
  "avg_active_hours": 6.8,
  "weekend_rate": 0.12,
  "total_commits": 1523
}
```

**状态码**:
- `200 OK`: 获取成功
- `404 Not Found`: 用户或数据不存在
- `500 Internal Server Error`: 服务器错误

---

### 6. 获取统计数据摘要

获取统计数据的摘要信息

**端点**: `GET /api/v1/stats/summary`

**查询参数**: 无

**响应示例**:

```json
{
  "total_commits": 1523,
  "date_range": {
    "start": "2024-01-01T00:00:00Z",
    "end": "2024-12-31T23:59:59Z"
  },
  "hourly_stats": {
    "peak_hour": 14,
    "average_per_hour": 8.5,
    "total_hours_with_commits": 16
  },
  "file_stats": {
    "total_files": 1250,
    "average_files_per_commit": 0.82
  }
}
```

**状态码**:
- `200 OK`: 获取成功
- `404 Not Found`: 数据不存在
- `500 Internal Server Error`: 服务器错误

---

## 错误响应

### 通用错误响应

```json
{
  "detail": "错误描述信息"
}
```

### 常见错误码

| 状态码 | 说明 |
|--------|------|
| 400 Bad Request | 请求参数错误 |
| 401 Unauthorized | 未授权（Token 无效） |
| 403 Forbidden | 无权限访问 |
| 404 Not Found | 资源不存在 |
| 429 Too Many Requests | 请求过于频繁 |
| 500 Internal Server Error | 服务器内部错误 |

---

## 使用示例

### Python 示例

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. 采集数据
response = requests.post(
    f"{BASE_URL}/api/v1/commits/collect",
    json={
        "owner": "torvalds",
        "repo": "linux",
        "author": "torvalds",
        "days": 365
    }
)
print(response.json())

# 2. 分析数据
response = requests.post(
    f"{BASE_URL}/api/v1/analysis",
    json={"data_file": "data/commits.json"}
)
print(response.json())

# 3. 获取开发者行为
response = requests.get(f"{BASE_URL}/api/v1/analysis/torvalds")
print(response.json())

# 4. 获取统计数据
response = requests.get(f"{BASE_URL}/api/v1/stats/summary")
print(response.json())
```

### cURL 示例

```bash
# 采集数据
curl -X POST "http://localhost:8000/api/v1/commits/collect" \
  -H "Content-Type: application/json" \
  -d '{"owner": "torvalds", "repo": "linux", "author": "torvalds", "days": 365}'

# 分析数据
curl -X POST "http://localhost:8000/api/v1/analysis" \
  -H "Content-Type: application/json" \
  -d '{"data_file": "data/commits.json"}'

# 获取开发者行为
curl "http://localhost:8000/api/v1/analysis/torvalds"

# 获取统计数据
curl "http://localhost:8000/api/v1/stats/summary"
```

---

## API 限制

### GitHub API 限制

- **未认证请求**: 60 次/小时
- **认证请求**: 5000 次/小时

### 速率限制处理

API 会自动处理 GitHub API 限制，遇到限制时会等待并重试。

---

## 安全建议

1. **使用 HTTPS**: 生产环境使用 HTTPS
2. **Token 管理**: 不要在客户端代码中硬编码 Token
3. **权限控制**: Token 只授予必要的权限
4. **日志审计**: 记录 API 使用日志
5. **速率限制**: 实现客户端速率限制

---

## 更新日志

### v1.0.0 (2026-03-07)

- 初始版本
- 支持数据采集、分析、可视化
- 提供 REST API 接口