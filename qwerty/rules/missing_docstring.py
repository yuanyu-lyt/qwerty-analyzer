"""缺失文档字符串检测规则。"""

from __future__ import annotations

import ast
from typing import List

from ..models import Issue, Severity
from .base import Rule


class MissingDocstringRule(Rule):
    """检测公共函数/类是否缺少文档字符串（docstring）。"""

    rule_id = "style/missing-docstring"
    name = "缺少文档字符串"
    description = "检测公共函数、方法、类是否缺失 docstring。"
    default_severity = Severity.INFO

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                     ast.ClassDef)):
                continue
            name = getattr(node, "name", "")
            if name.startswith("_"):  # 跳过私有成员与魔术方法
                continue
            if not ast.get_docstring(node):
                kind = "类" if isinstance(node, ast.ClassDef) else "函数"
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    f"{kind}「{name}」缺少文档字符串，建议说明功能与参数",
                    severity=Severity.INFO,
                ))
        return issues
