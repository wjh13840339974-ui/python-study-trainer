import contextlib
import ast
import io
import json
import traceback
from collections import Counter
from datetime import datetime
from datetime import timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from storage import read_json_safely, repair_json_file, write_json_safely
from utils import safe_render


# 页面基础配置：标题、图标和宽屏布局
st.set_page_config(
    page_title="AI科研Python训练器",
    page_icon="🌊",
    layout="wide",
)


BASE_DIR = Path(__file__).parent
PROGRESS_FILE = BASE_DIR / "progress.json"
MISTAKES_FILE = BASE_DIR / "mistakes.json"
CSV_CHAPTER_NAME = "CSV 数据上传练习"
PYTHON_THINKING_CHAPTER_NAME = "Python 底层思维入门"
COMMON_MISTAKES_CHAPTER_NAME = "初学者常见误区"
HUMAN_LANGUAGE_CHAPTER_NAME = "把想法翻译成代码"
RESEARCH_EXTENSION_CHAPTER_NAME = "科研应用扩展：海洋与 AI 示例"
PROJECT_CHALLENGES_CHAPTER_NAME = "小项目闯关"
PYTHON_GLOSSARY_CHAPTER_NAME = "Python 术语小词典"
DATA_MANAGEMENT_CHAPTER_NAME = "学习数据管理"
FIRST_TIME_GUIDE_CHAPTER_NAME = "第一次使用指南"
SYSTEM_CHECK_CHAPTER_NAME = "系统自检"
REAL_PY_FILE_PRACTICE_CHAPTER_NAME = "真实 Python 文件练习"
APP_VERSION = "v5.1 验收与新手引导优化版"
PUBLIC_SAFE_MODE = True
DATA_FILE_WARNINGS = []


# 每个章节的数据都放在这里，方便初学者以后继续增加新章节
CHAPTERS = {
    "Python 基础": {
        "goal": "先用名字、年龄、成绩、购物清单等生活例子，理解变量、等号、判断、循环、列表、字典和函数。",
        "knowledge": """
### 1. 这个概念解决什么问题？

Python 基础帮助你把“人的想法”拆成电脑能一步一步执行的指令。比如：记住一个人的名字、判断考试是否及格、计算买东西一共多少钱、把购物清单逐个打印出来。

### 2. 不学它会遇到什么麻烦？

你可能会背下一段代码，但不知道为什么要这样写，也不知道变量为什么能被后面的代码继续使用。

### 3. 用生活例子理解

变量像一个贴了标签的盒子。

```text
name   ───>  "小明"
age    ───>  18
score  ───>  85
```

`name` 这个盒子里放的是“小明”，`age` 这个盒子里放的是 18。后面程序看到 `name`，就会去 `name` 这个盒子里取出“小明”。

### 4. Python 代码怎么写

```python
name = "小明"
age = 18
score = 85

print(name)
print(age)
print(score)
```

### 5. Python 执行时发生了什么？

Python 通常从上到下一行一行执行。遇到 `age = 18` 时，它不是在判断 age 和 18 是否相等，而是把右边的 18 放进左边叫 `age` 的变量里。

```text
age = 18

右边的值：18
交给左边的变量名：age

age  ───>  18
```

再看一个计算总价的例子：

```python
price = 10
number = 3
total = price * number
```

Python 会先计算右边的 `price * number`。`price` 是 10，`number` 是 3，所以 `10 * 3 = 30`，然后把 30 存进 `total` 里面。

### 6. 常见错误

- 变量名拼写前后不一致，比如定义了 `name`，却写成 `nam`。
- 忘记给字符串加引号，比如 `name = 小明`。
- 忘记 `print`，导致程序算完了但你看不到结果。
- `if`、`for`、`def` 后面的代码忘记缩进。

### 7. 一个普通生活例子

判断考试是否及格：

```python
score = 85

if score >= 60:
    print("及格")
else:
    print("不及格")
```

执行路线：

```text
如果 score >= 60 成立
走路线 A：输出“及格”
否则
走路线 B：输出“不及格”
```

### 8. 一个故意写错的例子

```python
name = "小明"
print(nam)
```

前面定义的是 `name`，后面写成了 `nam`，Python 找不到 `nam`，所以会报 `NameError`。

### 9. 让用户自己修改

先运行错误代码，读报错最后一行，再把 `nam` 改成 `name`。
""",
        "code": '''# Python 基础例子：变量、打印、判断、循环和函数

name = "小明"
age = 18
score = 85

print("姓名：", name)
print("年龄：", age)
print("成绩：", score)

if score >= 60:
    print("及格")
else:
    print("不及格")

shopping_list = ["苹果", "牛奶", "面包"]

for item in shopping_list:
    print("购物清单：", item)


def calculate_total(price, number):
    total = price * number
    return total


result = calculate_total(10, 3)
print("总价：", result)
''',
        "exercise": """
请写一段代码：

- 创建变量 `name`，值是你的名字。
- 创建变量 `age`，值是你的年龄。
- 创建变量 `score`，值是一个考试成绩。
- 打印这三个变量。
- 判断 `score` 是否大于等于 60，如果是，输出“及格”，否则输出“不及格”。
""",
        "answer": '''name = "小明"
age = 18
score = 85

print("姓名：", name)
print("年龄：", age)
print("成绩：", score)

if score >= 60:
    print("及格")
else:
    print("不及格")
''',
        "practice_code": '''name = "小明"
age = 18
score = 85

print("姓名：", name)
print("年龄：", age)
print("成绩：", score)
''',
        "buggy_code": '''name = "小明"
age = 18

print(nam)
''',
    },
    "NumPy 数组": {
        "goal": "学习用 NumPy 高效处理一组普通数字，例如成绩、价格或一周温度。",
        "knowledge": """
NumPy 是 Python 数值计算的基础工具。它最常用的数据结构是数组，也就是 `array`。

刚开始不需要使用专业数据。你可以先把 NumPy 理解成“更适合算很多数字的列表”。比如一组考试成绩、一周气温、一组商品价格，都可以放进 NumPy 数组。

### 新手理解模板

1. 这个概念解决什么问题？  
   当数字很多时，NumPy 可以帮你快速求平均值、最大值、最小值。

2. 不学它会遇到什么麻烦？  
   你可能要自己写很多循环，代码会更长。

3. 用生活例子理解  
   NumPy 数组像一排放数字的格子。

4. Python 代码怎么写  
   `scores = np.array([80, 90, 75, 88])`

5. Python 执行时发生了什么  
   Python 创建一个数组，里面按顺序保存 4 个成绩。

6. 常见错误  
   忘记 `import numpy as np`，或者变量名拼错。

7. 一个普通例子  
   计算成绩平均分。

8. 一个故意写错的例子  
   `np.mean(score)`，但前面变量叫 `scores`。

9. 让用户自己修改  
   检查变量名前后是否一致。
""",
        "code": '''# NumPy 例子：计算一组成绩的平均值和最高分

import numpy as np

scores = np.array([80, 90, 75, 88])

print("平均分:", np.mean(scores))
print("最高分:", np.max(scores))
print("最低分:", np.min(scores))
''',
        "exercise": """
有 5 个商品价格：

`prices = [10, 15, 8, 20, 12]`

请用 NumPy 计算平均价格，并找出大于 `12` 的价格。
""",
        "answer": '''import numpy as np

prices = np.array([10, 15, 8, 20, 12])

mean_price = np.mean(prices)
expensive_prices = prices[prices > 12]

print("平均价格:", mean_price)
print("大于 12 的价格:", expensive_prices)
''',
        "practice_code": '''import numpy as np

scores = np.array([80, 90, 75, 88])
print("平均分：", np.mean(scores))
''',
        "buggy_code": '''import numpy as np

scores = np.array([80, 90, 75, 88])
print("平均分：", np.mean(score))
''',
    },
    "Pandas 表格": {
        "goal": "学习用 Pandas 管理类似 Excel 的普通表格，例如学生信息表。",
        "knowledge": """
Pandas 很适合处理表格数据。它的核心结构叫 `DataFrame`，可以把它理解成 Python 里的 Excel 表。

刚开始可以先用学生信息表理解：

- `name`：学生姓名
- `age`：年龄
- `score`：成绩

Pandas 可以帮助我们筛选、排序、分组统计，也可以读取 CSV 或 Excel 文件。

### 新手理解模板

1. 这个概念解决什么问题？  
   当数据像表格一样有行和列时，Pandas 可以帮你管理它。

2. 不学它会遇到什么麻烦？  
   你可能只能处理零散列表，很难按列统计。

3. 用生活例子理解  
   `DataFrame` 像 Excel 表，一行是一名学生，一列是一类信息。

4. Python 代码怎么写  
   `df = pd.DataFrame({...})`

5. Python 执行时发生了什么  
   Python 把字典里的每一组列表整理成表格列。

6. 常见错误  
   列名拼错会出现 `KeyError`。

7. 一个普通例子  
   计算学生平均分。

8. 一个故意写错的例子  
   `df["scores"]`，但真实列名是 `score`。

9. 让用户自己修改  
   先打印 `df.columns`，确认真实列名。
""",
        "code": '''# Pandas 例子：建立一个学生信息表

import pandas as pd

data = {
    "name": ["小明", "小红", "小刚"],
    "age": [18, 17, 18],
    "score": [85, 92, 76],
}

df = pd.DataFrame(data)

# 新增一列：是否及格
df["passed"] = df["score"] >= 60

print(df)
print("平均分:", df["score"].mean())
''',
        "exercise": """
创建一个 Pandas 表格，包含三列：

- `name`
- `price`
- `number`

然后新增一列 `total`，表示商品总价。
""",
        "answer": '''import pandas as pd

data = {
    "name": ["苹果", "牛奶", "面包"],
    "price": [5, 8, 6],
    "number": [3, 2, 4],
}

df = pd.DataFrame(data)

df["total"] = df["price"] * df["number"]

print(df)
''',
        "practice_code": '''import pandas as pd

df = pd.DataFrame({
    "name": ["小明", "小红", "小刚"],
    "score": [85, 92, 76],
})

print(df)
''',
        "buggy_code": '''import pandas as pd

df = pd.DataFrame({
    "name": ["小明", "小红", "小刚"],
    "score": [85, 92, 76],
})

print(df["scores"])
''',
    },
    "Matplotlib 画图": {
        "goal": "学习把普通数字画成简单图形，例如一周温度变化或成绩变化。",
        "knowledge": """
Matplotlib 是 Python 中最常用的基础绘图库之一。

刚开始可以先画生活中的普通数据，比如：

- 一周温度变化。
- 一组成绩变化。
- 商品价格对比。

初学时先掌握折线图、散点图和柱状图就很有用。以后再把同样的方法迁移到科研数据。

### 新手理解模板

1. 这个概念解决什么问题？  
   图形能让数字变化更直观。

2. 不学它会遇到什么麻烦？  
   只能盯着一串数字，很难看出趋势。

3. 用生活例子理解  
   把一周温度画成折线，就能看到哪天更热。

4. Python 代码怎么写  
   `plt.plot(temperatures)`

5. Python 执行时发生了什么  
   Python 把列表里的数字交给画图工具，画出折线。

6. 常见错误  
   忘记 `import matplotlib.pyplot as plt`，或者括号没写完整。

7. 一个普通例子  
   画一周温度。

8. 一个故意写错的例子  
   `plt.title("Temperature Change"` 少了右括号。

9. 让用户自己修改  
   检查括号、引号是否成对出现。
""",
        "code": '''# Matplotlib 例子：画一周温度变化

import matplotlib.pyplot as plt

days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
temperatures = [22, 24, 23, 25, 26, 24, 23]

plt.figure(figsize=(6, 4))
plt.plot(days, temperatures, marker="o")
plt.xlabel("Day")
plt.ylabel("Temperature")
plt.title("Weekly Temperature Change")
plt.grid(True)
plt.show()
''',
        "exercise": """
请画出下面成绩数据的折线图：

`exams = ["第一次", "第二次", "第三次", "第四次"]`

`scores = [70, 78, 85, 90]`

要求添加横轴标签、纵轴标签和标题。
""",
        "answer": '''import matplotlib.pyplot as plt

exams = ["Test 1", "Test 2", "Test 3", "Test 4"]
scores = [70, 78, 85, 90]

plt.figure(figsize=(6, 4))
plt.plot(exams, scores, marker="o", color="tab:blue")
plt.xlabel("Exam")
plt.ylabel("Score")
plt.title("Score Change")
plt.grid(True)
plt.show()
''',
        "practice_code": '''import matplotlib.pyplot as plt

temperatures = [22, 24, 23, 25, 26, 24, 23]
plt.plot(temperatures)
plt.title("Weekly Temperature Change")
plt.show()
''',
        "buggy_code": '''import matplotlib.pyplot as plt

temperatures = [22, 24, 23, 25, 26, 24, 23]
plt.plot(temperatures)
plt.title("Weekly Temperature Change"
plt.show()
''',
    },
    RESEARCH_EXTENSION_CHAPTER_NAME: {
        "goal": "在理解通用 Python 基础和数据处理之后，再把同样的思路迁移到海洋、台风和 AI 科研数据。",
        "knowledge": """
### 1. 这个概念解决什么问题？

前面你已经学过变量、判断、循环、列表、函数、NumPy 和 Pandas。科研应用扩展要做的事，是把这些通用能力换到专业数据上。

### 2. 不学它会遇到什么麻烦？

你可能会觉得海表温度、风速、台风移动速度这些词很陌生，以为代码也变复杂了。其实很多时候只是变量名换了。

### 3. 用生活例子理解

前面计算商品总价：

```python
price = 10
number = 3
total = price * number
```

科研里计算海表降温：

```python
sst_before = 29.5
sst_after = 27.8
ssc = sst_before - sst_after
```

两者本质一样：都是先准备数据，再计算，再输出结果。

### 4. Python 代码怎么写

```python
sst_before = 29.5
sst_after = 27.8
ssc = sst_before - sst_after
print("海表降温幅度：", ssc)
```

### 5. Python 执行时发生了什么

Python 先把 29.5 放进 `sst_before`，把 27.8 放进 `sst_after`，再计算 `sst_before - sst_after`，最后把结果放进 `ssc`。

```text
age  ───>  18
sst_after   ───>  27.8

右边先计算：29.5 - 27.8 = 1.7
然后交给左边：ssc = 1.7
```

### 6. 常见错误

- 把 `sst_before` 拼成 `sst_befor`。
- 忘记安装 `numpy`、`pandas` 或 `scikit-learn`。
- 表格列名写错，例如真实列名是 `wind_speed`，代码写成 `windspeed`。

### 7. 一个海洋/台风相关例子

根据台风前后海表温度计算海表降温幅度。

### 8. 一个故意写错的例子

```python
ssc = sst_befor - sst_after
```

这里 `sst_befor` 拼错了。

### 9. 让用户自己修改

运行错误代码，查看 `NameError`，再把变量名改成前后一致的 `sst_before`。
""",
        "code": '''# 科研应用扩展例子：计算海表降温幅度

sst_before = 29.5
sst_after = 27.8
ssc = sst_before - sst_after

print("海表降温幅度：", ssc)

if ssc >= 1.0:
    print("明显降温")
else:
    print("降温不明显")
''',
        "exercise": """
请写代码计算：

- 台风前海表温度 `sst_before = 30.2`
- 台风后海表温度 `sst_after = 28.9`

然后计算 `ssc`，并打印结果。
""",
        "answer": '''sst_before = 30.2
sst_after = 28.9

ssc = sst_before - sst_after
print("海表降温幅度：", ssc)
''',
        "practice_code": '''sst_before = 29.5
sst_after = 27.8
ssc = sst_before - sst_after
print("海表降温幅度：", ssc)
''',
        "buggy_code": '''sst_before = 29.5
sst_after = 27.8
ssc = sst_befor - sst_after
print(ssc)
''',
    },
    "机器学习基础": {
        "goal": "理解特征、标签和一个最简单的预测流程。",
        "knowledge": """
机器学习可以理解为：让计算机从已有数据中学习规律，然后对新数据做预测。

在台风海洋研究中，一个简单问题可能是：

“能不能根据风速和台风移动速度，预测海表降温幅度 `ssc`？”

这里：

- 输入特征 `X`：例如 `wind_speed`、`translation_speed`。
- 预测目标 `y`：例如 `ssc`。
- 模型：负责从 `X` 到 `y` 学习关系。

第一阶段不必急着追求复杂模型，先理解数据如何进入模型、模型如何训练、如何预测。
""",
        "code": '''# 机器学习例子：用线性回归预测海表降温

import numpy as np
from sklearn.linear_model import LinearRegression

# X 是输入特征：第一列是风速，第二列是台风移动速度
X = np.array([
    [18.0, 5.0],
    [24.0, 4.2],
    [30.0, 3.5],
    [35.0, 3.0],
])

# y 是预测目标：海表降温幅度
y = np.array([0.5, 1.0, 1.8, 2.4])

model = LinearRegression()
model.fit(X, y)

new_sample = np.array([[28.0, 3.8]])
predicted_ssc = model.predict(new_sample)

print("预测海表降温:", predicted_ssc[0])
''',
        "exercise": """
假设你有 4 个样本，每个样本包含 `wind_speed` 和 `translation_speed`。

请用 `LinearRegression` 训练模型，并预测：

`wind_speed = 32.0`

`translation_speed = 3.2`

时的海表降温。
""",
        "answer": '''import numpy as np
from sklearn.linear_model import LinearRegression

X = np.array([
    [20.0, 5.5],
    [26.0, 4.6],
    [31.0, 3.8],
    [36.0, 3.1],
])

y = np.array([0.6, 1.2, 1.9, 2.7])

model = LinearRegression()
model.fit(X, y)

new_sample = np.array([[32.0, 3.2]])
predicted_ssc = model.predict(new_sample)

print("预测海表降温:", predicted_ssc[0])
''',
        "practice_code": '''from sklearn.linear_model import LinearRegression
import numpy as np

X = np.array([[20], [25], [30], [35]])
y = np.array([0.5, 0.8, 1.2, 1.6])

model = LinearRegression()
model.fit(X, y)
print("预测风速40m/s时的降温：", model.predict([[40]]))
''',
        "buggy_code": '''from sklearn.linear_model import LinearRegression
import numpy as np

X = np.array([[20], [25], [30], [35]])
y = np.array([0.5, 0.8, 1.2, 1.6])

model = LinearRegression()
model.fit(X, y)
print("预测结果：", model.predict(["40"]))
''',
    },
    "PyTorch MLP 入门": {
        "goal": "认识神经网络 MLP 的基本结构，为以后做深度学习打基础。",
        "knowledge": """
PyTorch 是深度学习中非常常用的框架。MLP 是 Multi-Layer Perceptron，也就是多层感知机。

你可以先把 MLP 理解成一个由多层计算组成的函数：

输入：风速、台风移动速度、海表温度等特征。

输出：预测的海表降温 `ssc`。

在真实科研中，深度学习模型通常需要更多数据、更严格的数据划分和误差评估。这里先看一个最小例子，理解模型、损失函数、优化器和训练循环。
""",
        "code": '''# PyTorch MLP 例子：用两个特征预测海表降温

import torch
import torch.nn as nn

# 输入特征：wind_speed 和 translation_speed
X = torch.tensor([
    [18.0, 5.0],
    [24.0, 4.2],
    [30.0, 3.5],
    [35.0, 3.0],
], dtype=torch.float32)

# 预测目标：ssc
y = torch.tensor([
    [0.5],
    [1.0],
    [1.8],
    [2.4],
], dtype=torch.float32)


class SimpleMLP(nn.Module):
    def __init__(self):
        super().__init__()

        # Sequential 可以把多层网络按顺序连接起来
        self.net = nn.Sequential(
            nn.Linear(2, 8),  # 输入 2 个特征，输出 8 个隐藏层神经元
            nn.ReLU(),       # 激活函数，让模型能学习非线性关系
            nn.Linear(8, 1),  # 输出 1 个预测值：ssc
        )

    def forward(self, x):
        return self.net(x)


model = SimpleMLP()
loss_fn = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

for epoch in range(200):
    pred = model(X)
    loss = loss_fn(pred, y)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

print("训练后的损失:", loss.item())

new_sample = torch.tensor([[28.0, 3.8]], dtype=torch.float32)
predicted_ssc = model(new_sample)
print("预测海表降温:", predicted_ssc.item())
''',
        "exercise": """
请把上面的 MLP 改成：

- 输入仍然是 2 个特征。
- 隐藏层神经元从 `8` 改成 `16`。
- 训练轮数从 `200` 改成 `300`。

观察预测结果是否变化。
""",
        "answer": '''import torch
import torch.nn as nn

X = torch.tensor([
    [18.0, 5.0],
    [24.0, 4.2],
    [30.0, 3.5],
    [35.0, 3.0],
], dtype=torch.float32)

y = torch.tensor([
    [0.5],
    [1.0],
    [1.8],
    [2.4],
], dtype=torch.float32)


class SimpleMLP(nn.Module):
    def __init__(self):
        super().__init__()

        self.net = nn.Sequential(
            nn.Linear(2, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
        )

    def forward(self, x):
        return self.net(x)


model = SimpleMLP()
loss_fn = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

for epoch in range(300):
    pred = model(X)
    loss = loss_fn(pred, y)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

new_sample = torch.tensor([[28.0, 3.8]], dtype=torch.float32)
predicted_ssc = model(new_sample)

print("训练后的损失:", loss.item())
print("预测海表降温:", predicted_ssc.item())
''',
        "practice_code": '''import torch
import torch.nn as nn

x = torch.tensor([[1.0, 2.0, 3.0]])
layer = nn.Linear(3, 1)
y = layer(x)
print(y)
''',
        "buggy_code": '''import torch
import torch.nn as nn

x = torch.tensor([[1.0, 2.0, 3.0]])
layer = nn.Linear(2, 1)
y = layer(x)
print(y)
''',
    },
}


LEARNING_LEVELS = [
    {
        "name": "程序是什么",
        "chapter": PYTHON_THINKING_CHAPTER_NAME,
        "why": "先理解程序就是一组按顺序执行的指令。",
        "can_do": "能用“第 1 步、第 2 步”的方式理解代码。",
        "next": "print 输出",
    },
    {"name": "print 输出", "chapter": "Python 基础", "why": "看见程序结果，建立反馈感。", "can_do": "能把文字、数字和变量显示出来。", "next": "变量"},
    {"name": "变量", "chapter": "Python 基础", "why": "程序需要记住数据。", "can_do": "能保存姓名、年龄、成绩、价格等信息。", "next": "数字和字符串"},
    {"name": "数字和字符串", "chapter": "Python 基础", "why": "理解文字和数字不能随便混用。", "can_do": "能区分 18 和 \"18\"。", "next": "if 判断"},
    {"name": "if 判断", "chapter": "Python 基础", "why": "让程序根据条件走不同路线。", "can_do": "能判断成绩是否及格。", "next": "for 循环"},
    {"name": "for 循环", "chapter": "Python 基础", "why": "重复处理一组数据。", "can_do": "能逐个打印购物清单。", "next": "列表"},
    {"name": "列表", "chapter": "Python 基础", "why": "按顺序保存多个数据。", "can_do": "能保存多个成绩或商品。", "next": "字典"},
    {"name": "字典", "chapter": "Python 基础", "why": "用“名字-内容”的方式保存信息。", "can_do": "能保存一名学生的姓名、年龄和成绩。", "next": "函数"},
    {"name": "函数", "chapter": "Python 基础", "why": "把一组步骤打包，重复使用。", "can_do": "能写计算总价的小函数。", "next": "综合小项目"},
    {"name": "综合小项目", "chapter": PROJECT_CHALLENGES_CHAPTER_NAME, "why": "把基础知识连起来解决小问题。", "can_do": "能做个人信息打印器、购物计算器等小工具。", "next": "数据处理入门"},
    {"name": "数据处理入门", "chapter": "Pandas 表格", "why": "进入列表、表格、CSV、画图。", "can_do": "能查看表格、算平均值、画简单图。", "next": "科研应用扩展"},
    {"name": "科研应用扩展", "chapter": RESEARCH_EXTENSION_CHAPTER_NAME, "why": "把通用 Python 能力迁移到海洋和 AI 数据。", "can_do": "能理解 sst、wind_speed、ssc 等科研变量。", "next": "继续做真实数据练习"},
]


FILL_BLANK_EXERCISES = {
    "Python 基础": [
        {"question": 'name = "小明"\nage = ____\nprint(age)', "answer": "18", "why": "这里需要给 age 变量放入一个数字，例如 18。"},
        {"question": 'score = 85\n\nif score >= ____:\n    print("及格")\nelse:\n    print("不及格")', "answer": "60", "why": "通常 60 分是及格线，所以条件写成 score >= 60。"},
        {"question": 'scores = [80, 90, 75]\n\nfor score in ______:\n    print(score)', "answer": "scores", "why": "for 要从列表 scores 里一个一个取出成绩。"},
    ],
    "NumPy 数组": [
        {"question": "import numpy as np\nscores = np.array([80, 90, 75])\nprint(np.____(scores))", "answer": "mean", "why": "np.mean 可以计算平均值。"},
        {"question": "import numpy as np\nscores = np.array([80, 90, 75])\nprint(np.____(scores))", "answer": "max", "why": "np.max 可以找到最大值。"},
    ],
    "Pandas 表格": [
        {"question": 'import pandas as pd\ndf = pd.DataFrame({"score": [85, 92, 76]})\nprint(df["____"].mean())', "answer": "score", "why": "表格里真实列名是 score。"},
        {"question": 'df["passed"] = df["score"] ____ 60', "answer": ">=", "why": "判断是否及格要看成绩是否大于等于 60。"},
    ],
    "Matplotlib 画图": [
        {"question": "import matplotlib.pyplot as plt\ntemperatures = [22, 24, 23]\nplt.____(temperatures)\nplt.show()", "answer": "plot", "why": "plt.plot 用来画折线图。"},
        {"question": 'plt.____("Weekly Temperature Change")', "answer": "title", "why": "plt.title 用来设置图标题。"},
    ],
}


ALL_CHAPTER_NAMES = (
    [FIRST_TIME_GUIDE_CHAPTER_NAME, SYSTEM_CHECK_CHAPTER_NAME, PYTHON_THINKING_CHAPTER_NAME]
    + ["Python 基础", HUMAN_LANGUAGE_CHAPTER_NAME, COMMON_MISTAKES_CHAPTER_NAME]
    + ["NumPy 数组", "Pandas 表格", "Matplotlib 画图", CSV_CHAPTER_NAME]
    + [PROJECT_CHALLENGES_CHAPTER_NAME, PYTHON_GLOSSARY_CHAPTER_NAME]
    + [RESEARCH_EXTENSION_CHAPTER_NAME, "机器学习基础", "PyTorch MLP 入门"]
    + [REAL_PY_FILE_PRACTICE_CHAPTER_NAME, DATA_MANAGEMENT_CHAPTER_NAME]
)


def get_default_progress() -> dict:
    """创建默认学习进度结构。"""
    return {
        "chapters": {
            chapter_name: {
                "completed": False,
                "run_count": 0,
                "error_types": [],
                "last_studied": "",
            }
            for chapter_name in ALL_CHAPTER_NAMES
        },
        "last_chapter": ALL_CHAPTER_NAMES[0],
    }


def load_json_file(file_path: Path, default_value):
    """读取本地 JSON 文件；如果文件不存在或格式错误，就返回默认值。"""
    data, status = read_json_safely(file_path, default_value)
    if status != "ok":
        DATA_FILE_WARNINGS.append(
            f"{file_path.name} 状态：{status}，已临时使用默认结构。你可以在“学习数据管理”页面点击修复。"
        )
    return data


def load_progress() -> dict:
    """读取学习进度，并兼容后续新增章节。"""
    progress = load_json_file(PROGRESS_FILE, get_default_progress())
    default_progress = get_default_progress()

    if not isinstance(progress, dict):
        progress = default_progress

    if not isinstance(progress.get("chapters"), dict):
        progress["chapters"] = {}

    for chapter_name, chapter_progress in default_progress["chapters"].items():
        if not isinstance(progress["chapters"].get(chapter_name), dict):
            progress["chapters"][chapter_name] = {}
        progress["chapters"][chapter_name].setdefault("last_studied", "")
        progress["chapters"][chapter_name].setdefault("run_count", 0)
        progress["chapters"][chapter_name].setdefault("error_types", [])
        progress["chapters"][chapter_name].setdefault("completed", False)

    progress.setdefault("last_chapter", ALL_CHAPTER_NAMES[0])
    return progress


def save_progress(progress: dict) -> None:
    """把学习进度保存到 progress.json。"""
    write_json_safely(PROGRESS_FILE, progress)


def save_mistakes(mistakes: list[dict]) -> None:
    """把错题记录保存到 mistakes.json。"""
    write_json_safely(MISTAKES_FILE, mistakes)


def load_mistakes() -> list[dict]:
    """读取本地错题记录。"""
    mistakes = load_json_file(MISTAKES_FILE, [])
    if not isinstance(mistakes, list):
        DATA_FILE_WARNINGS.append("mistakes.json 不是列表结构，已临时按空错题本处理。")
        return []
    return mistakes


def explain_error(error_text: str) -> str:
    """根据报错文本，返回适合初学者阅读的中文解释。"""
    return enhanced_error_explanation(error_text)


def enhanced_error_explanation(error_text: str) -> str:
    """给零基础用户看的增强版报错解释。"""
    details = {
        "NameError": (
            "变量没有定义",
            "你使用了一个 Python 从来没有见过的变量名。比如前面写的是 `name = \"小明\"`，后面却写 `print(nam)`。",
            "Python 不会自动猜测 `nam` 是不是 `name`，它只会严格按照你写的名字查找。",
            "检查报错最后一行提到的变量名，再回到前面看这个名字是否创建过、是否拼写完全一致。",
            "把 `print(nam)` 改成 `print(name)`。"
        ),
        "SyntaxError": ("语法错误", "某一行代码不符合 Python 语法。", "Python 像读句子一样读代码，括号、引号、冒号缺一个都会读不懂。", "检查报错指向的行，重点看括号、引号、冒号是否成对。", "把 `plt.title(\"标题\"` 改成 `plt.title(\"标题\")`。"),
        "IndentationError": ("缩进错误", "`if`、`for`、`def` 等后面的代码没有正确缩进。", "Python 用缩进判断哪些代码属于同一个代码块。", "检查报错行附近，看看该缩进的行前面有没有 4 个空格。", "把 `if score >= 60:\\nprint(\"及格\")` 改成 `if score >= 60:\\n    print(\"及格\")`。"),
        "TypeError": ("类型错误", "你把不适合一起操作的数据放在一起了。", "比如字符串 `\"18\"` 是文字，不是数字 18，不能直接和数字相加。", "检查参与计算的变量值，看它们是数字、字符串、列表还是别的类型。", "把 `age = \"18\"` 改成 `age = 18`。"),
        "ModuleNotFoundError": ("缺少库", "代码导入了当前环境没有安装的库。", "Python 找不到这个工具箱，所以无法继续。", "检查 import 后面的库名是否拼对，并确认是否已经 pip install。", "运行 `pip install 库名`，或先使用 requirements.txt 安装依赖。"),
        "ZeroDivisionError": ("除数为 0", "代码里出现了除以 0。", "数学上不能用一个数除以 0，Python 也不能算。", "检查 `/` 右边的变量，看看它为什么变成了 0。", "先判断 `if number != 0:` 再做除法。"),
        "KeyError": ("键或列名不存在", "你访问了字典或表格里没有的名字。", "Pandas 列名必须完全一致，多一个字母少一个字母都不行。", "先打印 `df.columns` 或查看字典有哪些 key。", "把 `df[\"scores\"]` 改成真实存在的 `df[\"score\"]`。"),
        "ValueError": ("值不合适", "数据的格式、形状或内容不符合函数要求。", "函数能理解某些格式，但你给它的值不符合规则。", "检查传给函数的数据内容、维度和格式。", "机器学习预测时，输入形状要和训练时一致。"),
        "FileNotFoundError": ("文件找不到", "代码给出的文件路径不存在。", "Python 会按路径去找文件，找不到就停止。", "检查文件名、文件夹、后缀和当前运行目录。", "确认 CSV 文件确实在指定位置。"),
    }

    error_type = get_error_type(error_text)
    if error_type not in details:
        return "暂时没有匹配到具体错误类型。建议先阅读报错最后一行，找到错误类型和出错行，再检查变量名、语法、数据类型和依赖库。"

    title, where, why, check, fix = details[error_type]
    return f"""**{error_type}：{title}**

1. **错在哪里**：{where}
2. **Python 为什么看不懂**：{why}
3. **应该检查哪一行**：优先看完整报错的最后一行，以及它上面标出的代码行。{check}
4. **修改思路**：{fix}
5. **类似错误例子**：变量名、列名、函数名都要前后一致，Python 不会自动帮你纠正拼写。
"""


def get_error_type(error_text: str) -> str:
    """从完整报错文本中识别错误类型。"""
    known_error_types = [
        "NameError",
        "SyntaxError",
        "IndentationError",
        "TypeError",
        "ModuleNotFoundError",
        "ZeroDivisionError",
        "KeyError",
        "ValueError",
        "FileNotFoundError",
    ]

    for error_type in known_error_types:
        if error_type in error_text:
            return error_type

    return "UnknownError"


def run_user_code(code: str) -> dict:
    """运行用户输入的 Python 代码，并捕获 print 输出、图像和完整报错。"""
    output_buffer = io.StringIO()
    global_env = {
        "__name__": "__main__",
    }
    result = {
        "success": True,
        "output": "",
        "error_text": "",
        "error_type": "",
        "figures": [],
    }

    try:
        # 运行前清空旧图，避免上一次 Matplotlib 图像残留。
        try:
            import matplotlib.pyplot as plt

            plt.close("all")
        except Exception:
            pass

        with contextlib.redirect_stdout(output_buffer):
            exec(code, global_env)

        result["output"] = output_buffer.getvalue()

        # 如果用户用 Matplotlib 画图，这里把图像取出来给 Streamlit 显示。
        try:
            import matplotlib.pyplot as plt

            result["figures"] = [plt.figure(number) for number in plt.get_fignums()]
        except Exception:
            result["figures"] = []

    except Exception:
        result["success"] = False
        result["output"] = output_buffer.getvalue()
        result["error_text"] = traceback.format_exc()
        result["error_type"] = get_error_type(result["error_text"])

    return result


def record_mistake(
    chapter_name: str,
    user_code: str,
    error_type: str,
    error_text: str,
    explanation: str,
) -> None:
    """把一次代码报错保存到 mistakes.json。"""
    mistakes = load_mistakes()
    mistakes.append(
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "chapter": chapter_name,
            "user_code": user_code,
            "error_type": error_type,
            "error_text": error_text,
            "explanation": explanation,
        }
    )
    save_mistakes(mistakes)


def update_error_progress(progress: dict, chapter_name: str, error_type: str) -> None:
    """把本章遇到过的报错类型写入学习进度。"""
    chapter_progress = progress["chapters"][chapter_name]
    if error_type not in chapter_progress["error_types"]:
        chapter_progress["error_types"].append(error_type)


def show_progress_panel(chapter_name: str, progress: dict) -> None:
    """显示当前章节完成状态和总体进度。"""
    chapter_progress = progress["chapters"][chapter_name]
    completed_count = sum(
        1 for item in progress["chapters"].values() if item.get("completed")
    )
    progress_percent = int(completed_count / len(ALL_CHAPTER_NAMES) * 100)

    col_status, col_button, col_total = st.columns([1, 1, 2])
    with col_status:
        if chapter_progress["completed"]:
            st.success("当前章节：已完成")
        else:
            st.info("当前章节：学习中")

    with col_button:
        if st.button("标记本章已完成", key=f"complete_{chapter_name}"):
            mark_chapter_studied(progress, chapter_name)
            st.rerun()

    with col_total:
        st.progress(progress_percent / 100)
        st.caption(f"总体学习进度：{progress_percent}%")


def mark_chapter_studied(progress: dict, chapter_name: str) -> None:
    """标记章节完成，并记录最后学习时间。"""
    progress.setdefault("chapters", {})
    progress["chapters"].setdefault(
        chapter_name,
        {
            "completed": False,
            "run_count": 0,
            "error_types": [],
            "last_studied": "",
        },
    )
    progress["chapters"][chapter_name]["completed"] = True
    progress["chapters"][chapter_name]["last_studied"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    progress["last_chapter"] = chapter_name
    save_progress(progress)


def show_review_reminder(chapter_name: str, progress: dict) -> None:
    """如果章节超过 3 天没复习，给出温和提醒。"""
    chapter_progress = progress.get("chapters", {}).get(chapter_name, {})
    last_studied = chapter_progress.get("last_studied", "")
    if not last_studied:
        return

    try:
        last_time = datetime.strptime(last_studied, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return

    days = (datetime.now() - last_time).days
    if days >= 3:
        st.warning(f"你已经 {days} 天没有复习“{chapter_name}”了，建议先快速回顾一下再继续。")


def show_learning_map(progress: dict, compact: bool = False) -> None:
    """显示 Python 闯关学习地图。"""
    if compact:
        completed = sum(
            1 for level in LEARNING_LEVELS
            if progress["chapters"].get(level["chapter"], {}).get("completed")
        )
        st.sidebar.progress(completed / len(LEARNING_LEVELS))
        st.sidebar.caption(f"闯关地图：{completed}/{len(LEARNING_LEVELS)} 关完成")
        return

    st.subheader("学习地图")
    st.caption("按照这条路线学习，可以从“看懂解释”逐步进入“能预测程序如何执行”。")

    for index, level in enumerate(LEARNING_LEVELS, start=1):
        chapter_progress = progress["chapters"].get(level["chapter"], {})
        status = "已完成" if chapter_progress.get("completed") else "未完成"
        with st.expander(f"第 {index} 关：{level['name']} | {status}", expanded=index <= 3):
            st.write(f"**对应章节：** {level['chapter']}")
            st.write(f"**为什么要学这一关：** {level['why']}")
            st.write(f"**学完后能做什么：** {level['can_do']}")
            st.write(f"**下一关：** {level['next']}")


def get_basic_completion_rate(progress: dict) -> float:
    """计算基础章节完成度，用于今日建议和跳关提醒。"""
    basic_chapters = [
        PYTHON_THINKING_CHAPTER_NAME,
        "Python 基础",
        HUMAN_LANGUAGE_CHAPTER_NAME,
        COMMON_MISTAKES_CHAPTER_NAME,
        PROJECT_CHALLENGES_CHAPTER_NAME,
        PYTHON_GLOSSARY_CHAPTER_NAME,
    ]
    completed = sum(
        1 for chapter in basic_chapters
        if progress.get("chapters", {}).get(chapter, {}).get("completed")
    )
    return completed / len(basic_chapters)


def show_jump_warning(selected_chapter: str, progress: dict) -> None:
    """基础完成度较低时，进入后续章节只提醒不阻止。"""
    advanced_chapters = {
        "NumPy 数组",
        "Pandas 表格",
        "Matplotlib 画图",
        "PyTorch MLP 入门",
        RESEARCH_EXTENSION_CHAPTER_NAME,
    }
    if selected_chapter in advanced_chapters and get_basic_completion_rate(progress) < 0.7:
        st.warning(
            "你现在基础章节掌握度还不高，建议先完成变量、判断、循环、列表、函数。"
            "否则后面的 NumPy、Pandas 和 PyTorch 会比较吃力。"
        )


def show_today_learning_suggestion(progress: dict) -> None:
    """根据学习进度和错题记录生成今日学习建议。"""
    st.subheader("今日学习建议")
    mistakes = load_mistakes()
    basic_rate = get_basic_completion_rate(progress)
    recent_errors = Counter(
        mistake.get("error_type", "UnknownError")
        for mistake in mistakes[-10:]
        if isinstance(mistake, dict)
    )
    last_chapter = progress.get("last_chapter", "Python 底层思维入门")
    last_studied = progress.get("chapters", {}).get(last_chapter, {}).get("last_studied", "")

    suggestions = []
    if basic_rate < 0.5:
        suggestions.append("基础完成度还不到 50%，今天建议先学：程序是什么、print 输出、变量、if 判断。")

    if recent_errors.get("NameError", 0) >= 2:
        suggestions.append("最近 NameError 比较多，建议复习：变量名、赋值、print，并查看错题本里的 NameError。")

    try:
        if last_studied:
            days = (datetime.now() - datetime.strptime(last_studied, "%Y-%m-%d %H:%M:%S")).days
            if days >= 3:
                suggestions.append(f"你已经 {days} 天没学习了，建议先复习上次学习章节：{last_chapter}。")
    except (TypeError, ValueError):
        suggestions.append("学习时间记录格式不完整，可以去“学习数据管理”点击修复数据文件。")

    if not suggestions and basic_rate >= 0.5:
        suggestions.append("基础完成度不错，今天可以进入：列表、函数、NumPy、Pandas。")

    for suggestion in suggestions:
        st.info(suggestion)


def show_version_info() -> None:
    """显示当前版本和更新日志。"""
    st.caption(f"当前版本：{APP_VERSION}")
    if PUBLIC_SAFE_MODE:
        st.warning("当前模式：公开分享模式。不能执行用户代码，只做解释和练习。")
    else:
        st.success("当前模式：本地练习模式。可以运行代码。")
    with st.expander("更新日志"):
        st.markdown(
            """
- 第一次使用引导
- 系统自检页面
- 真实 .py 文件练习入口
- 学习路线更清晰
- 稳定性检查增强
"""
        )


def show_first_time_guide(progress: dict) -> None:
    """第一次使用指南，帮助新手知道从哪里开始。"""
    st.header(FIRST_TIME_GUIDE_CHAPTER_NAME)
    show_version_info()
    st.markdown(
        """
### 1. 这个网站是干什么的

这是一个给零基础学习者使用的 Python 训练工具。它会帮你从“程序是什么”开始，逐步学会变量、判断、循环、列表、函数，再过渡到数据处理、科研应用和 AI。

### 2. 零基础用户应该按什么顺序学

不要一开始就学 NumPy、Pandas、PyTorch。它们很有用，但需要先理解 Python 基础。

推荐路线：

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

### 3. 每天建议怎么用

每天 20 到 40 分钟就够了：

1. 先看“今日学习建议”。
2. 学一个小概念。
3. 在代码练习区先猜输出，再运行。
4. 如果报错，先读报错最后一行。
5. 最后做一个填空题或小项目。

### 4. 重要提醒

前期不要追求写复杂代码。先训练自己在脑子里模拟：

```text
这一行创建了什么变量？
这一行右边先算什么？
print 最后会显示什么？
```
"""
    )
    st.info("建议第一天先学：Python 底层思维入门 -> Python 基础 -> 把想法翻译成代码。")


def run_system_check(progress: dict) -> list[dict]:
    """执行系统自检，返回检查结果列表。"""
    checks = []

    def add_check(name: str, ok: bool, suggestion: str = "无需处理") -> None:
        checks.append({"检查项目": name, "检查结果": "正常" if ok else "异常", "修复建议": suggestion})

    add_check("progress.json 是否存在", PROGRESS_FILE.exists(), "点击“尝试自动修复”重建 progress.json。")
    add_check("mistakes.json 是否存在", MISTAKES_FILE.exists(), "点击“尝试自动修复”重建 mistakes.json。")

    progress_data, progress_status = read_json_safely(PROGRESS_FILE, get_default_progress())
    mistakes_data, mistakes_status = read_json_safely(MISTAKES_FILE, [])
    add_check("progress.json 是否能正常读取", progress_status in {"ok", "created"} and isinstance(progress_data, dict), "点击“尝试自动修复”。")
    add_check("mistakes.json 是否能正常读取", mistakes_status in {"ok", "created"} and isinstance(mistakes_data, list), "点击“尝试自动修复”。")
    add_check("当前章节数量是否正常", len(ALL_CHAPTER_NAMES) >= 10, "检查 ALL_CHAPTER_NAMES 配置。")

    test_progress = load_progress()
    save_progress_ok = write_json_safely(PROGRESS_FILE, test_progress)
    add_check("学习进度是否能保存", save_progress_ok, "检查 progress.json 文件权限。")

    test_mistakes = load_mistakes()
    save_mistakes_ok = write_json_safely(MISTAKES_FILE, test_mistakes)
    add_check("错题记录是否能保存", save_mistakes_ok, "检查 mistakes.json 文件权限。")

    if PUBLIC_SAFE_MODE:
        add_check(
            "代码练习区是否能运行简单代码",
            True,
            "当前是公开分享模式，已主动禁用用户代码执行，这是安全预期。",
        )
    else:
        result = run_user_code('print("hello")')
        add_check("代码练习区是否能运行简单代码", result["success"] and result["output"].strip() == "hello", "检查 run_user_code 函数。")

    explanation = explain_error("NameError: name 'nam' is not defined")
    add_check("常见报错解释函数是否能返回中文解释", "NameError" in explanation and "变量" in explanation, "检查 explain_error / enhanced_error_explanation。")

    return checks


def show_system_check(progress: dict) -> None:
    """显示系统自检页面。"""
    st.header(SYSTEM_CHECK_CHAPTER_NAME)
    st.info("系统自检用于确认学习数据、代码练习区和报错解释是否正常。")

    with st.spinner("正在运行，请稍等..."):
        checks = run_system_check(progress)

    st.dataframe(pd.DataFrame(checks), use_container_width=True)

    if any(item["检查结果"] == "异常" for item in checks):
        st.warning("发现异常。可以点击下面按钮尝试自动修复数据文件。")
    else:
        st.success("自检通过，核心功能看起来正常。")

    if st.button("尝试自动修复"):
        repaired_progress = repair_json_file(PROGRESS_FILE, get_default_progress())
        repaired_mistakes = repair_json_file(MISTAKES_FILE, [])
        if repaired_progress and repaired_mistakes:
            st.success("已重建数据文件，请刷新或重新进入页面。")
            st.rerun()
        else:
            st.error("自动修复失败，请检查文件权限。")


def show_real_py_file_practice(progress: dict) -> None:
    """帮助用户从网页练习过渡到真实 .py 文件。"""
    st.header(REAL_PY_FILE_PRACTICE_CHAPTER_NAME)
    st.info(".py 文件就是 Python 程序文件。终端运行 `python 文件名.py` 时，Python 会从上到下一行一行执行里面的代码。")

    tasks = [
        {
            "name": "任务 1：新建 hello.py",
            "goal": "练习创建并运行最简单的 Python 文件。",
            "steps": ["在 Cursor / VS Code 中新建 hello.py", "输入代码", "打开终端", "运行 python hello.py"],
            "code": 'print("你好，Python")',
            "command": "python hello.py",
            "mistakes": "文件名不要写成 hello.py.txt；终端要进入文件所在文件夹。",
            "check": "终端能看到：你好，Python",
        },
        {
            "name": "任务 2：新建 calculator.py",
            "goal": "练习变量、数字计算和 print。",
            "steps": ["保存商品单价 price", "保存数量 number", "计算 total", "打印 total"],
            "code": "price = 5\nnumber = 3\ntotal = price * number\nprint(total)",
            "command": "python calculator.py",
            "mistakes": "不要把数字写成字符串，例如不要写 price = \"5\"。",
            "check": "终端能看到：15",
        },
        {
            "name": "任务 3：新建 score_check.py",
            "goal": "练习 if 判断。",
            "steps": ["保存成绩 score", "判断 score >= 60", "打印及格或不及格"],
            "code": 'score = 85\n\nif score >= 60:\n    print("及格")\nelse:\n    print("不及格")',
            "command": "python score_check.py",
            "mistakes": "if 后面要有冒号；print 前面要缩进。",
            "check": "终端能看到：及格",
        },
        {
            "name": "任务 4：新建 shopping_list.py",
            "goal": "练习列表和 for 循环。",
            "steps": ["用列表保存 3 个商品", "用 for 循环逐个打印"],
            "code": 'shopping_list = ["苹果", "牛奶", "面包"]\n\nfor item in shopping_list:\n    print(item)',
            "command": "python shopping_list.py",
            "mistakes": "for 后面要有冒号；循环里面的 print 要缩进。",
            "check": "终端能逐行看到苹果、牛奶、面包。",
        },
    ]

    for task in tasks:
        with st.expander(task["name"], expanded=task["name"].startswith("任务 1")):
            st.write(f"**目标：** {task['goal']}")
            st.markdown("**操作步骤**")
            for index, step in enumerate(task["steps"], start=1):
                st.write(f"{index}. {step}")
            st.markdown("**代码示例**")
            st.code(task["code"], language="python")
            st.markdown("**终端运行命令**")
            st.code(task["command"], language="powershell")
            st.write(f"**常见错误：** {task['mistakes']}")
            st.write(f"**检查自己是否完成：** {task['check']}")


def show_mistake_book() -> None:
    """显示最近的错题 / 报错记录。"""
    mistakes = load_mistakes()
    st.subheader("错题本 / 报错记录")

    if not mistakes:
        st.caption("目前还没有报错记录。尝试运行一段错误代码后，这里会自动记录。")
        return

    for index, mistake in enumerate(reversed(mistakes[-5:]), start=1):
        title = f"{index}. {mistake['time']} | {mistake['chapter']} | {mistake['error_type']}"
        with st.expander(title):
            st.markdown("**中文解释**")
            st.info(mistake["explanation"])
            st.markdown("**用户代码**")
            st.code(mistake["user_code"], language="python")
            st.markdown("**完整报错**")
            st.code(mistake["error_text"], language="text")


def explain_code_line_by_line(code: str) -> list[dict]:
    """用新手能理解的语言，逐行解释一段 Python 代码。"""
    explanations = []

    for line_number, raw_line in enumerate(code.splitlines(), start=1):
        line = raw_line.strip()

        if not line:
            continue

        if line.startswith("#"):
            explanation = "这是注释，写给人看的说明。Python 运行时会跳过它。"
        elif line.startswith("import "):
            explanation = "导入一个库。可以把库理解成别人提前准备好的工具箱，导入后才能使用里面的工具。"
        elif line.startswith("from ") and " import " in line:
            explanation = "从某个库里导入指定工具。这样后面代码就可以直接使用这个工具。"
        elif line.startswith("print("):
            explanation = "把括号里的内容显示到页面或终端上。没有 print 时，程序可能已经算出结果，但人看不到。"
        elif line.startswith("if "):
            explanation = "这是条件判断。Python 会先判断条件是否成立，成立就走 if 下面缩进的路线。"
        elif line.startswith("else"):
            explanation = "这是另一条路线。当 if 条件不成立时，Python 会执行 else 下面缩进的代码。"
        elif line.startswith("for "):
            explanation = "这是循环。Python 会按顺序重复处理一组数据里的每一个元素。"
        elif "=" in line and "==" not in line and not line.startswith(("plt.", "st.")):
            left, right = line.split("=", 1)
            variable_name = left.strip()
            expression = right.strip()
            explanation = (
                f"创建或更新变量 `{variable_name}`。Python 会先处理右边 `{expression}`，"
                f"得到结果后，再把结果交给左边这个名字。变量像一个贴标签的盒子，"
                f"后面看到 `{variable_name}` 时，就会去这个盒子里取值。"
            )
        elif line.startswith("plt."):
            explanation = "这是用 Matplotlib 画图或设置图形。Python 会把数据交给画图工具，让结果变成图像。"
        elif line.startswith("model.fit"):
            explanation = "这是训练模型。模型会从输入 X 和目标 y 中学习两者之间的关系。"
        elif line.startswith("model.predict"):
            explanation = "这是让训练好的模型做预测，把新输入交给模型，得到预测结果。"
        else:
            explanation = "Python 会按当前这一行的语法执行操作。可以先看这一行有没有变量、函数调用或运算符。"

        explanations.append(
            {
                "line_number": line_number,
                "code": raw_line,
                "explanation": explanation,
            }
        )

    return explanations


def format_variable_state(env: dict) -> str:
    """把当前变量状态整理成适合表格显示的文字。"""
    if not env:
        return "暂无变量"

    parts = []
    for name, value in env.items():
        parts.append(f"{name} = {repr(value)}")
    return ", ".join(parts)


def trace_simple_variables(code: str) -> list[dict]:
    """追踪简单赋值和 print 代码的变量变化，复杂语句会跳过。"""
    rows = []
    env = {}

    for step, raw_line in enumerate(code.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("import ") or line.startswith("from "):
            continue

        changed_variable = "无"

        try:
            node = ast.parse(line).body[0]

            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name):
                    value = eval(
                        compile(ast.Expression(node.value), filename="<trace>", mode="eval"),
                        {"__builtins__": {}},
                        env,
                    )
                    env[target.id] = value
                    changed_variable = target.id
            elif (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Call)
                and getattr(node.value.func, "id", "") == "print"
            ):
                changed_variable = "print 输出，不改变变量"
            else:
                changed_variable = "复杂语句，暂不追踪"
        except Exception:
            changed_variable = "这一行暂时无法安全追踪"

        rows.append(
            {
                "步骤": len(rows) + 1,
                "代码": line,
                "新增/变化的变量": changed_variable,
                "当前变量状态": format_variable_state(env),
            }
        )

    return rows


def show_line_explanations(code: str) -> None:
    """在页面上展示逐行解释。"""
    explanations = explain_code_line_by_line(code)

    if not explanations:
        st.caption("还没有可以解释的代码。")
        return

    for item in explanations:
        st.markdown(f"**第 {item['line_number']} 行：**")
        st.code(item["code"], language="python")
        st.info(item["explanation"])


def show_variable_trace(code: str) -> None:
    """在页面上展示变量变化表。"""
    rows = trace_simple_variables(code)

    if not rows:
        st.caption("这段代码里暂时没有可追踪的简单变量变化。")
        return

    st.dataframe(pd.DataFrame(rows), use_container_width=True)


def detect_dangerous_code(code: str) -> list[str]:
    """检查用户代码中是否出现不适合新手运行的危险操作提示。"""
    dangerous_words = ["import os", "from os", "subprocess", "shutil.rmtree", "remove(", "unlink(", "rmdir(", "system("]
    return [word for word in dangerous_words if word in code]


def normalize_output(text: str) -> str:
    """把输出文本整理后用于比较预测和实际结果。"""
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def compare_prediction(user_prediction: str, actual_output: str) -> tuple[bool, str]:
    """比较用户预测和实际输出，并给出中文解释。"""
    predicted = normalize_output(user_prediction)
    actual = normalize_output(actual_output)

    if predicted == actual:
        return True, "预测正确。你已经能按执行顺序推理这段代码的输出了。"

    return False, (
        "预测和实际输出不一致。建议按这三个问题重新推一遍："
        "1. 每个变量最后存的是什么？2. print 打印的是变量名还是变量里的值？3. 有没有循环导致多次输出？"
    )


def explain_execution_steps(code: str) -> list[dict]:
    """对简单代码生成逐步执行解释。"""
    steps = []
    env = {}

    for raw_line in code.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("import ") or line.startswith("from "):
            continue

        output = ""
        explanation = "Python 按当前这一行执行。"

        try:
            node = ast.parse(line).body[0]

            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                variable_name = node.targets[0].id
                old_env = dict(env)
                value = eval(
                    compile(ast.Expression(node.value), filename="<step>", mode="eval"),
                    {"__builtins__": {"sum": sum, "len": len, "max": max, "min": min}},
                    env,
                )
                env[variable_name] = value

                if isinstance(node.value, ast.BinOp):
                    explanation = (
                        f"Python 先从当前变量里取出右边表达式需要的值，计算 `{line.split('=', 1)[1].strip()}`，"
                        f"得到 {repr(value)}，然后把它存进 `{variable_name}`。"
                    )
                elif variable_name in old_env:
                    explanation = f"更新变量 `{variable_name}`，把新值 {repr(value)} 存进去。"
                else:
                    explanation = f"创建变量 `{variable_name}`，把 {repr(value)} 存进去。"

            elif (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Call)
                and getattr(node.value.func, "id", "") == "print"
            ):
                values = []
                for arg in node.value.args:
                    values.append(
                        eval(
                            compile(ast.Expression(arg), filename="<step>", mode="eval"),
                            {"__builtins__": {}},
                            env,
                        )
                    )
                output = " ".join(str(value) for value in values)
                explanation = f"执行 print，把括号里的值显示出来。输出：{output}"
            else:
                explanation = "这一行包含判断、循环、函数或库调用，当前逐步解释器只做基础说明。"
        except Exception:
            explanation = "这一行暂时无法安全逐步执行。可以先用逐行解释理解它的含义。"

        steps.append(
            {
                "执行代码": line,
                "解释": explanation,
                "当前变量状态": format_variable_state(env),
                "输出": output or "无",
            }
        )

    return steps


def show_execution_steps(code: str) -> None:
    """在页面上显示逐步执行解释。"""
    steps = explain_execution_steps(code)

    if not steps:
        st.caption("这段代码暂时没有可逐步解释的简单语句。")
        return

    for index, step in enumerate(steps, start=1):
        with st.expander(f"第 {index} 步：执行 {step['执行代码']}", expanded=index == 1):
            st.write(step["解释"])
            st.markdown("**当前变量状态**")
            st.code(step["当前变量状态"], language="text")
            st.markdown("**输出**")
            st.code(step["输出"], language="text")


def show_beginner_mode_explanation(chapter_name: str) -> None:
    """开启零基础新手模式后，显示更细的编程思维解释。"""
    chapter_focus = {
        "Python 基础": ("变量、判断、循环、函数", "程序需要记住名字、年龄、成绩，并根据条件做判断。"),
        "NumPy 数组": ("数组", "一次处理多个成绩、价格或温度，而不是一个一个手算。"),
        "Pandas 表格": ("表格", "把学生姓名、年龄、成绩这些列组织成类似 Excel 的数据表。"),
        "Matplotlib 画图": ("画图", "把一周温度或成绩变化画成趋势图，让变化更容易看懂。"),
        RESEARCH_EXTENSION_CHAPTER_NAME: ("科研变量", "把前面学会的通用编程逻辑迁移到海洋、台风和 AI 数据。"),
        "机器学习基础": ("模型", "让模型从普通数字样本中学习规律，再预测新情况。"),
        "PyTorch MLP 入门": ("神经网络", "把输入特征经过多层计算，得到一个预测结果。"),
    }
    concept, problem = chapter_focus.get(chapter_name, ("Python 概念", "把人的想法拆成程序能执行的小步骤。"))

    st.warning(
        "不要先背代码。先问自己三个问题：1. 这段代码输入是什么？2. 中间做了什么处理？3. 最后输出什么结果？"
    )
    st.subheader("零基础新手理解")

    with st.expander("按新手理解模板看这个章节", expanded=True):
        st.markdown(
            f"""
**1. 这个概念解决什么问题？**

本章核心概念是 **{concept}**。它解决的问题是：{problem}

**2. 不学它会遇到什么麻烦？**

你可能只能看别人写好的代码，不知道数据是从哪里来、经过了什么处理、最后为什么得到这个结果。

**3. 用生活例子理解**

写程序像写做事步骤。你不能只说“算一下”，而要告诉电脑：先准备数据，再计算，再判断，再显示结果。

**4. Python 代码怎么写**

先写输入数据，再写处理过程，最后用 `print`、图表或表格把结果展示出来。

**5. Python 执行时发生了什么**

Python 通常从上到下一行一行执行。遇到变量名时，它会去找这个名字对应的值；遇到等号时，它会先算右边，再把结果交给左边。

**6. 常见错误**

变量名前后拼写不一致、忘记 `print`、把中文符号写进代码、缩进乱了、库没有安装。

**7. 一个普通生活例子**

`total = price * number` 表示用商品单价乘以数量，得到总价。

**8. 一个故意写错的例子**

`print(nam)`，这里 `nam` 拼错了，前面定义的是 `name`，会触发 `NameError`。

**9. 让用户自己修改**

先运行错误代码，读报错最后一行，再检查变量名是否和前面定义的一模一样。
"""
        )

    st.markdown(
        """
```text
变量像贴标签的盒子：

name   ───>  "小明"
age    ───>  18
score  ───>  85

赋值过程：

右边先计算：10 * 3 = 30
然后交给左边：total = 30

if 判断：

如果 score >= 60
走路线 A：及格
否则
走路线 B：不及格
```
"""
    )


def show_chapter_terms() -> None:
    """在章节中提供零基础术语解释入口。"""
    terms = {
        "程序": ("按顺序执行的一组步骤。", "像做菜步骤：先洗菜，再切菜，再下锅。", 'print("你好")', "容易以为程序会猜你的意思，其实它只按代码执行。"),
        "代码": ("写给电脑看的指令。", "像写给电脑的操作清单。", "age = 18", "容易漏括号、引号或冒号。"),
        "变量": ("给数据起的名字。", "像贴标签的盒子。", "score = 85", "容易变量名拼写前后不一致。"),
        "赋值": ("把右边的值放进左边的变量名。", "像把东西放进贴好标签的盒子。", "age = 18", "容易把 = 当成数学等号。"),
        "字符串": ("用引号包起来的文字。", "像写在纸条上的文字。", 'name = "小明"', "容易忘记加引号。"),
        "数字": ("可以计算的数值。", "像价格、年龄、成绩。", "price = 5", "容易把数字写成字符串。"),
        "列表": ("按顺序保存多个东西。", "像购物清单。", 'items = ["苹果", "牛奶"]', "容易忘记方括号或逗号。"),
        "字典": ("用名字-内容保存信息。", "像学生信息卡。", 'student = {"name": "小明"}', "容易把 key 写错。"),
        "条件判断": ("根据条件选择路线。", "像考试及格/不及格。", "if score >= 60:", "容易忘记冒号和缩进。"),
        "循环": ("重复做一件事。", "像逐个检查购物清单。", "for item in items:", "容易忘记循环体缩进。"),
        "函数": ("把一组步骤打包。", "像保存一个常用流程。", "def add(a, b):", "容易忘记调用函数。"),
        "参数": ("传给函数的数据。", "像点奶茶时告诉店员甜度。", 'say_hello("小明")', "容易参数数量不对。"),
        "返回值": ("函数处理后交回来的结果。", "像计算器算完给你的答案。", "return total", "容易忘记 return。"),
        "库": ("别人写好的工具箱。", "像拿来就能用的工具盒。", "import pandas as pd", "容易没安装就 import。"),
        "报错": ("Python 告诉你哪里看不懂。", "像老师指出哪一步错了。", "NameError", "容易不看最后一行。"),
        "调试": ("根据报错一步步修代码。", "像检查作业错题。", "print(name)", "容易一次改太多。"),
        "文件路径": ("文件在电脑里的位置。", "像家庭住址。", 'path = "data.csv"', "容易写错文件夹或后缀。"),
        "终端": ("输入命令的窗口。", "像和电脑直接对话的地方。", "python --version", "容易没有进入项目目录。"),
        "虚拟环境": ("给项目单独准备的 Python 环境。", "像给每门课单独准备文具盒。", "python -m venv .venv", "容易忘记激活。"),
        "依赖": ("项目需要安装的库。", "像做菜前需要准备的材料。", "pip install -r requirements.txt", "容易漏装。"),
    }

    with st.expander("本章常见术语解释"):
        selected_term = st.selectbox("选择术语", list(terms.keys()))
        meaning, analogy, example, mistake = terms[selected_term]
        st.write(f"**零基础解释：** {meaning}")
        st.write(f"**生活类比：** {analogy}")
        st.markdown("**最小例子**")
        st.code(example, language="python")
        st.write(f"**初学者容易错在：** {mistake}")


def show_code_breakdown_cards(chapter_name: str) -> None:
    """用卡片方式拆解每章示例代码。"""
    chapter = CHAPTERS[chapter_name]
    tabs = st.tabs(["完整代码", "一行一行解释", "程序执行流程", "变量变化", "常见错误", "修改练习"])

    with tabs[0]:
        st.code(chapter["code"], language="python")

    with tabs[1]:
        show_line_explanations(chapter["practice_code"])

    with tabs[2]:
        st.markdown(
            """
1. 准备输入数据：例如姓名、年龄、成绩、价格或数量。
2. 让 Python 按顺序处理数据：赋值、计算、判断、建模或画图。
3. 用 `print`、表格或图像把结果展示给人看。

```text
输入数据 -> 中间处理 -> 输出结果
```
"""
        )

    with tabs[3]:
        show_variable_trace(chapter["practice_code"])

    with tabs[4]:
        st.code(chapter["buggy_code"], language="python")
        st.info(explain_error(get_error_type(chapter["buggy_code"]) or "NameError"))
        st.markdown("重点检查：变量名、括号、引号、缩进、库是否安装、列名是否存在。")

    with tabs[5]:
        st.markdown("请把下面错误代码复制到代码练习区，运行一次，读报错最后一行，然后修复它。")
        st.code(chapter["buggy_code"], language="python")


def show_code_practice(chapter_name: str, progress: dict, beginner_mode: bool = False) -> None:
    """显示代码输入、运行结果、报错解释和故意制造错误练习。"""
    chapter = CHAPTERS[chapter_name]
    editor_key = f"code_editor_{chapter_name}"
    prediction_key = f"prediction_{chapter_name}"

    st.subheader("代码练习区")
    st.warning("这是本地学习工具，只运行你自己写的学习代码。不要复制运行来历不明的危险代码。")

    if editor_key not in st.session_state:
        st.session_state[editor_key] = chapter["practice_code"]

    with st.expander("试着修复这个错误"):
        st.markdown("下面这段代码故意包含一个错误。你可以把它放进练习区运行，观察报错，再尝试修复。")
        st.code(chapter["buggy_code"], language="python")
        if st.button("把错误代码填入练习区", key=f"use_buggy_{chapter_name}"):
            st.session_state[editor_key] = chapter["buggy_code"]
            st.rerun()

    user_code = st.text_area(
        "在这里输入或修改 Python 代码",
        key=editor_key,
        height=260,
    )

    dangerous_matches = detect_dangerous_code(user_code)
    if dangerous_matches:
        st.error(
            "检测到可能不适合新手运行的代码关键词："
            + "、".join(dangerous_matches)
            + "。请不要运行删除文件、调用系统命令或来历不明的代码。"
        )

    st.markdown("#### 运行前先猜一猜输出结果")
    user_prediction = st.text_area(
        "先不运行，自己预测 print 会输出什么",
        key=prediction_key,
        height=90,
        placeholder="例如：13",
    )

    st.markdown("#### 逐行解释")
    if st.button("解释这段代码", key=f"explain_{chapter_name}"):
        show_line_explanations(user_code)

    if st.button("逐步解释这段代码", key=f"step_{chapter_name}"):
        show_execution_steps(user_code)

    if PUBLIC_SAFE_MODE:
        st.info(
            "公开分享模式下，为了安全，网站不会真正执行用户输入的代码。"
            "你可以在本地版本中运行代码，或在 Cursor 中创建 .py 文件运行。"
        )

    if st.button("运行代码", type="primary", key=f"run_{chapter_name}", disabled=PUBLIC_SAFE_MODE):
        if dangerous_matches:
            st.error("为了安全，这段代码包含危险关键词，请删除相关代码后再运行。")
            return

        with st.spinner("正在运行，请稍等..."):
            result = run_user_code(user_code)
        chapter_progress = progress["chapters"][chapter_name]
        chapter_progress["run_count"] += 1
        chapter_progress["last_studied"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_progress(progress)

        st.markdown("#### 预测对比")
        st.write("你的预测：")
        st.code(user_prediction or "（没有填写预测）", language="text")

        st.markdown("#### 输出结果")
        if result["output"]:
            st.code(result["output"], language="text")
        else:
            st.caption("这次运行没有 print 输出。")

        if user_prediction.strip():
            is_correct, prediction_message = compare_prediction(user_prediction, result["output"])
            if is_correct:
                st.success(prediction_message)
            else:
                st.warning(prediction_message)

        for figure in result["figures"]:
            st.pyplot(figure)

        if result["success"]:
            st.success("代码运行成功。")
            st.markdown("#### 变量变化表")
            show_variable_trace(user_code)
        else:
            explanation = explain_error(result["error_text"])
            update_error_progress(progress, chapter_name, result["error_type"])
            save_progress(progress)
            record_mistake(
                chapter_name=chapter_name,
                user_code=user_code,
                error_type=result["error_type"],
                error_text=result["error_text"],
                explanation=explanation,
            )

            st.markdown("#### 报错信息")
            st.code(result["error_text"], language="text")
            st.markdown("#### 中文报错解释")
            st.error(explanation)

    run_count = progress["chapters"][chapter_name]["run_count"]
    error_types = progress["chapters"][chapter_name]["error_types"]
    st.caption(f"本章已运行代码 {run_count} 次。遇到过的报错类型：{', '.join(error_types) if error_types else '暂无'}")


def show_fill_blank_exercises(chapter_name: str) -> None:
    """显示代码填空题，帮助用户从读懂代码过渡到自己补代码。"""
    exercises = FILL_BLANK_EXERCISES.get(chapter_name, [])
    if not exercises:
        return

    st.subheader("代码填空题")
    for index, exercise in enumerate(exercises, start=1):
        with st.expander(f"填空题 {index}", expanded=index == 1):
            st.code(exercise["question"], language="python")
            answer_key = f"blank_{chapter_name}_{index}"
            user_answer = st.text_input("请填写 ____ 里的内容", key=answer_key)

            if st.button("检查答案", key=f"check_blank_{chapter_name}_{index}"):
                with st.spinner("正在运行，请稍等..."):
                    is_correct = user_answer.strip() == exercise["answer"]
                if is_correct:
                    st.success("回答正确。")
                else:
                    st.error("还不正确。")

                st.markdown("**正确答案**")
                st.code(exercise["answer"], language="text")
                st.markdown("**为什么这样写**")
                st.info(exercise["why"])


def show_chapter(chapter_name: str, progress: dict, beginner_mode: bool = False) -> None:
    """根据章节名称，把对应内容展示到页面上。"""
    chapter = CHAPTERS[chapter_name]

    progress["last_chapter"] = chapter_name
    save_progress(progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)
    st.info(chapter["goal"])

    if beginner_mode:
        show_beginner_mode_explanation(chapter_name)
        show_chapter_terms()

    tab_knowledge, tab_code, tab_exercise, tab_answer = st.tabs(
        ["知识点解释", "代码例子", "练习题", "参考答案"]
    )

    with tab_knowledge:
        st.markdown(chapter["knowledge"])

    with tab_code:
        if beginner_mode:
            show_code_breakdown_cards(chapter_name)
        else:
            st.code(chapter["code"], language="python")

    with tab_exercise:
        st.markdown(chapter["exercise"])
        st.warning("建议先自己写一遍，再去看参考答案。")

    with tab_answer:
        with st.expander("点击展开参考答案"):
            st.code(chapter["answer"], language="python")

    show_fill_blank_exercises(chapter_name)
    show_code_practice(chapter_name, progress, beginner_mode)
    show_mistake_book()


def show_python_thinking_chapter(progress: dict) -> None:
    """显示零基础必须理解的 Python 编程思维。"""
    chapter_name = PYTHON_THINKING_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)
    st.warning("不要先背代码。先问自己三个问题：输入是什么？中间处理什么？输出什么结果？")

    sections = [
        ("程序是什么", "程序就是一组按顺序执行的指令。就像实验步骤：先准备样品，再测量，再记录结果。"),
        ("Python 是怎么运行代码的", "Python 通常从上到下一行一行执行代码。上一行创建的变量，下一行才能使用。"),
        ("变量是什么", "变量不是数学里的未知数，而是程序里给数据起的名字。变量像贴了标签的盒子。"),
        ("等号 = 是什么意思", "Python 里的 = 不是“左右相等”，而是“把右边的值交给左边的变量名”。"),
        ("print 是什么", "print 是让程序把结果显示给人看。不写 print，程序可能已经计算了，但你看不到。"),
        ("if 判断是什么", "if 是让程序根据条件选择不同路线，例如降温明显就输出 A，否则输出 B。"),
        ("for 循环是什么", "for 是让程序重复做一件事，例如依次打印购物清单里的每个商品。"),
        ("函数是什么", "函数就是把一组步骤打包，以后可以重复使用。"),
        ("库是什么", "库就是别人写好的工具箱，比如 numpy、pandas、streamlit。"),
        ("报错是什么", "报错不是失败，而是 Python 在告诉你：我在哪一步看不懂。先看最后一行最重要。"),
    ]

    for title, text in sections:
        with st.expander(title, expanded=title in {"程序是什么", "变量是什么", "等号 = 是什么意思"}):
            st.markdown(text)

    st.subheader("文本图示")
    st.markdown(
        """
```text
程序执行顺序：

第 1 行 -> 第 2 行 -> 第 3 行 -> 第 4 行

变量：

age  ───>  18

赋值：

x = 10
不是“x 和 10 左右相等”
而是“把 10 存到名字 x 里面”

for 循环：

第 1 次：处理第 1 个商品
第 2 次：处理第 2 个商品
第 3 次：处理第 3 个商品
```
"""
    )

    st.subheader("最小练习")
    demo_code = """price = 10
number = 3
total = price * number
print(total)
"""
    st.code(demo_code, language="python")
    show_line_explanations(demo_code)
    st.markdown("#### 变量变化")
    show_variable_trace(demo_code)


def show_common_mistakes(progress: dict) -> None:
    """显示初学者常见误区、错误代码和修改方式。"""
    chapter_name = COMMON_MISTAKES_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)

    mistakes = [
        {
            "title": "把 Python 的 = 理解成数学等号",
            "wrong": "x = 10\n10 = x",
            "error": "SyntaxError: cannot assign to literal",
            "explain": "`=` 是赋值，不是判断左右相等。左边必须是变量名。",
            "right": "x = 10\nprint(x)",
            "why": "先把 10 存进 x，再用 print 显示 x。"
        },
        {
            "title": "变量名拼写前后不一致",
            "wrong": "name = \"小明\"\nprint(nam)",
            "error": "NameError: name 'nam' is not defined",
            "explain": "Python 会把 `name` 和 `nam` 当成两个完全不同的名字。",
            "right": "name = \"小明\"\nprint(name)",
            "why": "变量名必须前后一模一样。"
        },
        {
            "title": "忘记 print，导致看不到结果",
            "wrong": "total = 10 * 3",
            "error": "没有报错，但屏幕上没有输出",
            "explain": "Python 已经算出结果，但你没有要求它显示出来。",
            "right": "total = 10 * 3\nprint(total)",
            "why": "`print` 是把结果给人看的动作。"
        },
        {
            "title": "中英文符号混用",
            "wrong": "print（\"hello\"）",
            "error": "SyntaxError: invalid character",
            "explain": "代码里的括号和引号通常要用英文符号。",
            "right": "print(\"hello\")",
            "why": "Python 语法识别的是英文半角符号。"
        },
        {
            "title": "缩进乱了",
            "wrong": "if score >= 60:\nprint(\"及格\")",
            "error": "IndentationError: expected an indented block",
            "explain": "`if` 后面的路线需要缩进，表示这行属于 if。",
            "right": "if score >= 60:\n    print(\"及格\")",
            "why": "缩进告诉 Python 哪些代码属于同一个代码块。"
        },
        {
            "title": "字符串忘记加引号",
            "wrong": "station = A",
            "error": "NameError: name 'A' is not defined",
            "explain": "没有引号时，Python 会把 A 当成变量名。",
            "right": "station = \"A\"",
            "why": "文字内容要放在引号里。"
        },
        {
            "title": "数字和字符串混着计算",
            "wrong": "age = \"18\"\nprint(age + 1)",
            "error": "TypeError: can only concatenate str",
            "explain": "`\"18\"` 是字符串，不是数字 18。",
            "right": "age = 18\nprint(age + 1)",
            "why": "参与数学计算的数据应该是数字类型。"
        },
        {
            "title": "文件路径写错",
            "wrong": "open(\"data/typhoon.csv\")",
            "error": "FileNotFoundError: No such file or directory",
            "explain": "Python 在指定路径找不到这个文件。",
            "right": "open(\"正确的文件路径.csv\")",
            "why": "文件名、文件夹和当前运行位置都要对应。"
        },
        {
            "title": "没有安装库就 import",
            "wrong": "import cartopy",
            "error": "ModuleNotFoundError: No module named 'cartopy'",
            "explain": "当前 Python 环境里没有这个库。",
            "right": "pip install cartopy",
            "why": "先安装工具箱，再在代码里导入工具箱。"
        },
        {
            "title": "不看报错最后一行",
            "wrong": "print(nam)",
            "error": "NameError: name 'nam' is not defined",
            "explain": "报错可能很长，但最后一行通常最直接说明问题。",
            "right": "先读最后一行，再回到对应代码行检查。",
            "why": "最后一行通常包含错误类型和最关键原因。"
        },
    ]

    for item in mistakes:
        with st.expander(item["title"]):
            st.markdown("**错误代码**")
            st.code(item["wrong"], language="python")
            st.markdown("**报错信息**")
            st.code(item["error"], language="text")
            st.markdown("**中文解释**")
            st.info(item["explain"])
            st.markdown("**正确代码**")
            st.code(item["right"], language="python")
            st.markdown("**为什么这样改**")
            st.write(item["why"])


def show_human_language_to_code(progress: dict) -> None:
    """显示从人类想法拆解到 Python 代码的训练。"""
    chapter_name = HUMAN_LANGUAGE_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)
    st.warning("不要背代码。先把人的想法拆成输入、处理、输出，再翻译成 Python。")

    examples = [
        {
            "idea": "我想计算买 3 个苹果一共多少钱。",
            "steps": ["需要知道一个苹果多少钱", "需要知道买几个", "用单价乘以数量", "打印结果"],
            "code": "price = 5\nnumber = 3\ntotal = price * number\nprint(total)",
        },
        {
            "idea": "我想判断一个学生考试是否及格。",
            "steps": ["需要知道学生成绩", "判断成绩是否大于等于 60", "如果成立就输出及格", "否则输出不及格"],
            "code": "score = 85\n\nif score >= 60:\n    print(\"及格\")\nelse:\n    print(\"不及格\")",
        },
        {
            "idea": "我想把购物清单里的东西一个个打印出来。",
            "steps": ["准备购物清单", "用 for 循环一个个取出商品", "每取出一个就打印一次"],
            "code": "shopping_list = [\"苹果\", \"牛奶\", \"面包\"]\n\nfor item in shopping_list:\n    print(item)",
        },
        {
            "idea": "我想计算一组成绩的平均分。",
            "steps": ["准备成绩列表", "把所有成绩加起来", "除以成绩数量", "打印平均分"],
            "code": "scores = [80, 90, 75, 88]\nmean_score = sum(scores) / len(scores)\nprint(mean_score)",
        },
        {
            "idea": "我想把学生姓名和成绩放进表格。",
            "steps": ["导入 pandas", "准备姓名列", "准备成绩列", "创建 DataFrame"],
            "code": "import pandas as pd\n\ndf = pd.DataFrame({\n    \"name\": [\"小明\", \"小红\", \"小刚\"],\n    \"score\": [85, 92, 76],\n})\nprint(df)",
        },
        {
            "idea": "我想画出一周温度变化曲线。",
            "steps": ["导入 matplotlib", "准备温度列表", "画折线", "显示图像"],
            "code": "import matplotlib.pyplot as plt\n\ntemperatures = [22, 24, 23, 25, 26, 24, 23]\nplt.plot(temperatures)\nplt.title(\"Weekly Temperature Change\")\nplt.show()",
        },
    ]

    for item in examples:
        with st.expander(item["idea"], expanded=item["idea"].startswith("我想计算买")):
            st.markdown("**拆解**")
            for index, step in enumerate(item["steps"], start=1):
                st.write(f"{index}. {step}")
            st.markdown("**翻译成代码**")
            st.code(item["code"], language="python")
            st.markdown("**逐行理解**")
            show_line_explanations(item["code"])


def show_project_challenges(progress: dict) -> None:
    """显示综合小项目闯关。"""
    chapter_name = PROJECT_CHALLENGES_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)

    projects = [
        {
            "name": "个人信息打印器",
            "goal": "练习变量和 print",
            "human": "保存一个人的姓名、年龄和城市，并打印出来。",
            "steps": ["创建 name", "创建 age", "创建 city", "用 print 显示"],
            "knowledge": "变量、字符串、数字、print",
            "skeleton": 'name = ____\nage = ____\ncity = ____\n\nprint("姓名：", name)\nprint("年龄：", age)\nprint("城市：", city)',
            "answer": 'name = "小明"\nage = 18\ncity = "上海"\n\nprint("姓名：", name)\nprint("年龄：", age)\nprint("城市：", city)',
            "mistakes": "字符串要加引号；变量名要前后一致。",
            "challenge": "再增加一个 hobby 变量，打印兴趣爱好。",
        },
        {
            "name": "购物总价计算器",
            "goal": "练习变量、数字计算、print",
            "human": "计算买几个商品一共多少钱。",
            "steps": ["准备单价 price", "准备数量 number", "计算 total", "打印 total"],
            "knowledge": "变量、数字、乘法、print",
            "skeleton": "price = ____\nnumber = ____\ntotal = ____ * ____\nprint(total)",
            "answer": "price = 5\nnumber = 3\ntotal = price * number\nprint(total)",
            "mistakes": "不要把数字写成字符串，例如不要写 price = \"5\"。",
            "challenge": "增加 discount 折扣变量，计算打折后的价格。",
        },
        {
            "name": "成绩是否及格判断器",
            "goal": "练习 if 判断",
            "human": "判断一个成绩是否及格。",
            "steps": ["准备 score", "判断 score >= 60", "成立输出及格", "否则输出不及格"],
            "knowledge": "变量、比较运算、if、else、缩进",
            "skeleton": 'score = ____\n\nif score ____ 60:\n    print("及格")\nelse:\n    print("不及格")',
            "answer": 'score = 85\n\nif score >= 60:\n    print("及格")\nelse:\n    print("不及格")',
            "mistakes": "if 后面要有冒号；if 下面的 print 要缩进。",
            "challenge": "增加优秀判断：如果 score >= 90，输出“优秀”。",
        },
        {
            "name": "购物清单打印器",
            "goal": "练习列表和 for 循环",
            "human": "把购物清单里的商品一个个打印出来。",
            "steps": ["创建 shopping_list", "用 for 取出 item", "每次打印 item"],
            "knowledge": "列表、for 循环、print",
            "skeleton": 'shopping_list = ["苹果", "牛奶", "面包"]\n\nfor item in ____:\n    print(item)',
            "answer": 'shopping_list = ["苹果", "牛奶", "面包"]\n\nfor item in shopping_list:\n    print(item)',
            "mistakes": "for 后面要写从哪个列表里取；循环体要缩进。",
            "challenge": "打印时加上“我要买：”。",
        },
        {
            "name": "学生成绩统计器",
            "goal": "练习列表、sum、len、max、min",
            "human": "计算一组成绩的平均分、最高分和最低分。",
            "steps": ["准备 scores", "sum 求总分", "len 求数量", "max/min 求最高最低"],
            "knowledge": "列表、内置函数、数字计算",
            "skeleton": "scores = [80, 90, 75, 88]\nmean_score = ____(scores) / ____(scores)\nprint(mean_score)\nprint(max(scores))\nprint(min(scores))",
            "answer": "scores = [80, 90, 75, 88]\nmean_score = sum(scores) / len(scores)\nprint(mean_score)\nprint(max(scores))\nprint(min(scores))",
            "mistakes": "平均值是总和除以数量，不是除以固定数字。",
            "challenge": "统计大于等于 80 分的成绩有几个。",
        },
        {
            "name": "简单记账本",
            "goal": "练习列表、字典、循环",
            "human": "保存几笔消费记录，并逐条打印。",
            "steps": ["用字典保存一笔记录", "用列表保存多笔记录", "循环打印每笔记录"],
            "knowledge": "字典、列表、for 循环",
            "skeleton": 'records = [\n    {"name": "早餐", "money": 8},\n    {"name": "午餐", "money": 20},\n]\n\nfor record in records:\n    print(record["____"], record["____"])',
            "answer": 'records = [\n    {"name": "早餐", "money": 8},\n    {"name": "午餐", "money": 20},\n]\n\nfor record in records:\n    print(record["name"], record["money"])',
            "mistakes": "字典取值时 key 要加引号，并且要和字典里的 key 一致。",
            "challenge": "计算所有 money 的总和。",
        },
    ]

    for project in projects:
        with st.expander(project["name"], expanded=project["name"] == "个人信息打印器"):
            st.write(f"**项目目标：** {project['goal']}")
            st.write(f"**人类语言描述：** {project['human']}")
            st.markdown("**拆解步骤**")
            for index, step in enumerate(project["steps"], start=1):
                st.write(f"{index}. {step}")
            st.write(f"**需要用到的 Python 知识：** {project['knowledge']}")
            st.markdown("**代码骨架：用户自己补全**")
            st.code(project["skeleton"], language="python")
            st.markdown("**参考答案**")
            st.code(project["answer"], language="python")
            st.write(f"**常见错误：** {project['mistakes']}")
            st.write(f"**扩展挑战：** {project['challenge']}")


def show_python_glossary(progress: dict) -> None:
    """显示 Python 术语小词典。"""
    chapter_name = PYTHON_GLOSSARY_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)

    terms = {
        "程序": ("一组按顺序执行的指令。", "先保存价格，再计算总价，再打印结果。"),
        "代码": ("写给电脑看的具体指令。", "print(\"你好\")"),
        "变量": ("给数据起的名字，像贴标签的盒子。", "age = 18"),
        "赋值": ("把右边的值交给左边的变量名。", "score = 85"),
        "字符串": ("用引号包起来的文字。", 'name = "小明"'),
        "数字": ("可以参与数学计算的值。", "price = 5"),
        "列表": ("按顺序保存多个东西。", 'shopping_list = ["苹果", "牛奶"]'),
        "字典": ("用“名字-内容”的方式保存信息。", 'student = {"name": "小明", "score": 85}'),
        "条件判断": ("让程序根据条件走不同路线。", "if score >= 60:"),
        "循环": ("重复做一件事。", "for item in shopping_list:"),
        "函数": ("把一组步骤打包，之后可以重复使用。", "def say_hello(name):"),
        "参数": ("传给函数的数据。", 'say_hello("小明") 里的 "小明"'),
        "返回值": ("函数处理完后交回来的结果。", "return total"),
        "库": ("别人写好的工具箱。", "import pandas as pd"),
        "报错": ("Python 告诉你它在哪一步看不懂。", "NameError"),
        "调试": ("根据报错和输出一步步找问题、改问题。", "先看报错最后一行。"),
    }

    search = st.text_input("搜索术语", placeholder="例如：变量")
    for term, (explanation, example) in terms.items():
        if search and search not in term:
            continue
        with st.expander(term, expanded=term in {"程序", "变量", "赋值"}):
            st.write(explanation)
            st.markdown("**简单例子**")
            st.code(example, language="python")


def show_data_management(progress: dict) -> None:
    """学习数据管理：查看、清空和修复 progress/mistakes 文件。"""
    st.header(DATA_MANAGEMENT_CHAPTER_NAME)
    st.info("这里用于检查和修复本地学习记录文件，避免 progress.json 或 mistakes.json 损坏导致页面红屏。")

    mistakes = load_mistakes()
    chapters = progress.get("chapters", {})
    completed_count = sum(1 for item in chapters.values() if isinstance(item, dict) and item.get("completed"))
    run_count = sum(
        item.get("run_count", 0)
        for item in chapters.values()
        if isinstance(item, dict) and isinstance(item.get("run_count", 0), int)
    )
    error_counter = Counter(
        mistake.get("error_type", "UnknownError")
        for mistake in mistakes
        if isinstance(mistake, dict)
    )
    most_common_error = error_counter.most_common(1)[0][0] if error_counter else "暂无"
    latest_mistake_time = "暂无"
    if mistakes and isinstance(mistakes[-1], dict):
        latest_mistake_time = mistakes[-1].get("time", "暂无")

    col_progress, col_mistakes = st.columns(2)
    with col_progress:
        st.subheader("progress.json 基本信息")
        st.write(f"已完成章节数量：{completed_count}")
        st.write(f"总章节数量：{len(ALL_CHAPTER_NAMES)}")
        st.write(f"运行代码次数：{run_count}")
        st.write(f"最近学习章节：{progress.get('last_chapter', '暂无')}")

    with col_mistakes:
        st.subheader("mistakes.json 基本信息")
        st.write(f"总错题数量：{len(mistakes)}")
        st.write(f"最常见报错类型：{most_common_error}")
        st.write(f"最近一次报错时间：{latest_mistake_time}")

    st.subheader("数据文件状态")
    if DATA_FILE_WARNINGS:
        for warning in DATA_FILE_WARNINGS:
            st.warning(warning)
    else:
        st.success("当前未检测到 JSON 读取问题。")

    st.subheader("修复数据文件")
    if st.button("修复数据文件"):
        repaired_progress = repair_json_file(PROGRESS_FILE, get_default_progress())
        repaired_mistakes = repair_json_file(MISTAKES_FILE, [])
        if repaired_progress and repaired_mistakes:
            st.success("已重建 progress.json 和 mistakes.json 的默认结构。")
            st.rerun()
        else:
            st.error("修复失败，请检查文件权限。")

    st.subheader("危险操作")
    confirm_progress = st.checkbox("我确认要清空学习进度")
    if st.button("清空学习进度", disabled=not confirm_progress):
        if repair_json_file(PROGRESS_FILE, get_default_progress()):
            st.success("学习进度已清空，并恢复默认结构。")
            st.rerun()
        else:
            st.error("清空失败，请检查 progress.json 文件权限。")

    confirm_mistakes = st.checkbox("我确认要清空错题记录")
    if st.button("清空错题记录", disabled=not confirm_mistakes):
        if repair_json_file(MISTAKES_FILE, []):
            st.success("错题记录已清空。")
            st.rerun()
        else:
            st.error("清空失败，请检查 mistakes.json 文件权限。")


def show_csv_practice(progress: dict) -> None:
    """显示 CSV 上传、预览和基础数据质量检查。"""
    chapter_name = CSV_CHAPTER_NAME
    show_review_reminder(chapter_name, progress)

    st.header(chapter_name)
    show_progress_panel(chapter_name, progress)
    st.info("上传一个 CSV 文件，先练习查看普通表格的基础信息，例如学生表、商品表或成绩表。")

    uploaded_file = st.file_uploader("上传 CSV 文件", type=["csv"])

    if uploaded_file is None:
        st.caption("请上传一个 CSV 文件。可以先用学生成绩表、商品表或任意普通 CSV 练习。")
        show_mistake_book()
        return

    try:
        with st.spinner("正在运行，请稍等..."):
            df = pd.read_csv(uploaded_file)
    except Exception:
        error_text = traceback.format_exc()
        explanation = explain_error(error_text)
        record_mistake(
            chapter_name=chapter_name,
            user_code="pd.read_csv(uploaded_file)",
            error_type=get_error_type(error_text),
            error_text=error_text,
            explanation=explanation,
        )
        st.error("CSV 读取失败。")
        st.code(error_text, language="text")
        st.error(explanation)
        show_mistake_book()
        return

    st.success("CSV 读取成功。")
    st.subheader("前 5 行")
    st.dataframe(df.head())

    st.subheader("列名")
    st.write(list(df.columns))

    st.subheader("数据规模")
    st.write(f"行数：{df.shape[0]}，列数：{df.shape[1]}")

    st.subheader("每一列缺失值数量")
    st.dataframe(df.isna().sum().rename("missing_count"))

    lower_columns = {str(column).lower() for column in df.columns}
    useful_columns = {"sst", "wind_speed", "time", "translation_speed", "ssc"}
    matched_columns = sorted(lower_columns & useful_columns)

    if matched_columns:
        st.info(
            "检测到这些适合海洋/台风练习的列："
            + "、".join(matched_columns)
            + "。这些列适合后续进入科研应用扩展时练习画图、计算平均值或做简单预测。"
        )
    else:
        st.warning("没有检测到 sst、wind_speed、time 等科研列也没关系。零基础阶段先练习查看表格结构更重要。")

    show_mistake_book()


progress = load_progress()

# 左侧栏：章节菜单和学习提示
st.sidebar.title("AI科研Python训练器")
st.sidebar.caption(f"当前版本：{APP_VERSION}")
st.sidebar.caption("当前模式：公开分享模式" if PUBLIC_SAFE_MODE else "当前模式：本地练习模式")
beginner_mode = st.sidebar.toggle("零基础新手模式", value=True)
show_learning_map(progress, compact=True)
selected_chapter = st.sidebar.radio(
    "选择章节",
    ALL_CHAPTER_NAMES,
    index=ALL_CHAPTER_NAMES.index(progress.get("last_chapter", ALL_CHAPTER_NAMES[0]))
    if progress.get("last_chapter") in ALL_CHAPTER_NAMES
    else 0,
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "适合刚开始学习 Python，并希望未来用 AI 做海洋/台风研究的同学。"
)

# 主页面标题
st.title("AI科研Python训练器")
show_version_info()
show_today_learning_suggestion(progress)

completed_count_home = sum(
    1 for item in progress.get("chapters", {}).values()
    if isinstance(item, dict) and item.get("completed")
)
st.progress(completed_count_home / len(ALL_CHAPTER_NAMES))
st.caption(f"当前学习进度：{completed_count_home}/{len(ALL_CHAPTER_NAMES)} 个章节已完成")

st.subheader("推荐下一步")
if get_basic_completion_rate(progress) < 0.5:
    st.info("建议先从“第一次使用指南”和“Python 底层思维入门”开始。")
else:
    st.info("你可以继续做“小项目闯关”，或进入 NumPy / Pandas 数据处理。")

col_guide, col_check = st.columns(2)
with col_guide:
    st.info("第一次使用：请在左侧菜单选择“第一次使用指南”。")
with col_check:
    st.info("检查环境：请在左侧菜单选择“系统自检”。")

with st.expander("Python 闯关学习地图"):
    show_learning_map(progress)

show_jump_warning(selected_chapter, progress)

if DATA_FILE_WARNINGS:
    with st.expander("学习数据文件提示"):
        for warning in DATA_FILE_WARNINGS:
            st.warning(warning)
        st.caption("如果提示持续出现，请进入“学习数据管理”页面点击“修复数据文件”。")

if selected_chapter == CSV_CHAPTER_NAME:
    safe_render(show_csv_practice, progress)
elif selected_chapter == FIRST_TIME_GUIDE_CHAPTER_NAME:
    safe_render(show_first_time_guide, progress)
elif selected_chapter == SYSTEM_CHECK_CHAPTER_NAME:
    safe_render(show_system_check, progress)
elif selected_chapter == PYTHON_THINKING_CHAPTER_NAME:
    safe_render(show_python_thinking_chapter, progress)
elif selected_chapter == COMMON_MISTAKES_CHAPTER_NAME:
    safe_render(show_common_mistakes, progress)
elif selected_chapter == HUMAN_LANGUAGE_CHAPTER_NAME:
    safe_render(show_human_language_to_code, progress)
elif selected_chapter == PROJECT_CHALLENGES_CHAPTER_NAME:
    safe_render(show_project_challenges, progress)
elif selected_chapter == PYTHON_GLOSSARY_CHAPTER_NAME:
    safe_render(show_python_glossary, progress)
elif selected_chapter == DATA_MANAGEMENT_CHAPTER_NAME:
    safe_render(show_data_management, progress)
elif selected_chapter == REAL_PY_FILE_PRACTICE_CHAPTER_NAME:
    safe_render(show_real_py_file_practice, progress)
else:
    safe_render(show_chapter, selected_chapter, progress, beginner_mode)
