"""HTML 可视化报告输出。

生成自包含的单文件 HTML 报告，内嵌 CSS 与 SVG 图表，
无需任何外部资源即可离线打开。
"""

from __future__ import annotations

import html
from typing import List

from ..models import Report, Severity

_SEV_LABEL = {
    Severity.ERROR: ("error", "错误"),
    Severity.WARNING: ("warning", "警告"),
    Severity.INFO: ("info", "提示"),
}

_CSS = """
:root { --error:#e5484d; --warning:#f5a623; --info:#3b82f6;
        --bg:#f6f7f9; --card:#ffffff; --text:#1f2329; --muted:#8a919c;
        --border:#e6e8eb; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
       background: var(--bg); color: var(--text); padding: 32px; line-height: 1.6; }
.wrap { max-width: 960px; margin: 0 auto; }
h1 { font-size: 22px; font-weight: 600; margin-bottom: 4px; }
.sub { color: var(--muted); font-size: 13px; margin-bottom: 24px; }
.cards { display: flex; gap: 16px; margin-bottom: 28px; flex-wrap: wrap; }
.card { background: var(--card); border: 1px solid var(--border);
        border-radius: 12px; padding: 16px 22px; min-width: 150px; }
.card .num { font-size: 30px; font-weight: 700; }
.card .label { font-size: 12px; color: var(--muted); }
.card.error .num { color: var(--error); }
.card.warning .num { color: var(--warning); }
.card.info .num { color: var(--info); }
section { background: var(--card); border: 1px solid var(--border);
          border-radius: 12px; padding: 22px; margin-bottom: 24px; }
section h2 { font-size: 16px; font-weight: 600; margin-bottom: 16px; }
.bar-row { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }
.bar-name { width: 180px; font-size: 13px; flex-shrink: 0; }
.bar-track { flex: 1; height: 18px; background: #f0f1f3; border-radius: 6px;
             overflow: hidden; }
.bar-fill { height: 100%; border-radius: 6px; }
.bar-count { width: 40px; text-align: right; font-size: 12px; color: var(--muted); }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border);
         vertical-align: top; }
th { color: var(--muted); font-weight: 500; font-size: 12px; }
.badge { display: inline-block; padding: 1px 8px; border-radius: 20px;
         font-size: 11px; color: #fff; }
.badge.error { background: var(--error); }
.badge.warning { background: var(--warning); }
.badge.info { background: var(--info); }
code.snip { font-family: "SF Mono", Consolas, monospace; font-size: 12px;
            background: #f4f5f7; padding: 1px 6px; border-radius: 4px;
            color: #444; }
.mono { font-family: "SF Mono", Consolas, monospace; font-size: 12px; }
"""


def _sev_badge(sev: Severity) -> str:
    cls, label = _SEV_LABEL[sev]
    return f'<span class="badge {cls}">{label}</span>'


def _render_bar_chart(stats) -> str:
    max_total = max((s.total for s in stats), default=1)
    rows = []
    for s in stats:
        width = round(s.total / max_total * 100) if max_total else 0
        color = "#e5484d" if s.errors else ("#f5a623" if s.warnings else "#3b82f6")
        rows.append(
            f'<div class="bar-row">'
            f'<div class="bar-name">{html.escape(s.rule_name)}</div>'
            f'<div class="bar-track"><div class="bar-fill" '
            f'style="width:{width}%;background:{color};"></div></div>'
            f'<div class="bar-count">{s.total}</div>'
            f'</div>'
        )
    return "\n".join(rows)


def _render_issues(report: Report) -> str:
    if not report.issues:
        return '<p style="color:var(--muted)">未发现问题，代码质量良好。</p>'
    rows = []
    for i in report.issues:
        loc = f"{i.file}:{i.line}"
        snip = html.escape(i.code) if i.code else ""
        rows.append(
            "<tr>"
            f"<td>{_sev_badge(i.severity)}</td>"
            f"<td>{html.escape(i.rule_name)}</td>"
            f"<td class='mono'>{html.escape(loc)}</td>"
            f"<td>{html.escape(i.message)}</td>"
            f"<td><code class='snip'>{snip}</code></td>"
            "</tr>"
        )
    return "\n".join(rows)


def render_html(report: Report) -> str:
    """渲染完整 HTML 报告。"""
    stats = report.rule_stats()
    bar_chart = _render_bar_chart(stats)
    issues_html = _render_issues(report)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>qwerty 代码质量分析报告</title>
<style>{_CSS}</style>
</head>
<body>
<div class="wrap">
  <h1>qwerty 代码质量分析报告</h1>
  <div class="sub">基于 Python AST 的静态分析 · 扫描 {report.scanned_file_count} 个文件</div>

  <div class="cards">
    <div class="card"><div class="num">{report.total_count}</div><div class="label">问题总数</div></div>
    <div class="card error"><div class="num">{report.error_count}</div><div class="label">错误</div></div>
    <div class="card warning"><div class="num">{report.warning_count}</div><div class="label">警告</div></div>
    <div class="card info"><div class="num">{report.info_count}</div><div class="label">提示</div></div>
  </div>

  <section>
    <h2>各规则问题分布</h2>
    {bar_chart}
  </section>

  <section>
    <h2>问题明细</h2>
    <table>
      <thead><tr><th>级别</th><th>规则</th><th>位置</th><th>说明</th><th>代码</th></tr></thead>
      <tbody>{issues_html}</tbody>
    </table>
  </section>
</div>
</body>
</html>"""
