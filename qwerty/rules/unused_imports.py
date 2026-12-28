"""未使用导入检测规则。"""

from __future__ import annotations

import ast
from typing import List

from ..models import Issue, Severity
from .base import Rule


class UnusedImportsRule(Rule):
    """未使用导入检测。"""

    rule_id = "maintainability/unused-imports"
    name = "未用导入"
    description = "检测被导入但从未被使用的模块或符号。"
    default_severity = Severity.WARNING

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        # 统计所有 Name 加载点
        used_names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used_names.add(node.id)

        issues: List[Issue] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name.split(".")[0]
                    if name == "*":
                        continue
                    if name not in used_names:
                        issues.append(self.make_issue(
                            node, filename, source_lines,
                            f"导入「{alias.name}」未被使用",
                            severity=Severity.WARNING,
                        ))
            elif isinstance(node, ast.ImportFrom):
                if node.module == "__future__":
                    continue
                for alias in node.names:
                    name = alias.asname or alias.name
                    if name == "*":
                        continue
                    if name not in used_names:
                        issues.append(self.make_issue(
                            node, filename, source_lines,
                            f"导入「{name}」未被使用",
                            severity=Severity.WARNING,
                        ))
        return issues
