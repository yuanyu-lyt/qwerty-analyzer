"""重复代码检测规则。"""

from __future__ import annotations

import ast
import hashlib
import re
from typing import Dict, List

from .. import ast_utils as au
from ..models import Issue, Severity
from .base import Rule


def _normalize(code: str) -> str:
    """将标识符与数字归一化，消除变量名差异对相似度的影响。"""
    code = re.sub(r"[A-Za-z_]\w*", "X", code)
    code = re.sub(r"\b\d+(\.\d+)?\b", "N", code)
    return code


def _fingerprint(func: ast.AST) -> str:
    try:
        body_code = ast.unparse(func.body)
    except Exception:
        return ""
    norm = _normalize(body_code)
    return hashlib.md5(norm.encode("utf-8")).hexdigest()


class DuplicateCodeRule(Rule):
    """重复代码检测。"""

    rule_id = "maintainability/duplicate-code"
    name = "重复代码"
    description = "通过函数体指纹比对，检测语义相同的重复函数实现。"
    default_severity = Severity.WARNING

    _MIN_STATEMENTS = 3

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        groups: Dict[str, List[ast.AST]] = {}
        for func in au.iter_functions(tree):
            if len(func.body) < self._MIN_STATEMENTS:
                continue
            fp = _fingerprint(func)
            if fp:
                groups.setdefault(fp, []).append(func)

        issues: List[Issue] = []
        for funcs in groups.values():
            if len(funcs) < 2:
                continue
            first = funcs[0]
            names = [au.function_name(f) for f in funcs]
            for dup in funcs[1:]:
                issues.append(self.make_issue(
                    dup, filename, source_lines,
                    f"函数「{au.function_name(dup)}」与「{au.function_name(first)}」"
                    f"代码重复（重复组：{', '.join(names)}）",
                    severity=Severity.WARNING,
                ))
        return issues
