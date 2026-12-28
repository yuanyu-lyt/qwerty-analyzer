"""过长函数检测规则。"""

from __future__ import annotations

import ast
from typing import List

from .. import ast_utils as au
from ..models import Issue, Severity
from .base import Rule


class LongFunctionRule(Rule):
    """过长函数检测。"""

    rule_id = "maintainability/long-function"
    name = "过长函数"
    description = "检测函数体语句数量是否超过阈值，函数过长说明职责过多、难以维护。"
    default_severity = Severity.WARNING

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        threshold = self.analyzer.max_statements if self.analyzer else 50
        issues: List[Issue] = []
        for func in au.iter_functions(tree):
            n = len(func.body)
            if n > threshold:
                severity = Severity.ERROR if n > threshold * 2 else Severity.WARNING
                issues.append(self.make_issue(
                    func, filename, source_lines,
                    f"函数「{au.function_name(func)}」包含 {n} 条语句，"
                    f"超过阈值 {threshold}",
                    severity=severity,
                ))
        return issues
