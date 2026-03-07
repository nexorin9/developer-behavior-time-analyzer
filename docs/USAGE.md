# Developer Behavior Time Analyzer - 使用指南

## 目录

1. [快速开始](#快速开始)
2. [安装依赖](#安装依赖)
3. [数据采集](#数据采集)
4. [数据分析](#数据分析)
5. [可视化](#可视化)
6. [API 使用](#api-使用)
7. [常见问题](#常见问题)

---

## 快速开始

### 基本使用

```bash
# 克隆或下载项目
cd developer-behavior-analyzer

# 安装依赖
pip install -r requirements.txt

# 采集并分析开发者数据
python main.py --username <github_username> --repo <repository_name> --analyze
```

### 完整流程

```bash
# 采集数据
python main.py --username <username> --repo <repo> --days 365

# 分析数据
python main.py --username <username> --repo <repo> --analyze

# 生成可视化图表
python main.py --username <username> --repo <repo> --visualize

# 一次性完成所有步骤
python main.py --username <username> --repo <repo> --analyze --visualize
```

---

## 安装依赖

### 系统要求

- Python 3.8 或更高版本
- pip 包管理器

### 安装步骤

1. **克隆项目**

```bash
git clone <repository_url>
cd developer-behavior-analyzer
```

2. **安装依赖包**

```bash
pip install -r requirements.txt
```

### 依赖包说明

| 包名 | 版本 | 说明 |
|------|------|------|
| requests | >=2.31.0 | HTTP 请求库 |
| python-dateutil | >=2.8.2 | 日期处理 |
| matplotlib | >=3.7.0 | 图表生成 |
| seaborn | >=0.12.0 | 统计图表 |
| numpy | >=1.24.0 | 数值计算 |
| pandas | >=2.0.0 | 数据分析 |
| fastapi | >=0.100.0 | Web 框架 |
| uvicorn | >=0.23.0 | ASGI 服务器 |

---

## 数据采集

### GitHub API Token（可选）

为了提高 API 限制，建议使用 GitHub Personal Access Token：

1. 访问 https://github.com/settings/tokens
2. 创建新的 Personal Access Token
3. 选择 `public_repo` 或 `repo` 权限
4. 复制 Token 到命令行：

```bash
python main.py --username <username> --repo <repo> --api-token <your_token>
```

### 采集单个仓库

```bash
python main.py \
  --username <username> \
  --repo <repository_name> \
  --days 365 \
  --api-token <your_token>
```

### 采集多个仓库

```bash
python main.py \
  --username <username> \
  --repos repo1,repo2,repo3 \
  --days 365 \
  --api-token <your_token>
```

### 参数说明

| 参数 | 必需 | 说明 | 默认值 |
|------|------|------|--------|
| --username | 是 | GitHub 用户名 | - |
| --repo | 是 | 单个仓库名称 | - |
| --repos | 是 | 多个仓库名称（逗号分隔） | - |
| --days | 否 | 采集最近多少天的数据 | 365 |
| --output | 否 | 输出数据文件路径 | data/commits.json |
| --api-token | 否 | GitHub API Token | - |

---

## 数据分析

### 基本分析

```bash
# 采集并分析
python main.py --username <username> --repo <repo> --analyze

# 仅分析已有数据
python main.py --username <username> --repo <repo> --analyze
```

### 分析输出

分析完成后，会生成 `results/analysis.json` 文件，包含以下指标：

#### 1. 提交频率

- **hourly**: 每小时提交数分布
- **daily**: 每日提交数分布
- **weekly**: 每周提交数分布

#### 2. 昼夜节律

- **peak_hour**: 高峰时段（小时）
- **peak_count**: 高峰时段提交数
- **trough_hour**: 低谷时段（小时）
- **trough_count**: 低谷时段提交数
- **avg_active_hours**: 平均工作时长（小时/天）
- **weekend_rate**: 周末工作率
- **weekday_rate**: 工作日工作率

#### 3. 周末工作率

- **total_commits**: 总提交数
- **weekend_commits**: 周末提交数
- **weekday_commits**: 工作日提交数
- **weekend_rate**: 周末工作率
- **weekday_rate**: 工作日工作率

#### 4. 提交间隔

- **mean**: 平均提交间隔（小时）
- **median**: 中位数提交间隔（小时）
- **min**: 最小提交间隔（小时）
- **max**: 最大提交间隔（小时）
- **std**: 标准差
- **percentiles**: 百分位数统计（25%, 50%, 75%, 90%, 95%, 99%）

---

## 可视化

### 生成图表

```bash
# 生成所有图表
python main.py --username <username> --repo <repo> --visualize

# 或先采集再分析再可视化
python main.py --username <username> --repo <repo> --analyze --visualize
```

### 图表说明

分析完成后，会在 `results/` 目录生成以下图表：

#### 1. heatmap.png - 提交时间热力图

- 显示每天不同小时的提交分布
- X 轴：小时（0-23）
- Y 轴：星期（周一到周日）
- 颜色深浅：提交数量

#### 2. frequency_curve.png - 提交频率曲线图

- 显示每日提交数趋势
- 包含平均值线和标准差范围
- X 轴：日期
- Y 轴：每日提交数

#### 3. weekend_weekday.png - 工作日vs周末对比图

- 堆叠柱状图显示工作日和周末的提交数
- X 轴：日期
- Y 轴：提交数

#### 4. intervals.png - 提交间隔分布图

- 左图：直方图显示提交间隔分布
- 右图：箱线图显示间隔统计

---

## API 使用

### 启动 API 服务

```bash
# 安装 FastAPI 依赖
pip install fastapi uvicorn

# 启动服务
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

### API 端点

#### 1. 健康检查

```bash
curl http://localhost:8000/health
```

#### 2. 采集提交数据

```bash
curl -X POST "http://localhost:8000/api/v1/commits/collect" \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "torvalds",
    "repo": "linux",
    "author": "torvalds",
    "days": 365
  }'
```

#### 3. 分析数据

```bash
curl -X POST "http://localhost:8000/api/v1/analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "data_file": "data/commits.json"
  }'
```

#### 4. 获取开发者行为摘要

```bash
curl "http://localhost:8000/api/v1/analysis/torvalds"
```

#### 5. 获取统计数据摘要

```bash
curl "http://localhost:8000/api/v1/stats/summary"
```

### API 文档

启动服务后，访问 http://localhost:8000/docs 查看完整的交互式 API 文档。

---

## 常见问题

### Q1: API 限制问题

**问题**: 采集大量数据时遇到 API 限制

**解决方案**:
- 使用 GitHub Personal Access Token
- 降低 `--days` 参数值
- 使用 `--repos` 参数分批采集

### Q2: 数据文件不存在

**问题**: 分析或可视化时提示数据文件不存在

**解决方案**:
- 先运行数据采集
- 检查 `data/commits.json` 文件是否存在
- 使用正确的数据文件路径

### Q3: 图表无法生成

**问题**: 运行 `--visualize` 时没有生成图表

**解决方案**:
- 确保已运行 `--analyze` 或数据已采集
- 检查 `results/` 目录是否存在
- 检查 matplotlib 和 seaborn 是否正确安装

### Q4: 权限错误

**问题**: 无法访问私有仓库

**解决方案**:
- 使用 GitHub Personal Access Token
- Token 需要 `repo` 权限
- 确保仓库是公开的或你有访问权限

### Q5: 内存不足

**问题**: 处理大量提交数据时内存不足

**解决方案**:
- 减少 `--days` 参数值
- 分批采集数据
- 使用更强大的服务器或增加内存

---

## 最佳实践

1. **定期采集数据**
   - 建议每周或每月采集一次数据
   - 保持数据的时间跨度一致

2. **使用 API Token**
   - 使用 Personal Access Token 提高限制
   - 不要在代码中硬编码 Token

3. **分批处理**
   - 大规模项目分批采集
   - 避免一次性采集过多数据

4. **数据备份**
   - 定期备份 `data/` 和 `results/` 目录
   - 保留历史分析结果

5. **结果解读**
   - 结合实际工作情况分析结果
   - 关注趋势变化而非单点数据

---

## 下一步

- 阅读 [API 文档](./API.md) 了解更多 API 细节
- 查看 [数据格式说明](./DATA_FORMAT.md) 了解数据结构
- 运行测试脚本验证功能：`python -m pytest tests/`