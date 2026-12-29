# qwerty：基于 Python AST 的代码质量静态分析工具

**——开源软件基础课程大作业实验报告**

| 项目 | 内容 |
|---|---|
| 项目名称 | qwerty-analyzer（版本 1.0.0） |
| 项目仓库 | <https://github.com/yuanyu-lyt/qwerty-analyzer> |
| 实现语言 | Python 3（标准库 `ast`，可选依赖 `libcst`） |
| 报告日期 | 2026-12-29 |
| 组员信息 | 详见下方「组员信息与分工」 |

---

## 组员信息与分工

| 组员 | 姓名 | 学号 | GitHub 账号 | 主要分工 |
|---|---|---|---|---|
| 组长 | 刘云天 | 20242081572 | yuanyu-lyt | 项目骨架、核心分析器 `QwertyAnalyzer`、AST 遍历与复杂度度量算法、圈/认知复杂度与危险调用等规则、命令行入口、`libcst` 自动修复 |
| 组员 | 刘晟华 | 20242081294 | huashi1213 | 报告输出模块、单元测试体系，及参数过多/缺失文档字符串/宽泛异常捕获三条新增规则、实验报告撰写 |

---

## 摘要

随着软件规模不断扩大，代码质量（复杂度、可维护性、可读性与安全性）问题会显著增加后期维护与测试成本。本课程大作业设计并实现了一个基于 Python 抽象语法树（AST）的代码质量静态分析工具 `qwerty`。工具以 Python 标准库 `ast` 为核心，对单个文件或整个项目目录进行语法解析，通过 12 条可插拔检测规则从复杂度、可维护性、可读性/风格、安全性、健壮性五个维度自动发现问题，并支持控制台、JSON、HTML 三种报告格式输出；同时提供基于 `libcst` 的可选自动修复能力，可在保留代码原始格式的前提下移除未使用导入。项目采用 `unittest` 编写了 11 个单元测试用例，覆盖全部核心规则；在样例文件上命中 25 条问题，并在 Flask、Jinja2、click、packaging 等真实开源项目上完成了运行测试与误报/漏报分析。

**关键词**：静态分析；抽象语法树；代码质量；复杂度度量；Python；libcst

---

## 目录

1. [第一章 绪论](#第一章-绪论)
2. [第二章 相关技术与理论基础](#第二章-相关技术与理论基础)
3. [第三章 需求分析](#第三章-需求分析)
4. [第四章 系统设计](#第四章-系统设计)
5. [第五章 系统实现](#第五章-系统实现)
6. [第六章 测试](#第六章-测试)
7. [第七章 总结与展望](#第七章-总结与展望)
8. [参考文献](#参考文献)
9. [附录](#附录)

---

## 第一章 绪论

### 1.1 研究背景

软件规模的增长使得代码质量问题日益突出：过高的圈复杂度会让函数难以理解和测试，重复代码会放大修改成本，动态代码执行（`eval`/`exec`）和命令注入等不良实践会带来安全漏洞，过宽的异常捕获则会掩盖真实错误。人工代码评审虽然能够发现部分问题，但成本高、主观性强、难以覆盖大型项目的全部代码。静态分析工具通过直接解析源代码，在不运行程序的前提下自动识别潜在缺陷，已成为持续集成和代码审查流程中的重要组成部分。

### 1.2 研究意义

静态分析在代码审查中的价值主要体现在：

- **高效**：毫秒级完成数千行代码的扫描，远快于人工逐行 review；
- **可重复**：同一套规则对同一份代码给出一致结果，便于在 CI 中作为质量门禁；
- **可度量**：通过圈复杂度、认知复杂度等量化指标，使代码质量可比较、可跟踪；
- **可教育**：规则给出的明确位置与原因，能帮助开发者理解并改进代码习惯。

### 1.3 本文工作

本文设计并实现了基于 Python AST 的代码质量静态分析工具 `qwerty`，主要工作包括：

1. 实现核心分析器 `QwertyAnalyzer`，完成源码读取、AST 解析、规则调度与报告汇总；
2. 实现可插拔规则引擎与 `Rule` 基类，内置 12 条检测规则，覆盖复杂度、可维护性、可读性/风格、安全性、健壮性五个维度；
3. 实现圈复杂度（McCabe）与认知复杂度双指标度量算法；
4. 实现控制台、JSON、HTML 三种报告渲染器，其中 HTML 报告为自包含单文件，可离线打开；
5. 基于 `libcst` 实现可选的未使用导入自动修复功能，保留代码原始格式与注释；
6. 编写 11 个单元测试用例，并在样例文件与多个真实开源项目上完成测试和误报/漏报分析。

### 1.4 本文结构

第一章介绍研究背景、意义与本文工作；第二章介绍 AST、`ast` 模块、`libcst`、软件度量理论及现有工具对比；第三章进行需求分析，给出规则需求清单与用例描述；第四章给出系统总体架构、核心类设计、规则引擎、报告模块与复杂度算法设计；第五章介绍关键模块、典型规则、报告生成与自动修复的实现；第六章给出单元测试、样例检测结果、真实开源项目运行数据与误报/漏报分析；第七章总结全文并提出改进方向。

---

## 第二章 相关技术与理论基础

### 2.1 抽象语法树（AST）原理

程序源代码首先经过**词法分析**（Lexical Analysis）切分为 Token 流，再经过**语法分析**（Syntax Analysis）依据语言文法构建为抽象语法树（Abstract Syntax Tree，AST）。AST 以树形结构表示程序的语法结构：每个节点对应一种语法构造（如函数定义、赋值语句、二元运算、调用表达式等），节点之间的父子关系反映语法上的嵌套与包含关系。

例如，代码：

```python
def add(a, b):
    return a + b
```

解析为 AST 后，顶层是 `Module` 节点，包含一个 `FunctionDef` 节点，其 `body` 为 `Return` 节点，`Return.value` 为 `BinOp(left=Name('a'), op=Add(), right=Name('b'))`。静态分析规则只需遍历这棵树并检查节点类型、属性与上下文，即可在不执行代码的情况下完成检测。

AST 的优势在于：它已去除注释、空白、括号等与语义无关的细节，保留程序的结构化信息；同时节点通常带有源码位置信息（行号、列号），可以精确定位问题。

### 2.2 Python `ast` 模块

Python 标准库 `ast` 提供了从源码到 AST 的完整能力，本项目主要使用以下接口：

| 接口 | 用途 |
|---|---|
| `ast.parse(source)` | 将源码字符串解析为 `ast.Module` 语法树 |
| `ast.walk(node)` | 广度优先遍历所有子节点，规则实现的主要遍历方式 |
| `ast.NodeVisitor` / `ast.NodeTransformer` | 基于访问者模式的遍历与改写接口 |
| `node.lineno` / `node.col_offset` | 节点起始行号（1 起始）与列号（0 起始），用于问题定位 |
| `ast.get_docstring(node)` | 获取函数/类/模块的文档字符串 |
| `ast.literal_eval(node)` | 安全求值字面量表达式，用于收集已命名常量 |
| `ast.unparse(node)` | 将 AST 节点还原为等价的 Python 源码，用于重复代码指纹计算 |

`ast` 模块无需安装任何第三方依赖，是 `qwerty` 实现“零依赖即可运行”的基础。

### 2.3 `libcst` 介绍

`libcst`（LibCST）是 Instagram 开源的 Python 具体语法树（Concrete Syntax Tree，CST）库。与 `ast` 不同，CST 保留了源码中的全部格式信息——注释、空行、引号风格、缩进、括号等。基于 CST 进行代码改写时，未被修改的部分可以原样输出，因此特别适合实现自动修复功能。

`qwerty` 在 `qwerty/fixer.py` 中使用 `libcst.CSTTransformer`，通过重写 `leave_Import` 与 `leave_ImportFrom` 方法，在确认为未使用的导入节点上返回 `cst.RemoveFromParent()`，从而在保留其余代码格式与注释的前提下删除未使用导入。`libcst` 被声明为可选依赖（`pip install qwerty-analyzer[fix]`），未安装时核心分析功能不受影响。

### 2.4 软件度量理论

#### 2.4.1 圈复杂度（Cyclomatic Complexity）

圈复杂度由 Thomas J. McCabe 于 1976 年提出，用于衡量程序控制流的复杂程度，其本质是程序控制流图（CFG）中线性无关路径的数量。对于单个函数，常用简化计算方式为：

$$
CC = 1 + \sum_{d \in D} w(d)
$$

其中 $D$ 为决策点集合。本项目的具体实现（`ast_utils.cyclomatic_complexity`）如下表：

| 节点类型 | 含义 | 增量 |
|---|---|---|
| 基础 | 函数入口 | 1 |
| `If` / `For` / `AsyncFor` / `While` / `IfExp` / `ExceptHandler` / `Match` | 分支与循环结构 | 每个 +1 |
| `BoolOp`（`and` / `or`） | 布尔运算 | 每个多出的操作数 +1（`len(values) - 1`） |
| `comprehension` | 推导式中的循环 | 每个 +1 |

圈复杂度越高，函数的分支路径越多，越难测试与维护。经验上 1–10 为低风险，11–20 为中等风险。工具默认阈值 `max_complexity = 10`，超过阈值发出 `WARNING`；当复杂度超过阈值 2 倍时升级为 `ERROR`。

#### 2.4.2 认知复杂度（Cognitive Complexity）

认知复杂度由 SonarSource 提出，关注“人类理解代码的难度”。与圈复杂度只统计分支数量不同，认知复杂度会对**嵌套的控制流**施加额外惩罚：同样是一个 `if`，嵌套在 3 层循环内部时比位于函数顶层更难理解。

本项目实现了简化的认知复杂度算法（`ast_utils.cognitive_complexity`），采用显式栈保存 `(节点, 当前嵌套层级)`：

- `For` / `AsyncFor` / `While` / `ExceptHandler` / `If` / `IfExp` / `comprehension`：贡献 `1 + level`，子节点嵌套层级 `+1`；
- `BoolOp`：贡献 `len(values) - 1`，子节点层级不变；
- 其他节点：层级不变。

工具默认阈值 `max_cognitive = 15`，超过阈值发出 `WARNING`，超过 2 倍阈值升级为 `ERROR`。需要说明的是，这是面向课程实现的简化版本，未完整实现 SonarSource 规范中的 `elif` 不计嵌套、递归回调等细节，因此结果适合作为相对可读性指标而非绝对标准。

### 2.5 现有工具对比

| 工具 | 定位 | 主要能力 | 不足 |
|---|---|---|---|
| Pylint | 综合型 Python 静态检查器 | 代码风格、错误检测、代码异味、重构建议，规则丰富且可配置 | 依赖多、配置复杂、速度较慢，初学者上手成本高 |
| Flake8 | 代码风格与静态检查（pycodestyle + pyflakes + mccabe） | PEP 8 风格检查、未使用导入/变量、圈复杂度提示 | 规则以风格与错误为主，安全类规则弱，缺少可视化报告 |
| Bandit | 面向安全的静态分析工具 | 常见安全漏洞模式检测（注入、反序列化、弱加密等） | 只关注安全维度，不覆盖复杂度与可维护性 |
| **qwerty（本项目）** | 面向教学与轻量场景的代码质量静态分析工具 | 零依赖运行，覆盖复杂度/可维护性/风格/安全/健壮性五个维度，输出控制台/JSON/HTML 报告，支持可插拔规则与可选自动修复 | 规则数量与深度不及成熟工具，缺少作用域分析与跨文件分析，存在一定误报 |

`qwerty` 并不追求替代上述工业级工具，而是通过自主实现 AST 解析、规则引擎、复杂度度量和报告渲染的完整链路，深入理解静态分析工具的设计原理与实现方法。

---

## 第三章 需求分析

### 3.1 功能需求

| 编号 | 需求 | 说明 |
|---|---|---|
| F1 | 多维度规则检测 | 能够对单个 `.py` 文件或整个项目目录进行扫描，从复杂度、可维护性、可读性/风格、安全性、健壮性等维度检测问题 |
| F2 | 多格式报告输出 | 支持控制台文本、JSON、HTML 三种输出格式，HTML 报告应自包含、可离线打开 |
| F3 | 命令行交互 | 提供命令行入口 `python -m qwerty.cli` / `qwerty`，支持指定路径、输出格式、输出文件、阈值参数与递归开关 |
| F4 | 阈值可配置 | 支持自定义圈复杂度、认知复杂度、过长函数语句数阈值 |
| F5 | 自动修复（可选） | 支持使用 `libcst` 移除未使用的导入语句，保留代码格式 |
| F6 | 问题精确定位 | 每条问题应包含规则 ID、规则名称、严重级别、描述、文件路径、行号与源码片段 |

### 3.2 非功能需求

| 编号 | 需求 | 说明 |
|---|---|---|
| N1 | 零依赖运行 | 核心分析仅使用 Python 标准库，离线环境可运行（`libcst` 仅用于可选修复） |
| N2 | 规则可扩展 | 新增规则只需继承 `Rule` 基类并在规则注册表中注册，无需修改分析器核心逻辑 |
| N3 | 健壮性 | 单个文件解析失败或单条规则执行异常不应中断整体分析；不可读文件应被跳过 |
| N4 | 性能 | 扫描常见规模项目（数十个文件、上万行代码）应在秒级完成 |
| N5 | 可移植性 | 支持 Windows / Linux / macOS，Python 版本要求 ≥ 3.9 |

### 3.3 检测规则需求清单

当前版本共实现 12 条检测规则，覆盖 5 个维度：

| 序号 | 规则 ID | 名称 | 维度 | 默认级别 | 检测条件 |
|---|---|---|---|---|---|
| 1 | `complexity/cyclomatic` | 圈复杂度 | 复杂度 | WARNING | 函数圈复杂度 > 阈值（默认 10）；超过 2 倍阈值升级为 ERROR |
| 2 | `complexity/cognitive` | 认知复杂度 | 复杂度 | WARNING | 函数认知复杂度 > 阈值（默认 15）；超过 2 倍阈值升级为 ERROR |
| 3 | `maintainability/long-function` | 过长函数 | 可维护性 | WARNING | 函数体语句数 > 阈值（默认 50）；超过 2 倍阈值升级为 ERROR |
| 4 | `readability/magic-number` | 魔法数字 | 可读性 | INFO | 出现未命名的数字字面量（排除 0/1/-1/2 等常见常量及全大写常量名赋值） |
| 5 | `security/unsafe-calls` | 危险调用 | 安全性 | ERROR | `eval`/`exec`/`compile`/`__import__`、`os.system` 等命令调用、`subprocess` 不安全用法、`pickle.load(s)`、`yaml.load` 未指定 Loader |
| 6 | `maintainability/unused-imports` | 未用导入 | 可维护性 | WARNING | `import` / `from ... import` 导入的名称从未以 `Load` 方式出现 |
| 7 | `maintainability/unused-variables` | 未用变量 | 可维护性 | INFO | 函数内被赋值但从未使用的局部变量，或从未使用的参数（忽略 `self`/`cls` 与下划线开头名称） |
| 8 | `style/naming` | 命名规范 | 可读性/风格 | INFO | 函数名不符合 `snake_case`、类名不符合 `CapWords`（跳过魔术方法与 `test_*` 测试函数） |
| 9 | `maintainability/duplicate-code` | 重复代码 | 可维护性 | WARNING | 函数体语句数 ≥ 3 且规范化后的函数体指纹相同（MD5 一致） |
| 10 | `maintainability/too-many-arguments` | 参数过多 | 可维护性 | WARNING | 函数参数总数（含 `*args`/`**kwargs`）> 5 |
| 11 | `style/missing-docstring` | 缺少文档字符串 | 可读性/风格 | INFO | 公共函数、方法、类缺少 docstring（跳过名称以 `_` 开头的成员） |
| 12 | `robustness/bare-except` | 宽泛异常捕获 | 健壮性 | WARNING | 使用裸 `except:` 或捕获过于宽泛的 `Exception` |

### 3.4 用例描述

**用例名称**：开发者在提交代码前对项目目录执行一键扫描

| 项目 | 内容 |
|---|---|
| 参与者 | 开发者（命令行用户） |
| 前置条件 | 已安装 Python 3.9+，仓库代码可访问 |
| 触发条件 | 开发者在终端执行 `python -m qwerty.cli path/to/project` |
| 基本流程 | 1. 命令行解析路径与选项；2. `QwertyAnalyzer` 加载 12 条默认规则；3. 递归收集目标 `.py` 文件（跳过隐藏目录与 `__pycache__` 等）；4. 对每个文件解析 AST 并依次执行规则；5. 汇总为 `Report`；6. 按指定格式渲染报告并输出到终端或文件 |
| 异常流程 | 路径不存在：打印错误并返回退出码 2；文件语法错误：跳过该文件；单条规则异常：跳过该规则继续分析；`--fix` 且未安装 `libcst`：提示安装方式 |
| 后置条件 | 输出包含问题总数、各级别数量、按规则统计与问题明细的报告 |
| 验收标准 | 对 `tests/fixtures/sample_bad.py` 运行后应命中全部设计好的质量问题；11 个单元测试全部通过 |

典型命令示例：

```bash
# 控制台输出
python -m qwerty.cli path/to/project

# 生成 HTML / JSON 报告
python -m qwerty.cli path/to/project -f html -o report.html
python -m qwerty.cli path/to/project -f json -o report.json

# 调整阈值
python -m qwerty.cli path/to/project --max-complexity 8 --max-cognitive 12

# 自动修复未使用导入（需安装 libcst）
python -m qwerty.cli path/to/project --fix
```

---

## 第四章 系统设计

### 4.1 总体架构

系统采用分层架构，自下而上分为输入层、解析层、规则引擎层、报告输出层，另有一个可选的自动修复模块：

```mermaid
flowchart LR
    subgraph 输入层
        A[命令行参数 / 目标路径]
        B[.py 源文件集合]
    end
    subgraph 解析层
        C[read_source 读取源码]
        D[ast.parse 生成 AST]
    end
    subgraph 规则引擎层
        E[QwertyAnalyzer 规则调度]
        F[Rule 基类 + 12 条规则]
        G[ast_utils 遍历与复杂度度量]
    end
    subgraph 数据模型
        H[Issue / Report / Severity]
    end
    subgraph 报告输出层
        I[console_report]
        J[json_report]
        K[html_report]
    end
    L[fixer.py libcst 自动修复 - 可选]
    A --> B --> C --> D --> E
    E --> F
    F --> G
    F --> H
    E --> H
    H --> I & J & K
    A -. --fix .-> L
```

各层职责：

- **输入层**：`cli.py` 使用 `argparse` 解析路径、格式、输出文件与阈值；`analyzer.analyze_path` 负责收集目标文件（单文件直接分析，目录递归遍历并过滤 `.git` 等隐藏目录及 `venv`、`.venv`、`node_modules`、`__pycache__`、`build`、`dist`）。
- **解析层**：`ast_utils.read_source` 以 UTF-8 读取源码（非法字节以替换方式处理），`analyze_file` 调用 `ast.parse` 构建语法树，语法错误或读取失败时返回空结果。
- **规则引擎层**：`QwertyAnalyzer._build_default_rules` 根据 `ALL_RULES` 注册表实例化全部规则；`analyze_file` 对每条规则调用 `check(tree, filename, source_lines)` 并汇总返回的 `Issue`。`ast_utils` 封装节点遍历、函数收集、圈复杂度与认知复杂度计算。
- **数据模型**：`Severity` 枚举（INFO/WARNING/ERROR）、`Issue`、`RuleStats`、`Report` 数据类贯穿全流程。
- **报告输出层**：三种渲染器分别实现控制台彩色文本、结构化 JSON、自包含 HTML。
- **自动修复**：`fixer.py` 独立于分析流程，仅在 CLI 指定 `--fix` 时惰性导入并执行。

### 4.2 核心类设计

```mermaid
classDiagram
    class QwertyAnalyzer {
        +List~Rule~ rules
        +int max_complexity
        +int max_cognitive
        +int max_statements
        +frozenset max_magic_allowed
        +analyze_file(path) List~Issue~
        +analyze_path(path, recursive) Report
        -_build_default_rules() List~Rule~
    }

    class Rule {
        <<abstract>>
        +str rule_id
        +str name
        +str description
        +Severity default_severity
        +QwertyAnalyzer analyzer
        +check(tree, filename, source_lines) List~Issue~*
        +make_issue(node, filename, source_lines, message, severity) Issue
    }

    class TooManyArgumentsRule
    class MissingDocstringRule
    class BareExceptRule
    class CyclomaticComplexityRule
    class UnsafeCallsRule
    class DuplicateCodeRule
    class OtherRules

    class Issue {
        +str rule_id
        +str rule_name
        +Severity severity
        +str message
        +str file
        +int line
        +int column
        +str code
        +to_dict() Dict
    }

    class Report {
        +List~str~ files
        +List~Issue~ issues
        +int scanned_file_count
        +int error_count
        +int warning_count
        +int info_count
        +add_issue(issue)
        +rule_stats() List~RuleStats~
    }

    class RuleStats {
        +str rule_id
        +str rule_name
        +int total
        +int errors
        +int warnings
        +int infos
        +add(severity)
    }

    class Severity {
        <<enumeration>>
        INFO
        WARNING
        ERROR
    }

    QwertyAnalyzer "1" --> "*" Rule : 调度
    Rule <|-- TooManyArgumentsRule
    Rule <|-- MissingDocstringRule
    Rule <|-- BareExceptRule
    Rule <|-- CyclomaticComplexityRule
    Rule <|-- UnsafeCallsRule
    Rule <|-- DuplicateCodeRule
    Rule <|-- OtherRules
    Rule ..> Issue : 生成
    Report "1" --> "*" Issue : 汇总
    Report "1" --> "*" RuleStats : 聚合
    Issue --> Severity
```

核心类说明：

- **`QwertyAnalyzer`**：对外统一入口。构造时可传入自定义规则列表及三个阈值参数；默认情况下由 `ALL_RULES` 构建规则实例并调用 `cls(self)` 把分析器自身注入规则，使规则可以读取阈值配置。
- **`Rule` 抽象基类**：定义 `rule_id`、`name`、`description`、`default_severity` 四个类属性与抽象方法 `check`；提供模板方法 `make_issue`，统一完成行号、列号、源码行提取与 `Issue` 构造，避免各规则重复实现定位逻辑。
- **`Issue`**：单条问题的不可变数据载体，`to_dict()` 用于 JSON 序列化。
- **`Report`**：汇总一次分析的全部 `Issue`、扫描文件数与各级别计数，`rule_stats()` 按规则首次出现顺序聚合为 `RuleStats` 列表，供三种渲染器共用。
- **`Severity`**：字符串枚举，便于 JSON 序列化与 HTML 样式映射。

### 4.3 规则引擎设计

规则引擎采用**注册表 + 多态调度**的插件式设计，具备以下特点：

1. **统一接口**：所有规则继承 `Rule` 并实现 `check(tree, filename, source_lines) -> List[Issue]`，输入为已解析的 AST 与源码行列表，输出为该规则发现的问题列表。
2. **集中注册**：`qwerty/rules/__init__.py` 汇总导入全部规则类，维护 `ALL_RULES` 列表与 `__all__` 导出列表。新增规则只需三步：新建规则文件、在导入区与 `ALL_RULES` 末尾添加、在 `__all__` 中添加；分析器与报告模块无需任何修改。
3. **分析器注入**：`_build_default_rules` 以 `cls(self)` 实例化规则，规则可通过 `self.analyzer.max_complexity` 等属性读取用户配置的阈值，未绑定分析器时使用默认值。
4. **异常隔离**：`analyze_file` 对每条规则的 `check` 调用使用 `try/except Exception: continue` 包裹，保证单条规则异常不会中断整体分析。
5. **统一问题构造**：`Rule.make_issue` 通过 `ast_utils.get_line/get_col/get_source_line` 自动填充位置与源码片段，规则只需关注检测逻辑与提示文案。

### 4.4 报告模块设计

| 渲染器 | 函数 | 输出形式 | 特点 |
|---|---|---|---|
| 控制台 | `render_console(report)` | 带 ANSI 颜色（错误红、警告黄、提示蓝）的文本 | 适合终端即时查看，先输出汇总与规则分布，再列出逐条明细（级别、规则名、描述、`文件:行号`） |
| JSON | `render_json(report, indent=2)` | JSON 字符串 | 包含 `scanned_files`、`summary`（total/errors/warnings/infos）、`rules`（按规则统计数组）、`issues`（明细数组），便于程序二次处理与 CI 集成 |
| HTML | `render_html(report)` | 自包含单文件 HTML | 内嵌 CSS，无外部资源；顶部四张统计卡片（总数、错误、警告、提示），中部 CSS 横向条形图展示各规则问题分布（条宽按最大值归一化为百分比，颜色按是否含错误/警告区分），底部为问题明细表格（级别徽章、规则、位置、说明、代码片段），所有文本经 `html.escape` 转义 |

报告数据流为：`Report.add_issue` 累加计数 → `Report.rule_stats()` 生成规则聚合 → `render_*` 渲染。

### 4.5 复杂度度量算法设计

#### 4.5.1 McCabe 圈复杂度

对每个函数节点（`FunctionDef` / `AsyncFunctionDef`），使用 `ast.walk` 遍历其全部子孙节点：

```text
complexity = 1
for node in walk(func):
    if node is If | For | AsyncFor | While | IfExp | ExceptHandler | Match:
        complexity += 1
    elif node is BoolOp:
        complexity += len(node.values) - 1
    elif node is comprehension:
        complexity += 1
return complexity
```

#### 4.5.2 认知复杂度

采用显式栈代替递归，栈元素为 `(节点, 当前嵌套层级 level)`：

```text
complexity = 0
stack = [(func, 0)]
while stack:
    node, level = stack.pop()
    if node is For | AsyncFor | While | ExceptHandler | If | IfExp | comprehension:
        complexity += 1 + level
        push children with level + 1
    elif node is BoolOp:
        complexity += max(len(node.values) - 1, 0)
        push children with same level
    else:
        push children with same level
```

#### 4.5.3 阈值与严重级别映射

复杂度规则根据阈值动态决定级别：`value > threshold * 2` 时为 `ERROR`，`threshold < value <= threshold * 2` 时为 `WARNING`。过长函数规则同样采用该映射（语句数 > 100 时为 ERROR，默认阈值 50）。

---

## 第五章 系统实现

### 5.1 项目结构与代码规模

```text
qwerty-analyzer/
├── qwerty/
│   ├── __init__.py          # 包入口，导出 QwertyAnalyzer/Issue/Report/Severity，版本 1.0.0
│   ├── analyzer.py          # 核心分析器 QwertyAnalyzer
│   ├── ast_utils.py         # AST 遍历与复杂度度量
│   ├── models.py            # 数据模型（Severity / Issue / RuleStats / Report）
│   ├── fixer.py             # 基于 libcst 的自动修复
│   ├── cli.py               # 命令行入口
│   ├── rules/               # 检测规则（base + 12 条规则）
│   │   ├── __init__.py      # ALL_RULES 注册表
│   │   ├── base.py
│   │   ├── complexity.py    # 圈复杂度 + 认知复杂度
│   │   ├── long_function.py
│   │   ├── magic_number.py
│   │   ├── unsafe_calls.py
│   │   ├── unused_imports.py
│   │   ├── unused_variables.py
│   │   ├── naming.py
│   │   ├── duplicate.py
│   │   ├── too_many_args.py
│   │   ├── missing_docstring.py
│   │   └── bare_except.py
│   └── report/              # console_report.py / json_report.py / html_report.py
├── tests/
│   ├── test_rules.py        # 11 个单元测试
│   └── fixtures/sample_bad.py
├── examples/report_sample.html
├── docs/                    # 报告大纲、实验报告与示例报告
├── pyproject.toml           # 项目元数据与 qwerty 命令入口
└── README.md
```

其中 `qwerty/` 包下共 23 个 Python 文件、1465 行源码（含 12 条规则），测试代码 89 行、样例文件 72 行。

### 5.2 关键模块实现

#### 5.2.1 `analyzer.py`

```python
class QwertyAnalyzer:
    def __init__(self, rules=None, max_complexity=10, max_cognitive=15,
                 max_statements=50, max_magic_allowed=frozenset()):
        self.rules = rules if rules is not None else self._build_default_rules()
        self.max_complexity = max_complexity
        self.max_cognitive = max_cognitive
        self.max_statements = max_statements
        self.max_magic_allowed = max_magic_allowed

    def _build_default_rules(self):
        return [cls(self) for cls in ALL_RULES]

    def analyze_file(self, path):
        lines = au.read_source(path)
        if lines is None:
            return []
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                tree = ast.parse(fh.read(), filename=path)
        except (SyntaxError, ValueError, OSError):
            return []
        issues = []
        for rule in self.rules:
            try:
                issues.extend(rule.check(tree, path, lines))
            except Exception:
                continue
        return issues
```

`analyze_path` 根据路径类型收集目标文件；目录扫描时使用 `os.walk`，并裁剪 `dirs` 跳过以 `.` 开头的隐藏目录及 `venv`、`.venv`、`node_modules`、`__pycache__`、`build`、`dist`，对每个 `.py` 文件累加 `Report.add_issue` 并记录 `scanned_file_count`。

#### 5.2.2 `ast_utils.py`

该模块提供节点遍历（`iter_nodes`、`iter_functions`）、位置提取（`get_line`、`get_col`）、源码读取与截取（`read_source`、`get_source_line`）以及前述圈复杂度与认知复杂度算法。`get_source_line` 按行号取出去除首尾空白的源码行，越界时返回空字符串，保证在异常情况下不抛错。

#### 5.2.3 `models.py`

使用 `dataclasses` 定义 `Issue`、`RuleStats`、`Report`，使用 `Enum` 定义 `Severity`。`Issue.to_dict()` 将 `severity` 转为字符串值；`Report.add_issue` 在追加问题的同时维护 `error_count` / `warning_count` / `info_count`；`Report.rule_stats()` 以 `rule_id` 聚合、按首次出现顺序返回 `RuleStats` 列表，供报告渲染与 JSON 序列化共用。

### 5.3 各规则实现

#### 5.3.1 圈复杂度规则（`complexity/cyclomatic`）

对每个函数计算 `au.cyclomatic_complexity(func)`，超过阈值即生成 `Issue`，并根据是否超过 2 倍阈值决定 `WARNING` 或 `ERROR`：

```python
threshold = self.analyzer.max_complexity if self.analyzer else 10
for func in au.iter_functions(tree):
    cc = au.cyclomatic_complexity(func)
    if cc > threshold:
        severity = Severity.ERROR if cc > threshold * 2 else Severity.WARNING
        issues.append(self.make_issue(
            func, filename, source_lines,
            f"函数「{au.function_name(func)}」圈复杂度为 {cc}，超过阈值 {threshold}",
            severity=severity,
        ))
```

认知复杂度规则（`complexity/cognitive`）结构相同，阈值取自 `max_cognitive`。

#### 5.3.2 危险调用规则（`security/unsafe-calls`）

该规则先通过 `_attr_path` 把 `ast.Attribute` 链还原为形如 `os.system`、`subprocess.run` 的点分路径，再按类别匹配调用：

- **动态代码执行**：`eval`、`exec`、`compile`、`__import__` → `ERROR`；
- **命令执行**：`os.system`、`os.popen`、`os.spawnl/spawnlp/spawnv/spawnvp` → `ERROR`；
- **subprocess 系列**：`subprocess.call/run/Popen/check_call/check_output`，若关键字参数 `shell=True` → `ERROR`，否则给出“建议使用参数列表形式调用”的 `WARNING`；
- **不安全反序列化**：`pickle.loads/load` → `WARNING`；`yaml.load()` 未指定 `Loader` → `WARNING`。

```python
path = _attr_path(node.func)
if path is None:
    continue
if path in self._DYNAMIC_EXEC:
    issues.append(self.make_issue(node, filename, source_lines,
        f"存在动态代码执行调用 {path}()，可能造成代码注入风险", severity=Severity.ERROR))
elif path in self._COMMAND:
    ...
elif path in self._SUBPROCESS:
    shell = _call_kwarg(node, "shell")
    if shell is not None and getattr(shell, "value", False) is True:
        ...  # ERROR
    else:
        ...  # WARNING
```

#### 5.3.3 重复代码规则（`maintainability/duplicate-code`）

对语句数不少于 3 的函数，使用 `ast.unparse(func.body)` 得到函数体源码，再通过正则将标识符替换为 `X`、数字替换为 `N`，消除变量名与常量差异后计算 MD5 指纹；指纹相同的函数归为同一重复组，组内除第一个外的每个函数各生成一条 `WARNING`：

```python
def _normalize(code):
    code = re.sub(r"[A-Za-z_]\w*", "X", code)
    code = re.sub(r"\b\d+(\.\d+)?\b", "N", code)
    return code

def _fingerprint(func):
    body_code = ast.unparse(func.body)
    return hashlib.md5(_normalize(body_code).encode("utf-8")).hexdigest()
```

该方式实现简单、与变量命名无关，但对语句顺序调整或部分相似的函数不敏感，属于基于结构归一的近似检测。

#### 5.3.4 新增的三条规则

以下三条规则由组员 huashi1213 在本轮迭代中新增，均遵循统一的规则注册与测试模式：

**（1）参数过多（`maintainability/too-many-arguments`，`qwerty/rules/too_many_args.py`）**

遍历所有 `FunctionDef` / `AsyncFunctionDef`，统计位置参数、仅关键字参数以及 `*args`/`**kwargs` 总数：

```python
@staticmethod
def _count_args(args: ast.arguments) -> int:
    total = len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
    if args.vararg is not None:
        total += 1
    if args.kwarg is not None:
        total += 1
    return total
```

当总数超过 `MAX_ARGS = 5` 时生成 `WARNING`，提示使用配置对象或数据类封装参数。该规则可发现过长的参数列表，提升接口可读性。

**（2）缺少文档字符串（`style/missing-docstring`，`qwerty/rules/missing_docstring.py`）**

遍历 `FunctionDef`、`AsyncFunctionDef`、`ClassDef`，跳过名称以 `_` 开头的私有成员与魔术方法，使用 `ast.get_docstring(node)` 判断是否存在文档字符串；缺失时生成 `INFO` 级别问题，并按节点类型在提示中区分“函数”与“类”。

**（3）宽泛异常捕获（`robustness/bare-except`，`qwerty/rules/bare_except.py`）**

遍历 `ast.ExceptHandler` 节点：`node.type is None` 即裸 `except:`，提示其会吞掉 `KeyboardInterrupt`/`SystemExit`；`node.type` 为名为 `Exception` 的 `ast.Name` 时，同样提示异常类型过于宽泛。两种情况均为 `WARNING`。

#### 5.3.5 其余规则实现摘要

| 规则 | 实现要点 |
|---|---|
| 过长函数 | 统计 `len(func.body)` 顶层语句数，超过 `max_statements`（默认 50）告警，超 2 倍为错误 |
| 魔法数字 | 收集全大写名称赋值作为已命名常量，与默认白名单 `{0, 1, -1, 2, 0.0, 1.0, 0.5, 100.0}` 合并；遍历 `ast.Constant` 中的 `int`/`float`（排除 `bool`），不在白名单则报 `INFO` |
| 未用导入 | 收集全部 `ast.Name(Load)` 名称；检查 `Import`（别名或首个模块名）与 `ImportFrom`（跳过 `__future__`），未出现则报 `WARNING` |
| 未用变量 | 对每个函数收集参数与 `Name(Store)`/`Name(Load)` 统计；忽略 `self`、`cls`、下划线开头名称；未使用参数报函数级 `INFO`，未使用局部变量报首个赋值节点 `INFO` |
| 命名规范 | 正则 `^[a-z_][a-z0-9_]*$` 校验函数、`^[A-Z][a-zA-Z0-9]*$` 校验类；跳过魔术方法与 `test_*` 函数 |

### 5.4 报告生成实现

- **控制台报告**（`console_report.py`）：使用 `\033[91m/93m/94m` ANSI 转义序列按级别着色，输出 64 字符分隔线、扫描文件数、问题总数与各级别统计、按规则计数（规则 ID 左对齐 32 字符）以及逐条明细（级别、规则名、`—` 后接描述，下一行缩进 `at 文件:行号`）。若无问题则输出“未发现问题，代码质量良好。”
- **JSON 报告**（`json_report.py`）：构造字典后 `json.dumps(..., ensure_ascii=False, indent=2)`，顶层键为 `scanned_files`、`summary`、`rules`、`issues`，中文不转义，便于阅读与下游工具消费。
- **HTML 报告**（`html_report.py`）：模板字符串内嵌 CSS 变量与响应式样式。`_render_bar_chart` 计算各规则数量相对最大值（`max_total`）的百分比作为条宽，颜色规则为：含错误用红色 `#e5484d`，否则含警告用橙色 `#f5a623`，否则用蓝色 `#3b82f6`；`_render_issues` 为每条问题生成一行表格并转义 HTML 特殊字符；顶部四张卡片展示总数/错误/警告/提示。生成文件不引用任何外部 CSS/JS/图片，可离线直接打开。

### 5.5 `libcst` 自动修复实现

`fixer.py` 首先用标准库 `ast` 收集源码中所有 `Name(Load)` 名称集合 `used`，再用 `libcst.parse_module` 解析为 CST，交给 `_RemoveUnusedImports` 变换器：

- `leave_Import`：若一条 `import a, b` 中所有别名（取点分首段）均不在 `used` 中，则 `cst.RemoveFromParent()` 删除整条语句并计数；
- `leave_ImportFrom`：跳过 `from x import *`，若所有导入别名均未使用则删除整条语句。

变换后通过 `new_module.code` 获取保留原始格式的新源码并写回文件，返回 `(removed, new_source)`。当 `libcst` 未安装时，`cli._run_fix` 的 `from .fixer import ...` 触发 `ImportError`，程序提示“自动修复需要安装 libcst（pip install libcst）”而不影响分析结果。需要说明的是，修复逻辑与未用导入规则类似，只依据名称是否出现，若存在同名遮蔽或动态引用可能误删，因此建议在版本控制下使用。

### 5.6 命令行实现

`cli.py` 基于 `argparse` 提供以下参数：

| 参数 | 类型/默认值 | 说明 |
|---|---|---|
| `path` | 必填位置参数 | 要分析的文件或目录 |
| `-f/--format` | `console`/`json`/`html`，默认 `console` | 报告格式 |
| `-o/--output` | 可选 | 输出文件路径，省略则打印到标准输出 |
| `--max-complexity` | int，默认 10 | 圈复杂度阈值 |
| `--max-cognitive` | int，默认 15 | 认知复杂度阈值 |
| `--max-statements` | int，默认 50 | 过长函数语句数阈值 |
| `--no-recursive` | flag | 仅扫描顶层目录 |
| `--fix` | flag | 扫描后使用 libcst 移除未使用导入 |

路径不存在时向标准错误输出错误信息并返回退出码 2；正常执行返回 0。`pyproject.toml` 同时声明了控制台脚本入口 `qwerty = "qwerty.cli:main"`。

---

## 第六章 测试

### 6.1 测试环境与测试方法

| 项目 | 内容 |
|---|---|
| 操作系统 | Windows 11 Pro（10.0.26300） |
| Python 版本 | Python 3.11.4 |
| 测试框架 | 标准库 `unittest` |
| 测试入口 | `python -m unittest discover -s tests -v` |
| 测试对象 | `tests/test_rules.py` + 样例 `tests/fixtures/sample_bad.py` |
| 用例总数 | 11 |

测试采用“样例驱动”的方法：`tests/fixtures/sample_bad.py` 故意包含多种代码质量问题；`RuleTestBase` 在 `setUpClass` 中创建一个默认 `QwertyAnalyzer` 并对样例文件执行一次分析，将结果按 `rule_id` 分组存入 `by_rule` 字典，各测试方法调用 `assert_rule_found(rule_id)` 断言该规则至少产生一条问题。`TestComplexity` 使用 `max_complexity=3, max_cognitive=3` 的低阈值确保复杂样例能被触发。

### 6.2 测试用例设计

| 序号 | 测试类 | 测试方法 | 断言规则 / 内容 |
|---|---|---|---|
| 1 | `TestComplexity` | `test_cyclomatic` | 低阈值下命中 `complexity/cyclomatic` |
| 2 | `TestComplexity` | `test_cognitive` | 低阈值下命中 `complexity/cognitive` |
| 3 | `TestMagicNumber` | `test_magic_number` | 命中 `readability/magic-number` |
| 4 | `TestUnsafeCalls` | `test_unsafe_calls` | 命中 `security/unsafe-calls` |
| 5 | `TestUnusedImports` | `test_unused_imports` | 命中 `maintainability/unused-imports` |
| 6 | `TestUnusedVariables` | `test_unused_variables` | 命中 `maintainability/unused-variables` |
| 7 | `TestNaming` | `test_naming` | 命中 `style/naming` |
| 8 | `TestDuplicateCode` | `test_duplicate_code` | 命中 `maintainability/duplicate-code` |
| 9 | `TestTooManyArguments` | `test_too_many_arguments` | 命中 `maintainability/too-many-arguments` |
| 10 | `TestMissingDocstring` | `test_missing_docstring` | 命中 `style/missing-docstring` |
| 11 | `TestBareExcept` | `test_bare_except` | 命中 `robustness/bare-except` |

实际执行结果：

```text
test_cognitive (test_rules.TestComplexity.test_cognitive) ... ok
test_cyclomatic (test_rules.TestComplexity.test_cyclomatic) ... ok
test_duplicate_code (test_rules.TestDuplicateCode.test_duplicate_code) ... ok
test_magic_number (test_rules.TestMagicNumber.test_magic_number) ... ok
test_naming (test_rules.TestNaming.test_naming) ... ok
test_too_many_arguments (test_rules.TestTooManyArguments.test_too_many_arguments) ... ok
test_unsafe_calls (test_rules.TestUnsafeCalls.test_unsafe_calls) ... ok
test_unused_imports (test_rules.TestUnusedImports.test_unused_imports) ... ok
test_unused_variables (test_rules.TestUnusedVariables.test_unused_variables) ... ok
test_missing_docstring (test_rules.TestMissingDocstring.test_missing_docstring) ... ok
test_bare_except (test_rules.TestBareExcept.test_bare_except) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.030s

OK
```

### 6.3 样例文件检测结果

`tests/fixtures/sample_bad.py` 共 72 行（53 行非空），包含命名不规范函数 `badFunction`、魔法数字、高圈/认知复杂度控制流、危险调用 `os.system`/`exec`、未使用导入与变量、重复函数 `duplicate_a`/`duplicate_b`、命名不规范类 `badclass`、6 参数函数 `too_many_args_function`、缺少 docstring 的函数与类、裸 `except` 等。

使用默认阈值运行 `python -m qwerty.cli tests/fixtures/sample_bad.py`，共检出 **25 条问题**：错误 2 条、警告 5 条、提示 18 条。按规则统计如下：

| 规则 ID | 规则名称 | 数量 | 级别分布 | 命中示例（行号 / 摘要） |
|---|---|---|---|---|
| `readability/magic-number` | 魔法数字 | 6 | INFO×6 | 第 11 行 `3.14159`、第 12 行 `50`、第 16 行 `10`、第 18 行 `1000`、第 19 行 `1.5`、第 29 行 `42` |
| `security/unsafe-calls` | 危险调用 | 2 | ERROR×2 | 第 30 行 `os.system(cmd)`、第 31 行 `exec("print('hello')")` |
| `maintainability/unused-imports` | 未用导入 | 2 | WARNING×2 | 第 4 行 `sys`、第 5 行 `json` |
| `maintainability/unused-variables` | 未用变量 | 1 | INFO×1 | 第 29 行局部变量 `unused_local` 赋值后未使用 |
| `style/naming` | 命名规范 | 3 | INFO×3 | 第 8 行函数 `badFunction`、第 49 行类 `badclass`、第 50 行方法 `MethodName` |
| `maintainability/duplicate-code` | 重复代码 | 1 | WARNING×1 | 第 42 行 `duplicate_b` 与 `duplicate_a` 重复 |
| `maintainability/too-many-arguments` | 参数过多 | 1 | WARNING×1 | 第 54 行 `too_many_args_function` 有 6 个参数，超过阈值 5 |
| `style/missing-docstring` | 缺少文档字符串 | 8 | INFO×8 | `duplicate_a`、`duplicate_b`、`badclass`、`MethodName`、`no_docstring_function`、`NoDocstringClass`、`some_method`、`risky_division` |
| `robustness/bare-except` | 宽泛异常捕获 | 1 | WARNING×1 | 第 71 行 `risky_division` 使用裸 `except:` |
| **合计** | | **25** | **2 / 5 / 18** | |

控制台报告输出节选：

```text
================================================================
qwerty 代码质量静态分析报告
================================================================
扫描文件数 : 1
问题总数   : 25  (错误 2 / 警告 5 / 提示 18)

  [readability/magic-number        ] 魔法数字  x6
  [security/unsafe-calls           ] 危险调用  x2
  [maintainability/unused-imports  ] 未用导入  x2
  [maintainability/unused-variables] 未用变量  x1
  [style/naming                    ] 命名规范  x3
  [maintainability/duplicate-code  ] 重复代码  x1
  [maintainability/too-many-arguments] 参数过多  x1
  [style/missing-docstring         ] 缺少文档字符串  x8
  [robustness/bare-except          ] 宽泛异常捕获  x1
----------------------------------------------------------------
[INFO] 魔法数字 — 疑似魔法数字 42，建议提取为具名常量
        at tests/fixtures/sample_bad.py:29
...
```

HTML 报告已生成并保存在 `docs/reports/fixture_report.html`（约 11.9 KB），用浏览器打开即可看到统计卡片、各规则分布条形图与 25 条问题明细表格，可用于报告截图。JSON 报告结构与字段见 5.4 节，运行 `-f json` 可复现。

### 6.4 真实开源项目运行结果

由于测试环境未安装 `requests` 且当前网络代理无法访问 PyPI，实验选取本机已安装的四个知名开源 Python 项目（Flask、Jinja2、click、packaging）进行真实项目扫描，并额外对 `qwerty` 自身源码做自扫描。测试条件：默认阈值、单次运行计时（含文件读取与 AST 解析）。

| 项目 | 版本 | 扫描 `.py` 文件数 | 总行数 | 耗时(ms) | 问题总数 | 错误 | 警告 | 提示 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Flask | 3.1.3 | 24 | 9,199 | 261.5 | 251 | 9 | 88 | 154 |
| Jinja2 | 3.1.6 | 25 | 14,425 | 592.6 | 714 | 21 | 155 | 538 |
| click | 8.4.1 | 17 | 11,865 | 441.2 | 664 | 15 | 181 | 468 |
| packaging | 26.3 | 22 | 12,715 | 476.3 | 283 | 23 | 85 | 175 |
| qwerty（自扫描） | 1.0.0 | 23 | 1,465 | — | 69 | 4 | 23 | 42 |

**Flask 3.1.3 各规则问题分布明细**：

| 规则 ID | 规则名称 | 总数 | 错误 | 警告 | 提示 |
|---|---|---:|---:|---:|---:|
| `style/missing-docstring` | 缺少文档字符串 | 89 | 0 | 0 | 89 |
| `maintainability/unused-variables` | 未用变量 | 50 | 0 | 0 | 50 |
| `maintainability/unused-imports` | 未用导入 | 44 | 0 | 44 | 0 |
| `maintainability/too-many-arguments` | 参数过多 | 15 | 0 | 15 | 0 |
| `readability/magic-number` | 魔法数字 | 13 | 0 | 0 | 13 |
| `complexity/cyclomatic` | 圈复杂度 | 11 | 1 | 10 | 0 |
| `complexity/cognitive` | 认知复杂度 | 10 | 2 | 8 | 0 |
| `robustness/bare-except` | 宽泛异常捕获 | 7 | 0 | 7 | 0 |
| `security/unsafe-calls` | 危险调用 | 6 | 6 | 0 | 0 |
| `maintainability/duplicate-code` | 重复代码 | 4 | 0 | 4 | 0 |
| `style/naming` | 命名规范 | 2 | 0 | 0 | 2 |
| **合计** | | **251** | **9** | **88** | **154** |

Flask 中问题最集中的文件为 `cli.py`（43 条）、`__init__.py`（39 条）、`json/tag.py`（31 条）、`app.py`（22 条）、`sansio/blueprints.py`（18 条）。典型检测示例如下：

- `app.py:1129` 函数 `make_response` 认知复杂度 32，超过阈值 15 → ERROR；
- `cli.py:1031` 调用 `eval()`、`cli.py:245` 调用 `__import__()` → ERROR；
- `app.py:226` `__init__` 有 11 个参数 → 参数过多 WARNING；
- `sansio/blueprints.py:516` `app_template_global` 与 `app_template_test` 函数体指纹相同 → 重复代码 WARNING。

HTML 完整报告已生成至 `docs/reports/flask_report.html`（约 95 KB，可离线打开，可用于报告截图）。

**qwerty 自扫描结果**（验证工具在自身代码上的表现）：23 个文件共 69 条问题，其中认知复杂度 7 条（4 条 ERROR 集中在报告渲染等函数）、圈复杂度 5 条 WARNING、魔法数字 11 条 INFO、未用导入 11 条 WARNING（多为 `__init__.py` 重导出场景）、参数过多 2 条、宽泛异常捕获 2 条（如分析器中隔离规则异常使用的 `except Exception`）、缺少文档字符串 22 条、未用变量 6 条、命名规范 3 条。自扫描结果表明规则能发现真实代码中的复杂度与风格问题，也暴露了工具自身的若干可改进点。

### 6.5 误报 / 漏报分析

结合样例与真实项目结果，对检测准确性分析如下：

**（1）漏报分析**

- 样例文件在默认阈值下命中的 9 条规则均按设计检出；圈复杂度与认知复杂度规则在单元测试中通过降低阈值至 3 验证命中；过长函数规则因样例中函数体语句数未超过默认阈值 50 而未在测试中触发（当前测试套件未覆盖该规则的低阈值场景，属测试覆盖不足）；
- 规则均基于单文件 AST 的语法模式，无法识别**跨文件重复代码**、**运行时动态构造的调用**（如 `getattr(builtins, "eval")`）以及**跨模块作用域**问题；
- 未使用变量规则只统计函数内 `Name` 的 `Store`/`Load`，对 `global`/`nonlocal`、闭包、属性赋值（`self.x`）等情况未覆盖，可能漏报或以参数形式误报；
- 缺少文档字符串规则只检查函数与类，不检查模块级 docstring；魔法数字规则只匹配数字 `Constant`，对运算结果、负数（Python AST 中 `-1` 为 `UnaryOp`，`-1` 白名单实际匹配不到 `Constant(-1)`）等处理有限；
- 认知复杂度为简化实现，未完整覆盖 `elif` 合并、递归调用等 SonarSource 细节，数值与工业工具不可直接比较。

**（2）误报分析**

- **未用导入（Flask 44 条、qwerty 自扫描 11 条）**：未考虑包 `__init__.py` 的**重导出**（re-export）、`TYPE_CHECKING` 条件导入、`__all__` 声明以及字符串形式动态引用，导致合法导入被报“未使用”，这是最主要的误报来源；自动修复在未识别这些场景时可能误删导入，应人工确认；
- **未用变量（Flask 50 条）**：接口重写或回调函数的参数（如 `get_send_file_max_age(self, filename)` 中未使用 `filename`）属于签名要求，规则将其视为未使用方法参数，属于设计取舍下的噪音，可通过约定下划线前缀 `_filename` 抑制；
- **命名规范（Jinja2 85 条）**：大量内部类以下划线开头（如 `_MemcachedClient`、`_IteratorToAsyncIterator`），而 `_CLASS_RE = ^[A-Z][a-zA-Z0-9]*$` 未允许前导下划线，导致内部类被报不规范，属于规则正则的误报；
- **危险调用（Flask 6 条 ERROR）**：`eval()`、`__import__()` 在 Flask `cli.py` 中用于动态加载应用对象与调试器补全，属受控使用；规则仅依据调用名匹配，未做数据流与常量传播，无法区分恶意输入与受控输入，因此作为 ERROR 提示需人工判断；
- **缺少文档字符串（Flask 89 条）**：规则遍历所有非下划线开头的函数（含内部嵌套函数与测试辅助），真实项目中大量内部函数不写 docstring 属正常，因此 INFO 级别噪音较多；
- **重复代码（Flask 4 条、Jinja2 3 条）**：基于函数体归一化指纹，`app_template_global` 与 `app_template_test` 等仅字符串常量不同（数字归一化、标识符归一化后相同）的函数会被识别为重复；它们语义相近但可能需要保持独立 API，应视为重构提示而非强制修改。

**（3）改进方向**

- 引入作用域与导入使用分析（识别重导出、`__all__`、TYPE_CHECKING），降低未用导入/变量误报；
- 增加 `# noqa` 风格的逐行抑制注释与配置文件（忽略路径/规则）；扩展命名规则允许前导下划线；
- 对安全规则引入简单常量传播与污点分析，区分受控 `eval` 与外部输入；
- 完整实现 SonarSource 认知复杂度规则，并支持函数级阈值覆盖。

### 6.6 测试结论

1. **功能正确性**：11 个单元测试全部通过，12 条规则在样例文件上共命中 25 条问题，设计的问题类型全部被检出；
2. **性能**：对 17–25 个文件、约 0.9 万–1.4 万行的真实项目，单次完整分析耗时约 0.26–0.59 秒，满足秒级扫描需求；
3. **报告输出**：控制台、JSON、HTML 三种报告均正常生成，HTML 报告自包含且可离线查看，问题分布图表与明细完整；
4. **误报特征**：提示级规则（文档字符串、命名、未用变量）在真实项目噪音较高，警告/错误级规则命中具备参考价值但需结合上下文确认，后续可通过作用域分析与抑制机制优化。

---

## 第七章 总结与展望

### 7.1 工作总结

本项目完成了一个基于 Python AST 的代码质量静态分析工具 `qwerty` 的设计与实现，取得了以下成果：

1. **核心框架**：实现 `QwertyAnalyzer` 与可插拔 `Rule` 规则引擎，支持阈值配置、异常隔离、精确到行列的问题定位；
2. **规则体系**：内置 12 条规则，覆盖圈复杂度、认知复杂度、过长函数、魔法数字、危险调用、未用导入、未用变量、命名规范、重复代码、参数过多、缺少文档字符串、宽泛异常捕获，覆盖复杂度、可维护性、可读性/风格、安全性、健壮性五个维度；
3. **度量算法**：实现 McCabe 圈复杂度与简化认知复杂度算法，并已验证在真实项目上给出合理排序；
4. **报告能力**：实现控制台、JSON、HTML 三种渲染器，HTML 报告自包含、可离线打开并带规则分布条形图与明细表；
5. **自动修复**：实现基于 `libcst` 的未使用导入移除，保持代码格式与注释不变；
6. **质量保障**：编写 11 个单元测试与综合样例文件，在 Flask、Jinja2、click、packaging 与自身源码上完成实测并分析误报/漏报。

### 7.2 不足与改进

- **作用域与跨文件分析不足**：目前规则基于单文件 AST，未构建符号表，无法处理重导出、跨文件重复、跨模块未用导入等场景；
- **误报抑制机制缺失**：尚无 `# noqa` 抑制注释、配置文件忽略路径/规则、项目级基线等功能；命名与未用变量规则对内部类、接口参数等存在误报；
- **安全规则深度有限**：仅做调用名模式匹配，缺少数据流与污点分析，难以区分受控动态调用与真实注入风险；
- **认知复杂度简化**：未完整实现 SonarSource 规范，结果仅作相对参考；
- **自动修复范围有限**：目前仅支持未使用导入，且未做重导出保护，可扩展至未使用变量、命名风格等安全改写；
- **规则配置能力有限**：阈值只能通过命令行设置，缺少配置文件、按规则单独开关与阈值覆盖。

### 7.3 展望

- **CI/CD 集成**：输出 SARIF 或 JUnit 格式报告，接入 GitHub Actions 等流水线，实现质量门禁与 PR 评论；
- **IDE 插件化**：封装为 LSP 诊断服务或 VS Code 插件，实现编辑时实时提示与快速修复；
- **更智能的规则**：引入作用域/数据流分析、跨文件重复检测与安全污点分析，降低误报、提升检出力；
- **报告增强**：提供趋势对比、按文件/目录的热力图与可交互筛选，支持增量分析与基线差异；
- **生态扩展**：支持更多语言前端或插件化规则包，形成可复用的规则市场。

---

## 参考文献

1. Python Software Foundation. *ast — Abstract Syntax Trees*. Python 3.11 Documentation. <https://docs.python.org/3/library/ast.html>
2. Instagram. *LibCST: A concrete syntax tree parser and serializer library for Python*. <https://libcst.readthedocs.io/>
3. McCabe, T. J. (1976). *A Complexity Measure*. IEEE Transactions on Software Engineering, SE-2(4), 308–320.
4. SonarSource. *Cognitive Complexity: A new way of measuring understandability*. White Paper.
5. Python Software Foundation. *PEP 8 – Style Guide for Python Code*. <https://peps.python.org/pep-0008/>
6. Pylint Documentation. <https://pylint.readthedocs.io/>
7. Flake8 Documentation. <https://flake8.pycqa.org/>
8. Bandit Documentation. <https://bandit.readthedocs.io/>

---

## 附录

### 附录 A：规则 ID 总表（12 条）

`complexity/cyclomatic`、`complexity/cognitive`、`maintainability/long-function`、`readability/magic-number`、`security/unsafe-calls`、`maintainability/unused-imports`、`maintainability/unused-variables`、`style/naming`、`maintainability/duplicate-code`、`maintainability/too-many-arguments`、`style/missing-docstring`、`robustness/bare-except`

### 附录 B：实验复现命令

```bash
# 进入仓库
cd qwerty-analyzer

# 运行全部单元测试（预期 11 OK）
python -m unittest discover -s tests -v

# 控制台报告
python -m qwerty.cli tests/fixtures/sample_bad.py

# JSON / HTML 报告
python -m qwerty.cli tests/fixtures/sample_bad.py -f json -o fixture.json
python -m qwerty.cli tests/fixtures/sample_bad.py -f html -o docs/reports/fixture_report.html

# 真实项目（以 Flask 为例，路径为该包安装目录）
python -m qwerty.cli "$(python -c 'import flask, os; print(os.path.dirname(flask.__file__))')" -f html -o docs/reports/flask_report.html

# 自动修复（可选，需先 pip install libcst）
python -m qwerty.cli target_dir --fix
```

### 附录 C：本文新增规则与提交记录

组员 huashi1213 在原有 9 条规则基础上新增 3 条规则并提交至 `main` 分支：

| 提交 | 说明 | 新增文件 |
|---|---|---|
| `68e5e87` | feat: 新增函数参数过多检测规则及对应测试 | `qwerty/rules/too_many_args.py` |
| `7648908` | feat: 新增缺失文档字符串检测规则及测试 | `qwerty/rules/missing_docstring.py` |
| `734e97d` | feat: 新增宽泛异常捕获检测规则及测试 | `qwerty/rules/bare_except.py` |

每次提交均同步完成 `qwerty/rules/__init__.py` 三处注册、`tests/fixtures/sample_bad.py` 样例追加、`tests/test_rules.py` 测试用例追加，并保证全部单元测试通过。

### 附录 D：示例报告文件

| 文件 | 说明 |
|---|---|
| `examples/report_sample.html` | 项目自带示例 HTML 报告 |
| `docs/reports/fixture_report.html` | 对 `tests/fixtures/sample_bad.py` 生成的 HTML 报告（25 条问题） |
| `docs/reports/flask_report.html` | 对 Flask 3.1.3 生成的 HTML 报告（24 个文件、251 条问题） |
