"""未使用变量检测规则。"""

from __future__ import annotations

import ast
from typing import List

from .. import ast_utils as au
from ..models import Issue, Severity
from .base import Rule

_IGNORED = {"self", "cls"}


class UnusedVariablesRule(Rule):
    """未使用变量 / 参数检测。"""

    rule_id = "maintainability/unused-variables"
    name = "未用变量"
    description = "检测函数内被赋值但从未使用的局部变量，以及未被使用的参数。"
    default_severity = Severity.INFO

    @staticmethod
    def _collect_params(func: ast.AST) -> List[str]:
        args = func.args
        params: List[ast.arg] = list(args.posonlyargs) + list(args.args) + \
                                 list(args.kwonlyargs)
        if args.vararg:
            params.append(args.vararg)
        if args.kwarg:
            params.append(args.kwarg)
        return [a.arg for a in params]

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for func in au.iter_functions(tree):
            params = [p for p in self._collect_params(func) if p not in _IGNORED]

            stores = {}
            loads = {}
            for node in ast.walk(func):
                if not isinstance(node, ast.Name):
                    continue
                if isinstance(node.ctx, ast.Store):
                    stores.setdefault(node.id, []).append(node)
                elif isinstance(node.ctx, ast.Load):
                    loads[node.id] = loads.get(node.id, 0) + 1

            # 未使用参数
            for name in params:
                if name.startswith("_"):
                    continue
                if loads.get(name, 0) == 0:
                    arg_node = func
                    issues.append(self.make_issue(
                        arg_node, filename, source_lines,
                        f"函数「{au.function_name(func)}」的参数「{name}」未被使用",
                        severity=Severity.INFO,
                    ))

            # 未使用局部变量
            for name, nodes in stores.items():
                if name in params or name in _IGNORED or name.startswith("_"):
                    continue
                if loads.get(name, 0) == 0:
                    issues.append(self.make_issue(
                        nodes[0], filename, source_lines,
                        f"局部变量「{name}」被赋值但从未使用",
                        severity=Severity.INFO,
                    ))
        return issues
