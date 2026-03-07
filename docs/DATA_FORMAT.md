# Developer Behavior Time Analyzer - 数据格式说明

## 目录

1. [提交数据格式](#提交数据格式)
2. [分析结果格式](#分析结果格式)
3. [图表文件格式](#图表文件格式)
4. [数据验证](#数据验证)

---

## 提交数据格式

### 数据结构

提交数据以 JSON 格式存储在 `data/commits.json` 文件中。

### 示例数据

```json
[
  {
    "sha": "abc123def4567890",
    "author": "John Doe",
    "author_email": "john@example.com",
    "committer": "John Doe",
    "committer_email": "john@example.com",
    "message": "Fix bug in module X\n\nThis fixes issue #123",
    "date": "2024-01-01T12:00:00Z",
    "url": "https://github.com/user/repo/commit/abc123def4567890",
    "stats": {
      "additions": 10,
      "deletions": 5,
      "total": 15
    },
    "files": 1
  }
]
```

### 字段说明

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| sha | string | 是 | 提交的唯一标识符 |
| author | string | 是 | 提交者姓名 |
| author_email | string | 是 | 提交者邮箱 |
| committer | string | 是 | 被提交者姓名 |
| committer_email | string | 是 | 被提交者邮箱 |
| message | string | 是 | 提交信息 |
| date | string | 是 | 提交时间（ISO 8601 格式） |
| url | string | 是 | 提交 URL |
| stats | object | 否 | 统计信息 |
| files | integer | 否 | 修改的文件数 |

### stats 对象结构

| 字段 | 类型 | 说明 |
|------|------|------|
| additions | integer | 新增代码行数 |
| deletions | integer | 删除代码行数 |
| total | integer | 总修改行数 |

---

## 分析结果格式

### 数据结构

分析结果以 JSON 格式存储在 `results/analysis.json` 文件中。

### 完整示例

```json
{
  "commit_frequency": {
    "hourly": {
      "9": 15,
      "10": 20,
      "11": 18,
      "12": 12,
      "13": 8,
      "14": 6,
      "15": 10,
      "16": 14,
      "17": 16,
      "18": 12,
      "19": 8,
      "20": 6,
      "21": 4,
      "22": 2,
      "23": 1,
      "0": 0,
      "1": 0,
      "2": 0,
      "3": 0,
      "4": 0,
      "5": 0,
      "6": 1,
      "7": 2,
      "8": 8
    },
    "daily": {
      "2024-01-01": 45,
      "2024-01-02": 52,
      "2024-01-03": 38,
      "2024-01-04": 55,
      "2024-01-05": 48
    },
    "weekly": {
      "1": 320,
      "2": 350,
      "3": 312,
      "4": 378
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
    "weekday_rate": 0.85,
    "weekend_by_day": {
      "2024-01-06": 15,
      "2024-01-07": 12,
      "2024-01-13": 18
    },
    "weekday_by_day": {
      "2024-01-01": 45,
      "2024-01-02": 52,
      "2024-01-03": 38
    }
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

### commit_frequency 对象

#### hourly

按小时统计的提交频率。

```json
{
  "hourly": {
    "9": 15,
    "10": 20,
    "11": 18,
    ...
  }
}
```

- **键**: 小时（0-23）
- **值**: 该小时的提交数

#### daily

按日期统计的提交频率。

```json
{
  "daily": {
    "2024-01-01": 45,
    "2024-01-02": 52,
    ...
  }
}
```

- **键**: 日期（YYYY-MM-DD）
- **值**: 该日期的提交数

#### weekly

按周统计的提交频率。

```json
{
  "weekly": {
    "1": 320,
    "2": 350,
    ...
  }
}
```

- **键**: 周数（ISO 周数）
- **值**: 该周的提交数

---

### daily_rhythm 对象

#### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| peak_hour | integer | 高峰时段（小时） |
| peak_count | integer | 高峰时段提交数 |
| trough_hour | integer | 低谷时段（小时） |
| trough_count | integer | 低谷时段提交数 |
| avg_active_hours | float | 平均工作时长（小时/天） |
| weekend_rate | float | 周末工作率（0-1） |
| weekday_rate | float | 工作日工作率（0-1） |
| hourly_distribution | object | 每小时提交分布（同 commit_frequency.hourly） |

---

### weekend_work_rate 对象

#### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| total_commits | integer | 总提交数 |
| weekend_commits | integer | 周末提交数 |
| weekday_commits | integer | 工作日提交数 |
| weekend_rate | float | 周末工作率（0-1） |
| weekday_rate | float | 工作日工作率（0-1） |
| weekend_by_day | object | 每天周末提交数 |
| weekday_by_day | object | 每天工作日提交数 |

---

### commit_intervals 对象

#### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| mean | float | 平均提交间隔（小时） |
| median | float | 中位数提交间隔（小时） |
| min | float | 最小提交间隔（小时） |
| max | float | 最大提交间隔（小时） |
| std | float | 标准差（小时） |
| percentiles | object | 百分位数统计 |

#### percentiles 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| 25 | float | 25% 分位数 |
| 50 | float | 50% 分位数（中位数） |
| 75 | float | 75% 分位数 |
| 90 | float | 90% 分位数 |
| 95 | float | 95% 分位数 |
| 99 | float | 99% 分位数 |

---

## 图表文件格式

### 文件格式

所有图表以 PNG 格式存储。

### 文件命名

```
{chart_type}_{timestamp}.png
```

示例：
- `heatmap_20240101_120000.png`
- `frequency_curve_20240101_120000.png`
- `weekend_weekday_20240101_120000.png`
- `intervals_20240101_120000.png`

### 图表尺寸

- **热力图**: 12 x 6 英寸
- **曲线图**: 14 x 6 英寸
- **对比图**: 14 x 6 英寸
- **间隔图**: 14 x 5 英寸

### 分辨率

- **DPI**: 300
- **总像素**: 高分辨率

---

## 数据验证

### 提交数据验证

#### 必需字段

- `sha`: 必须唯一
- `author`: 非空字符串
- `message`: 非空字符串
- `date`: ISO 8601 格式

#### 日期格式验证

```python
from datetime import datetime

def validate_date(date_str):
    try:
        datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return True
    except ValueError:
        return False
```

#### 数据完整性检查

```python
def validate_commits(commits):
    sha_set = set()
    for commit in commits:
        # 检查必需字段
        if not all(key in commit for key in ['sha', 'author', 'message', 'date']):
            return False

        # 检查 SHA 唯一性
        if commit['sha'] in sha_set:
            return False
        sha_set.add(commit['sha'])

        # 检查日期格式
        if not validate_date(commit['date']):
            return False

    return True
```

---

## 数据使用示例

### Python 读取数据

```python
import json

# 读取提交数据
with open('data/commits.json', 'r', encoding='utf-8') as f:
    commits = json.load(f)

# 读取分析结果
with open('results/analysis.json', 'r', encoding='utf-8') as f:
    analysis = json.load(f)

# 提取高峰时段
peak_hour = analysis['daily_rhythm']['peak_hour']
print(f"高峰时段: {peak_hour}:00")

# 提取周末工作率
weekend_rate = analysis['daily_rhythm']['weekend_rate']
print(f"周末工作率: {weekend_rate:.2%}")
```

### JavaScript 读取数据

```javascript
// 读取提交数据
fetch('data/commits.json')
  .then(response => response.json())
  .then(commits => {
    console.log(`总提交数: ${commits.length}`);
  });

// 读取分析结果
fetch('results/analysis.json')
  .then(response => response.json())
  .then(analysis => {
    const peakHour = analysis.daily_rhythm.peak_hour;
    console.log(`高峰时段: ${peakHour}:00`);

    const weekendRate = analysis.daily_rhythm.weekend_rate;
    console.log(`周末工作率: ${(weekendRate * 100).toFixed(2)}%`);
  });
```

---

## 数据迁移

### 从旧版本迁移

如果从旧版本迁移数据，注意以下字段变化：

1. **API 服务**: 端点路径从 `/api/v1/` 变为 `/api/v1/`
2. **数据格式**: 所有日期使用 ISO 8601 格式
3. **分析结果**: 新增 `weekend_by_day` 和 `weekday_by_day` 字段

### 数据备份

建议定期备份以下文件：

```
data/commits.json
results/analysis.json
results/*.png
```

---

## 性能优化建议

1. **数据压缩**: 对于大量数据，考虑使用 gzip 压缩
2. **分片存储**: 大型项目使用分片存储（如按月）
3. **缓存策略**: 使用 Redis 或内存缓存分析结果
4. **索引优化**: 对常用查询字段建立索引

---

## 数据安全

1. **文件权限**: 设置合适的文件权限（如 600）
2. **敏感信息**: 避免在数据中存储敏感信息
3. **加密存储**: 对敏感数据使用加密存储
4. **访问控制**: 限制数据文件访问权限