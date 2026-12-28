"""AST 遍历与度量相关的工具函数。

封装了对 `ast` 模块的常用操作：节点遍历、函数收集、
圈复杂度（McCabe）与认知复杂度（Cognitive Complexity）的计算。
"""

from __future__ import annotations

import ast
from typing import Iterable, Iterator, Optional

_FUNC_TYPES = (ast.FunctionDef, ast.AsyncFunctionDef)


def iter_nodes(tree: ast.AST, node_type) -> Iterator[ast.AST]:
    """遍历语法树，产出指定类型的节点。"""
    for node in ast.walk(tree):
        if isinstance(node, node_type):
            yield node


def iter_functions(tree: ast.AST) -> Iterator[ast.AST]:
    """遍历语法树，产出所有函数/方法定义节点。"""
    yield from iter_nodes(tree, _FUNC_TYPES)


def get_line(node: ast.AST) -> int:
    """获取节点起始行号，缺省返回 0。"""
    return getattr(node, "lineno", 0)


def get_col(node: ast.AST) -> int:
    """获取节点起始列号，缺省返回 0。"""
    return getattr(node, "col_offset", 0)


def function_name(node: ast.AST) -> str:
    return getattr(node, "name", "<anonymous>")


def is_lambda(node: ast.AST) -> bool:
    return isinstance(node, ast.Lambda)


def cyclomatic_complexity(func_node: ast.AST) -> int:
    """计算单个函数/方法的圈复杂度（McCabe）。

    圈复杂度 = 1 + 决策点数量。决策点包括 if / for / while /
    except / if 表达式 / 推导式 / 布尔运算（and、or）等。
    """
    complexity = 1
    for node in ast.walk(func_node):
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While,
                             ast.IfExp, ast.ExceptHandler, ast.Match)):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += len(node.values) - 1
        elif isinstance(node, ast.comprehension):
            complexity += 1
    return complexity


def _is_elif(node: ast.If) -> bool:
    """判断一个 if 节点是否为 elif 分支（即嵌套在父 if 的 orelse 中的 if）。"""
    return (
        isinstance(node.orelse, list)
        and len(node.orelse) == 1
        and isinstance(node.orelse[0], ast.If)
    )


def cognitive_complexity(func_node: ast.AST) -> int:
    """计算单个函数/方法的认知复杂度（简化实现）。

    相比圈复杂度，认知复杂度对嵌套控制流施加额外惩罚，
    更能反映代码的"可读性负担"。规则要点：
    - if / for / while / except 等控制结构：+1 + 当前嵌套层级
    - 布尔运算（and / or）序列：每多一个操作数 +1
    - 推导式：视为控制结构
    """
    complexity = 0
    stack: list[tuple[ast.AST, int]] = [(func_node, 0)]

    while stack:
        node, level = stack.pop()

        if isinstance(node, (ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler)):
            complexity += 1 + level
            stack.extend((c, level + 1) for c in ast.iter_child_nodes(node))

        elif isinstance(node, ast.If):
            # elif 分支不计新决策点，也不加深嵌套
            complexity += 1 + level
            stack.extend((c, level + 1) for c in ast.iter_child_nodes(node))

        elif isinstance(node, ast.IfExp):
            complexity += 1 + level
            stack.extend((c, level + 1) for c in ast.iter_child_nodes(node))

        elif isinstance(node, ast.BoolOp):
            complexity += max(len(node.values) - 1, 0)
            stack.extend((c, level) for c in ast.iter_child_nodes(node))

        elif isinstance(node, ast.comprehension):
            complexity += 1 + level
            stack.extend((c, level + 1) for c in ast.iter_child_nodes(node))

        else:
            stack.extend((c, level) for c in ast.iter_child_nodes(node))

    return complexity


def read_source(path: str) -> Optional[list[str]]:
    """读取源码文件为行列表，失败返回 None。"""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read().splitlines()
    except OSError:
        return None


def get_source_line(lines: list[str], line_no: int) -> str:
    """按行号取源码行（去首尾空白），越界返回空串。"""
    if not lines or line_no < 1 or line_no > len(lines):
        return ""
    return lines[line_no - 1].strip()
