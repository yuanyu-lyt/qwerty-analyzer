"""数据模型定义。

本模块定义了分析工具运行过程中使用的核心数据结构：
严重级别（Severity）、单条问题（Issue）、文件报告（FileReport）
以及汇总报告（Report）。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class Severity(str, Enum):
    """问题严重级别。"""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class Issue:
    """单条检测问题。

    Attributes:
        rule_id: 规则唯一标识，例如 "complexity/cyclomatic"。
        rule_name: 规则中文名称。
        severity: 严重级别。
        message: 问题描述。
        file: 问题所在文件路径。
        line: 问题所在行号（1 起始）。
        column: 问题所在列号（0 起始）。
        code: 问题对应的源代码片段。
    """

    rule_id: str
    rule_name: str
    severity: Severity
    message: str
    file: str
    line: int
    column: int = 0
    code: str = ""

    def to_dict(self) -> Dict:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "severity": self.severity.value,
            "message": self.message,
            "file": self.file,
            "line": self.line,
            "column": self.column,
            "code": self.code,
        }


@dataclass
class RuleStats:
    """单条规则的统计结果。"""

    rule_id: str
    rule_name: str
    total: int = 0
    errors: int = 0
    warnings: int = 0
    infos: int = 0

    def add(self, severity: Severity) -> None:
        self.total += 1
        if severity is Severity.ERROR:
            self.errors += 1
        elif severity is Severity.WARNING:
            self.warnings += 1
        else:
            self.infos += 1


@dataclass
class Report:
    """一次完整分析的汇总报告。"""

    files: List[str] = field(default_factory=list)
    issues: List[Issue] = field(default_factory=list)
    scanned_file_count: int = 0
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0

    def add_issue(self, issue: Issue) -> None:
        self.issues.append(issue)
        if issue.severity is Severity.ERROR:
            self.error_count += 1
        elif issue.severity is Severity.WARNING:
            self.warning_count += 1
        else:
            self.info_count += 1

    @property
    def total_count(self) -> int:
        return len(self.issues)

    def rule_stats(self) -> List[RuleStats]:
        """按规则聚合统计信息。"""
        stats: Dict[str, RuleStats] = {}
        order: List[str] = []
        for issue in self.issues:
            if issue.rule_id not in stats:
                stats[issue.rule_id] = RuleStats(issue.rule_id, issue.rule_name)
                order.append(issue.rule_id)
            stats[issue.rule_id].add(issue.severity)
        return [stats[k] for k in order]
