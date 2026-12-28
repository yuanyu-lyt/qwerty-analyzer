"""命名规范检测规则。"""

from __future__ import annotations

import ast
import re
from typing import List

from .. import ast_utils as au
from ..models import Issue, Severity
from .base import Rule

_CLASS_RE = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
_FUNC_RE = re.compile(r"^[a-z_][a-z0-9_]*$")
_CONST_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


class NamingRule(Rule):
    """命名规范检测（遵循 PEP 8）。"""

    rule_id = "style/naming"
    name = "命名规范"
    description = "检测类名、函数名、变量名的命名是否符合 PEP 8 规范。"
    default_severity = Severity.INFO

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = node.name
                # 跳过魔术方法与 test_ 开头的测试函数
                if name.startswith("__") and name.endswith("__"):
                    continue
                if name.startswith("test_"):
                    continue
                if not _FUNC_RE.match(name):
                    issues.append(self.make_issue(
                        node, filename, source_lines,
                        f"函数名「{name}」不符合 snake_case 命名规范",
                        severity=Severity.INFO,
                    ))
            elif isinstance(node, ast.ClassDef):
                if not _CLASS_RE.match(node.name):
                    issues.append(self.make_issue(
                        node, filename, source_lines,
                        f"类名「{node.name}」不符合 CapWords 命名规范",
                        severity=Severity.INFO,
                    ))
        return issues
