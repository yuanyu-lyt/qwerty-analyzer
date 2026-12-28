"""核心分析器 QwertyAnalyzer。

负责加载规则、解析源码文件、调度规则执行并汇总报告。
"""

from __future__ import annotations

import ast
import os
from typing import List, Optional

from . import ast_utils as au
from .models import Issue, Report, Severity
from .rules import ALL_RULES
from .rules.base import Rule


class QwertyAnalyzer:
    """代码质量静态分析器。

    Attributes:
        rules: 启用的规则实例列表。
        max_line_length: 过长函数规则使用的语句数阈值。
        max_complexity: 圈复杂度阈值。
        max_cognitive: 认知复杂度阈值。
    """

    def __init__(
        self,
        rules: Optional[List[Rule]] = None,
        max_complexity: int = 10,
        max_cognitive: int = 15,
        max_statements: int = 50,
        max_magic_allowed: frozenset = frozenset(),
    ) -> None:
        self.rules: List[Rule] = rules if rules is not None else self._build_default_rules()
        self.max_complexity = max_complexity
        self.max_cognitive = max_cognitive
        self.max_statements = max_statements
        self.max_magic_allowed = max_magic_allowed

    def _build_default_rules(self) -> List[Rule]:
        """根据阈值构造默认规则实例。"""
        return [cls(self) for cls in ALL_RULES]

    def analyze_file(self, path: str) -> List[Issue]:
        """分析单个 Python 文件，返回问题列表。"""
        lines = au.read_source(path)
        if lines is None:
            return []

        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                source = fh.read()
            tree = ast.parse(source, filename=path)
        except (SyntaxError, ValueError, OSError):
            return []

        issues: List[Issue] = []
        for rule in self.rules:
            try:
                issues.extend(rule.check(tree, path, lines))
            except Exception:  # 单条规则异常不应中断整体分析
                continue
        return issues

    def analyze_path(self, path: str, recursive: bool = True) -> Report:
        """分析一个文件或目录，返回汇总报告。"""
        report = Report()
        targets: List[str] = []

        if os.path.isfile(path):
            targets = [path]
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if not d.startswith(".")
                           and d not in {"venv", ".venv", "node_modules",
                                         "__pycache__", "build", "dist"}]
                for fname in files:
                    if fname.endswith(".py"):
                        targets.append(os.path.join(root, fname))
                if not recursive:
                    break
        else:
            return report

        for file_path in targets:
            report.files.append(file_path)
            for issue in self.analyze_file(file_path):
                report.add_issue(issue)

        report.scanned_file_count = len(targets)
        return report
