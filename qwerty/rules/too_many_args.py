"""函数参数过多检测规则。"""

from __future__ import annotations

import ast
from typing import List

from ..models import Issue, Severity
from .base import Rule


class TooManyArgumentsRule(Rule):
    """检测参数数量过多的函数/方法。

    参数过多会降低可读性和可维护性，通常建议使用
    配置对象、数据类或字典来封装相关参数。
    """

    rule_id = "maintainability/too-many-arguments"
    name = "参数过多"
    description = "检测参数数量超过阈值的函数，建议封装为配置对象。"
    default_severity = Severity.WARNING

    # 参数数量阈值（含 *args / **kwargs）
    MAX_ARGS = 5

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            total = self._count_args(node.args)
            if total > self.MAX_ARGS:
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    f"函数「{node.name}」有 {total} 个参数，超过阈值 "
                    f"{self.MAX_ARGS}，建议用配置对象或数据类封装",
                    severity=Severity.WARNING,
                ))
        return issues

    @staticmethod
    def _count_args(args: ast.arguments) -> int:
        total = len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
        if args.vararg is not None:
            total += 1
        if args.kwarg is not None:
            total += 1
        return total
