"""基于 libcst 的自动修复模块（可选）。

利用 libcst 的「保留格式」语法树能力，在尽量不破坏代码
原始排版与注释的前提下移除未使用的导入语句。
"""

from __future__ import annotations

import ast as pyast
from typing import Tuple

import libcst as cst


def _collect_used_names(source: str) -> set:
    tree = pyast.parse(source)
    used = set()
    for node in pyast.walk(tree):
        if isinstance(node, pyast.Name) and isinstance(node.ctx, pyast.Load):
            used.add(node.id)
    return used


class _RemoveUnusedImports(cst.CSTTransformer):
    def __init__(self, used: set):
        self.used = used
        self.removed = 0

    def leave_Import(self, original_node, updated_node):
        all_unused = all(
            (a.evaluated_name or "").split(".")[0] not in self.used
            for a in updated_node.names
        )
        if all_unused:
            self.removed += 1
            return cst.RemoveFromParent()
        return updated_node

    def leave_ImportFrom(self, original_node, updated_node):
        if isinstance(updated_node.names, cst.ImportStar):
            return updated_node
        all_unused = all(
            (a.evaluated_alias or "") not in self.used
            for a in updated_node.names
        )
        if all_unused:
            self.removed += 1
            return cst.RemoveFromParent()
        return updated_node


def fix_unused_imports(path: str) -> Tuple[int, str]:
    """移除文件中未使用的导入，返回 (移除条数, 新源码)。"""
    with open(path, "r", encoding="utf-8") as fh:
        source = fh.read()

    used = _collect_used_names(source)
    module = cst.parse_module(source)
    transformer = _RemoveUnusedImports(used)
    new_module = module.visit(transformer)

    new_source = new_module.code
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new_source)
    return transformer.removed, new_source
