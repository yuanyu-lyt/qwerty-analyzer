"""宽泛异常捕获检测规则。"""

from __future__ import annotations

import ast
from typing import List

from ..models import Issue, Severity
from .base import Rule


class BareExceptRule(Rule):
    """检测过于宽泛的异常捕获（裸 except 或捕获 Exception）。"""

    rule_id = "robustness/bare-except"
    name = "宽泛异常捕获"
    description = "检测裸 except 与过宽的异常捕获，建议捕获具体异常。"
    default_severity = Severity.WARNING

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.ExceptHandler):
                continue
            if node.type is None:
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    "使用了裸 except，会吞掉包括 KeyboardInterrupt/SystemExit "
                    "在内的所有异常，建议捕获具体异常类型",
                    severity=Severity.WARNING,
                ))
            elif isinstance(node.type, ast.Name) and node.type.id == "Exception":
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    "捕获了过于宽泛的 Exception，建议细化到具体异常类型",
                    severity=Severity.WARNING,
                ))
        return issues
