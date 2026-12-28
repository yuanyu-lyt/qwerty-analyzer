"""规则基类定义。

所有检测规则继承自 :class:`Rule`，通过实现 :meth:`check`
返回检测到的问题列表。规则之间彼此独立、可插拔。
"""

from __future__ import annotations

import ast
from typing import List

from ..models import Issue, Severity


class Rule:
    """检测规则抽象基类。

    子类需要设置 ``rule_id``、``name``、``description`` 与
    ``default_severity``，并实现 :meth:`check`。
    """

    rule_id: str = ""
    name: str = ""
    description: str = ""
    default_severity: Severity = Severity.WARNING

    def __init__(self, analyzer=None) -> None:
        """保存分析器引用，便于规则读取阈值等配置。"""
        self.analyzer = analyzer

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        """对一棵语法树执行检测，返回问题列表。"""
        raise NotImplementedError

    def make_issue(self, node: ast.AST, filename: str,
                   source_lines: List[str], message: str,
                   severity: Severity | None = None) -> Issue:
        """根据节点位置构造一条 Issue。"""
        from .. import ast_utils as au

        line = au.get_line(node)
        col = au.get_col(node)
        code = au.get_source_line(source_lines, line)
        return Issue(
            rule_id=self.rule_id,
            rule_name=self.name,
            severity=severity or self.default_severity,
            message=message,
            file=filename,
            line=line,
            column=col,
            code=code,
        )
