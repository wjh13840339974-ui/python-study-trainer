# AI科研Python训练器

这是一个本地运行的 Streamlit 学习软件，面向完全零基础、以后想用 Python 和 AI 做海洋/台风研究的学生。

当前版本：**v5.1 验收与新手引导优化版**。

本版不继续堆复杂功能，重点优化第一次使用体验、系统自检、真实 `.py` 文件练习入口，以及项目稳定性验收。

## 公开分享安全模式

项目现在提供一个安全开关：

```python
PUBLIC_SAFE_MODE = True
```

当 `PUBLIC_SAFE_MODE = True` 时，适合公开部署到网上：

- 保留代码输入框
- 保留逐行解释
- 保留预测输出
- 保留代码填空题
- 保留小测验和学习内容
- 禁用真正执行用户代码的 `exec` 功能

公开分享模式下，页面会提示：

```text
公开分享模式下，为了安全，网站不会真正执行用户输入的代码。
你可以在本地版本中运行代码，或在 Cursor 中创建 .py 文件运行。
```

如果你是在自己的电脑上本地学习，可以把它改成：

```python
PUBLIC_SAFE_MODE = False
```

这样代码练习区会恢复运行用户代码的能力。

重要提醒：不要在公开服务器上随便执行用户输入的 Python 代码。用户输入可能包含读取文件、删除文件、调用系统命令、访问服务器环境等危险操作。公开部署时建议保持 `PUBLIC_SAFE_MODE = True`。

## v5.1 新增内容

- **第一次使用指南**：告诉零基础用户这个网站是干什么的、每天怎么用、应该按什么顺序学。
- **系统自检页面**：检查学习数据文件、章节数量、保存能力、代码运行能力和报错解释能力。
- **真实 `.py` 文件练习**：帮助用户从网页练习过渡到 Cursor / VS Code 里写真正的 Python 文件。
- **版本号和更新日志**：首页和侧边栏显示当前版本。
- **首页更清晰**：首页只保留版本、今日学习建议、学习进度、推荐下一步和入口提示。

## 推荐学习路线

1. 程序是什么
2. print 输出
3. 变量
4. 数字和字符串
5. if 判断
6. for 循环
7. 列表
8. 字典
9. 函数
10. 小项目闯关
11. 从网页练习过渡到 Cursor / VS Code 写 `.py` 文件
12. 再进入 NumPy、Pandas、科研应用和 AI

不要一开始就学 NumPy、Pandas、PyTorch。它们很有用，但对零基础用户来说，最好先理解变量、判断、循环、列表、字典和函数。

## 系统自检能检查什么

左侧菜单进入“系统自检”，可以检查：

- `progress.json` 是否存在
- `mistakes.json` 是否存在
- `progress.json` 是否能正常读取
- `mistakes.json` 是否能正常读取
- 当前章节数量是否正常
- 学习进度是否能保存
- 错题记录是否能保存
- 代码练习区是否能运行 `print("hello")`
- 常见报错解释函数是否能返回中文解释

如果异常，可以点击“尝试自动修复”。

## 真实 .py 文件练习

左侧菜单进入“真实 Python 文件练习”，按任务从网页过渡到真实 Python 文件：

- `hello.py`
- `calculator.py`
- `score_check.py`
- `shopping_list.py`

每个任务都有目标、操作步骤、代码示例、终端运行命令、常见错误和完成检查。

## 保留功能

- 零基础新手模式
- 通用生活例子
- 学习地图
- 先预测再运行
- 代码练习区
- 运行用户输入的代码
- 中文报错解释
- 学习进度记录
- 错题 / 报错记录
- CSV 数据上传练习
- 小项目闯关
- Python 术语小词典
- 学习数据管理
- 科研应用扩展：海洋与 AI 示例

## 项目结构

```text
ai-research-python-trainer/
├── app.py          # 主入口，页面布局和菜单
├── storage.py      # JSON 安全读写和修复
├── utils.py        # 通用工具，例如 safe_render
├── requirements.txt
├── README.md
├── progress.json   # 运行后自动生成
└── mistakes.json   # 发生报错后自动生成
```

## Windows 运行方法

### 1. 进入项目目录

```powershell
cd D:\codex新建文件夹\ai-research-python-trainer
```

### 2. 创建并激活虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

### 3. 安装依赖

```powershell
pip install -r requirements.txt
```

如果你只是想先打开学习软件，不运行 PyTorch 示例，也可以先安装轻量依赖：

```powershell
pip install streamlit numpy pandas matplotlib scikit-learn
```

### 4. 启动软件

```powershell
python -m streamlit run app.py
```

通常访问：

```text
http://localhost:8501
```

## 零基础用户第一天怎么用

1. 打开左侧“第一次使用指南”。
2. 看首页“今日学习建议”。
3. 学“Python 底层思维入门”。
4. 学“Python 基础”。
5. 在代码练习区先预测输出，再运行代码。
6. 如果报错，先读报错最后一行。
7. 第二天再做“小项目闯关”。

## 如果页面异常

优先进入：

```text
系统自检
```

或：

```text
学习数据管理
```

优先检查这些文件：

1. `progress.json`
2. `mistakes.json`
3. `storage.py`
4. `utils.py`
5. `app.py`
