# 贡献指南

感谢您对 Developer Behavior Time Analyzer 的关注！我们欢迎任何形式的贡献。

---

## 如何贡献

### 报告问题

如果您发现 Bug 或有功能建议，请：

1. 查看现有 [Issues](https://github.com/your-repo/issues) 确认问题未被报告
2. 创建新的 Issue，包含：
   - 清晰的标题
   - 详细的描述
   - 复现步骤（如适用）
   - 预期行为 vs 实际行为
   - 系统信息（Python 版本、操作系统等）

### 提交代码

#### 1. Fork 项目

点击右上角的 "Fork" 按钮。

#### 2. 克隆仓库

```bash
git clone https://github.com/your-username/developer-behavior-analyzer.git
cd developer-behavior-analyzer
```

#### 3. 创建分支

```bash
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/your-bug-fix
```

#### 4. 进行修改

按照以下规范进行代码修改：

### 代码规范

#### Python 代码规范

- 遵循 PEP 8 规范
- 添加类型注解（typing）
- 编写文档字符串（docstring）
- 使用有意义的变量和函数名

示例：

```python
def analyze_commits(commits: List[Dict]) -> Dict:
    """
    分析提交数据

    Args:
        commits: 提交数据列表

    Returns:
        分析结果字典
    """
    # 实现代码
    pass
```

#### 命名规范

- **类名**: PascalCase（如 `CommitAnalyzer`）
- **函数名**: snake_case（如 `analyze_commits`）
- **变量名**: snake_case（如 `commit_data`）
- **常量名**: UPPER_SNAKE_CASE（如 `MAX_RETRIES`）

#### 文件组织

```
src/
├── __init__.py
├── data_collector.py
├── analyzer.py
├── visualizer.py
└── api.py

tests/
├── __init__.py
├── test_data_collector.py
├── test_analyzer.py
└── test_visualizer.py
```

#### 5. 添加测试

为您的修改添加测试用例：

```bash
# 运行测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_analyzer.py -v
```

#### 6. 更新文档

如果修改影响文档，请相应更新：

- `README.md`: 项目概述和使用说明
- `docs/USAGE.md`: 使用指南
- `docs/API.md`: API 文档
- `docs/DATA_FORMAT.md`: 数据格式说明

#### 7. 提交更改

```bash
git add .
git commit -m "feat: 添加新功能描述"
# 或
git commit -m "fix: 修复问题描述"
```

#### 8. 推送并创建 Pull Request

```bash
git push origin feature/your-feature-name
```

然后访问您的 Fork，创建 Pull Request。

---

## Pull Request 流程

### PR 标题规范

使用清晰的标题格式：

```
feat: 添加新功能
fix: 修复 Bug
docs: 更新文档
test: 添加测试
refactor: 重构代码
style: 代码格式调整
chore: 杂项更新
```

### PR 描述模板

```markdown
## 变更说明
简要描述您的修改内容。

## 类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 文档更新
- [ ] 测试
- [ ] 重构

## 测试
- [ ] 添加了单元测试
- [ ] 运行了所有测试
- [ ] 手动测试通过

## 截图
（如适用）添加截图说明

## 检查清单
- [ ] 代码符合规范
- [ ] 添加了必要的文档
- [ ] 添加了测试用例
- [ ] 没有引入新的警告
```

### PR 审查

- 提交 PR 后，等待维护者审查
- 根据反馈进行修改
- 保持 PR 更新

---

## 开发环境设置

### 安装开发依赖

```bash
# 安装项目依赖
pip install -r requirements.txt

# 安装开发依赖
pip install pytest pytest-cov black flake8 mypy
```

### 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行测试并显示覆盖率
python -m pytest tests/ --cov=src --cov-report=html

# 运行测试并显示详细输出
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/test_analyzer.py::TestCommitAnalyzer::test_analyze_all -v
```

### 代码格式化

```bash
# 使用 Black 格式化代码
black src/ tests/

# 使用 Flake8 检查代码规范
flake8 src/ tests/
```

### 类型检查

```bash
# 使用 MyPy 进行类型检查
mypy src/
```

---

## 代码风格指南

### 命名约定

```python
# 类名
class CommitAnalyzer:
    pass

# 函数和变量
def analyze_commits(commits):
    commit_data = []

# 常量
MAX_RETRIES = 3
DEFAULT_DAYS = 365
```

### 注释规范

```python
def calculate_peak_hour(commits):
    """
    计算提交高峰时段

    Args:
        commits: 提交数据列表

    Returns:
        高峰时段（小时）

    Raises:
        ValueError: 当提交数据为空时抛出
    """
    if not commits:
        raise ValueError("提交数据不能为空")

    # 计算高峰时段
    peak_hour = ...

    return peak_hour
```

### 错误处理

```python
try:
    # 可能出错的代码
    result = some_function()
except SpecificError as e:
    # 处理特定错误
    logger.error(f"处理失败: {e}")
    raise
except Exception as e:
    # 处理其他错误
    logger.error(f"未知错误: {e}")
    raise
```

---

## 功能建议

如果您有功能建议，请：

1. 先搜索现有 Issues 和 Discussions
2. 如果没有找到，创建一个新 Issue
3. 描述您希望添加的功能
4. 说明使用场景和预期效果

---

## 行为准则

### 我们的承诺

为了营造开放和友好的环境，我们承诺：

- 尊重不同的观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 人身攻击或政治攻击
- 公开或私下骚扰
- 未经许可发布他人的私人信息
- 其他不道德或不专业的行为

---

## 许可证

通过贡献代码，您同意您的贡献将按照项目的 MIT 许可证进行许可。

---

## 联系我们

如有疑问，请：

- 提交 Issue
- 加入我们的 Discord 社区
- 发送邮件至：maintainer@example.com

---

感谢您的贡献！