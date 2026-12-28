"""控制台报告输出。"""

from __future__ import annotations

from ..models import Report, Severity

_SEV_COLOR = {
    Severity.ERROR: "\033[91m",
    Severity.WARNING: "\033[93m",
    Severity.INFO: "\033[94m",
}
_RESET = "\033[0m"


def render_console(report: Report) -> str:
    """将报告渲染为控制台文本。"""
    lines: list[str] = []
    bar = "=" * 64
    lines.append(bar)
    lines.append("qwerty 代码质量静态分析报告")
    lines.append(bar)
    lines.append(f"扫描文件数 : {report.scanned_file_count}")
    lines.append(f"问题总数   : {report.total_count}"
                 f"  (错误 {report.error_count} / 警告 {report.warning_count}"
                 f" / 提示 {report.info_count})")
    lines.append("")

    for stats in report.rule_stats():
        lines.append(f"  [{stats.rule_id:32s}] {stats.rule_name}  x{stats.total}")

    if not report.issues:
        lines.append("")
        lines.append("未发现问题，代码质量良好。")
        return "\n".join(lines)

    lines.append("")
    lines.append("-" * 64)
    for issue in report.issues:
        color = _SEV_COLOR.get(issue.severity, "")
        sev = issue.severity.value.upper()
        loc = f"{issue.file}:{issue.line}"
        lines.append(f"{color}[{sev}]{_RESET} {issue.rule_name} — "
                     f"{issue.message}")
        lines.append(f"        at {loc}")
    return "\n".join(lines)
