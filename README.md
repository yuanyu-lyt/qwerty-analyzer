# qwerty — 基于 Python AST 的代码质量静态分析工具

> 开源软件基础课程大作业 · 基于 `ast` 标准库与 `libcst` 的 Python 代码质量静态分析工具

`qwerty` 是一个命令行静态分析工具，通过解析 Python 源码的抽象语法树（AST），
对代码的**复杂度、可维护性、可读性与安全性**进行自动化检测，并输出
控制台 / JSON / HTML 三种形式的分析报告。

## 特性

- 零依赖即可运行：核心分析仅使用 Python 标准库 `ast`
- 9 条可插拔检测规则，覆盖复杂度、可维护性、可读性、安全性四个维度
- 圈复杂度（McCabe）与认知复杂度双指标度量
- 基于函数体指纹的重复代码检测
- 输出 HTML 可视化报告（内嵌图表，离线可开）
- 可选 `libcst` 自动修复：安全地移除未使用导入，保留原始代码格式与注释

## 检测规则

| 规则 ID | 名称 | 维度 | 说明 |
|---|---|---|---|
| `complexity/cyclomatic` | 圈复杂度 | 复杂度 | McCabe 圈复杂度，超过阈值提示 |
| `complexity/cognitive` | 认知复杂度 | 复杂度 | 嵌套控制流加权，衡量可读性负担 |
| `maintainability/long-function` | 过长函数 | 可维护性 | 函数体语句数超过阈值 |
| `readability/magic-number` | 魔法数字 | 可读性 | 未命名常量字面量，建议提取常量 |
| `security/unsafe-calls` | 危险调用 | 安全性 | eval/exec、命令注入、不安全反序列化 |
| `maintainability/unused-imports` | 未用导入 | 可维护性 | 导入但从未使用 |
| `maintainability/unused-variables` | 未用变量 | 可维护性 | 赋值后从未使用的变量/参数 |
| `style/naming` | 命名规范 | 可读性 | 类名/函数名是否符合 PEP 8 |
| `maintainability/duplicate-code` | 重复代码 | 可维护性 | 语义重复的函数实现 |

## 快速开始

```bash
# 运行分析（默认控制台输出）
python -m qwerty.cli path/to/project

# 生成 HTML 报告
python -m qwerty.cli path/to/project -f html -o report.html

# 生成 JSON 报告
python -m qwerty.cli path/to/project -f json -o report.json

# 调整阈值
python -m qwerty.cli path/to/project --max-complexity 8 --max-cognitive 12

# 自动修复未使用导入（需先 pip install libcst）
python -m qwerty.cli path/to/project --fix
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

## 项目结构

```
qwerty-analyzer/
├── qwerty/
│   ├── analyzer.py          # 核心分析器 QwertyAnalyzer
│   ├── ast_utils.py         # AST 遍历与复杂度度量
│   ├── models.py            # 数据模型（Issue / Report / Severity）
│   ├── fixer.py             # libcst 自动修复（可选）
│   ├── cli.py               # 命令行入口
│   ├── rules/               # 检测规则（可插拔）
│   │   ├── base.py
│   │   ├── complexity.py    # 圈复杂度 + 认知复杂度
│   │   ├── long_function.py
│   │   ├── magic_number.py
│   │   ├── unsafe_calls.py
│   │   ├── unused_imports.py
│   │   ├── unused_variables.py
│   │   ├── naming.py
│   │   └── duplicate.py
│   └── report/              # 报告输出
│       ├── console_report.py
│       ├── json_report.py
│       └── html_report.py
├── tests/                   # 单元测试
│   ├── test_rules.py
│   └── fixtures/sample_bad.py
├── examples/                # 示例报告
└── README.md
```

## 设计要点

- **规则可插拔**：所有规则继承自 `rules/base.py` 的 `Rule` 基类，
  新增规则只需实现 `check()` 方法并在 `rules/__init__.py` 注册。
- **核心实体命名**：主分析器类名 `QwertyAnalyzer` 满足大作业
  "将某个实体/类命名为 qwerty" 的要求。
- **`ast` 与 `libcst` 结合**：`ast` 负责轻量快速的分析遍历；
  `libcst` 用于保留格式的代码改写（自动修复），二者互补。

## 组员分工（建议）

| 组员 | 职责 |
|---|---|
| 组长 A | `ast_utils.py`、`analyzer.py`、复杂度/过长函数/危险调用规则、CLI |
| 组员 B | 魔法数字/未用导入/未用变量/命名规范/重复代码规则、报告输出、测试与文档 |
