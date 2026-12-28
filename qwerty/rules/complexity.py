"""复杂度相关规则：圈复杂度与认知复杂度。"""

from __future__ import annotations

import ast
from typing import List

from .. import ast_utils as au
from ..models import Issue, Severity
from .base import Rule


class CyclomaticComplexityRule(Rule):
    """圈复杂度（McCabe）检测。"""

    rule_id = "complexity/cyclomatic"
    name = "圈复杂度"
    description = "检测函数/方法的圈复杂度是否超过阈值，圈复杂度越高越难测试与维护。"
    default_severity = Severity.WARNING

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        threshold = self.analyzer.max_complexity if self.analyzer else 10
        issues: List[Issue] = []
        for func in au.iter_functions(tree):
            cc = au.cyclomatic_complexity(func)
            if cc > threshold:
                severity = Severity.ERROR if cc > threshold * 2 else Severity.WARNING
                issues.append(self.make_issue(
                    func, filename, source_lines,
                    f"函数「{au.function_name(func)}」圈复杂度为 {cc}，"
                    f"超过阈值 {threshold}",
                    severity=severity,
                ))
        return issues


class CognitiveComplexityRule(Rule):
    """认知复杂度检测。"""

    rule_id = "complexity/cognitive"
    name = "认知复杂度"
    description = "检测函数/方法的认知复杂度，反映代码的可读性负担，嵌套控制流会被额外加权。"
    default_severity = Severity.WARNING

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        threshold = self.analyzer.max_cognitive if self.analyzer else 15
        issues: List[Issue] = []
        for func in au.iter_functions(tree):
            cc = au.cognitive_complexity(func)
            if cc > threshold:
                severity = Severity.ERROR if cc > threshold * 2 else Severity.WARNING
                issues.append(self.make_issue(
                    func, filename, source_lines,
                    f"函数「{au.function_name(func)}」认知复杂度为 {cc}，"
                    f"超过阈值 {threshold}",
                    severity=severity,
                ))
        return issues
