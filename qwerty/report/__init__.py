"""报告输出模块。"""

from .console_report import render_console
from .json_report import render_json
from .html_report import render_html

__all__ = ["render_console", "render_json", "render_html"]
