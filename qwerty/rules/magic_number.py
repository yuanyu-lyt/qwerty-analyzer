"""魔法数字检测规则。"""

from __future__ import annotations

import ast
from typing import List, Set

from ..models import Issue, Severity
from .base import Rule


class MagicNumberRule(Rule):
    """魔法数字检测。

    魔法数字指代码中直接出现的、缺少语义解释的字面量数字，
    应提取为具名常量以提高可读性。
    """

    rule_id = "readability/magic-number"
    name = "魔法数字"
    description = "检测代码中的魔法数字（除常见常数 0/1/-1 等外）。"
    default_severity = Severity.INFO

    # 常见可接受的字面量
    _DEFAULT_ALLOWED: Set = {0, 1, -1, 2, 0.0, 1.0, 0.5, 100.0}

    def _collect_named_constants(self, tree: ast.AST) -> Set:
        """收集被赋给全大写名称的常量值，视为已命名常量。"""
        allowed: Set = set(self._DEFAULT_ALLOWED)
        for node in ast.walk(tree):
            targets = None
            value = None
            if isinstance(node, ast.Assign):
                targets, value = node.targets, node.value
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                targets, value = [node.target], node.value
            if targets is None:
                continue
            for target in targets:
                if isinstance(target, ast.Name) and target.id.isupper():
                    try:
                        allowed.add(ast.literal_eval(value))
                    except (ValueError, TypeError):
                        continue
        return allowed

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        allowed = self._collect_named_constants(tree)
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant):
                continue
            if not isinstance(node.value, (int, float)) or isinstance(node.value, bool):
                continue
            # 跳过字符串字面量、元组等，仅关注数字
            if node.value in allowed:
                continue
            issues.append(self.make_issue(
                node, filename, source_lines,
                f"疑似魔法数字 {node.value!r}，建议提取为具名常量",
            ))
        return issues
