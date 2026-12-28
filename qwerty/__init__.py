"""qwerty —— 基于 Python AST 的代码质量静态分析工具。

该工具使用 Python 标准库 `ast` 与 `libcst` 解析源码，
通过一组可插拔的检测规则分析代码质量与安全风险，
并输出 JSON / HTML / 控制台三种形式的分析报告。
"""

from .analyzer import QwertyAnalyzer
from .models import Issue, Report, Severity

__version__ = "1.0.0"

__all__ = ["QwertyAnalyzer", "Issue", "Report", "Severity", "__version__"]
