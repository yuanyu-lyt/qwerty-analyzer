"""JSON 报告输出。"""

from __future__ import annotations

import json

from ..models import Report


def render_json(report: Report, indent: int = 2) -> str:
    """将报告渲染为 JSON 字符串。"""
    data = {
        "scanned_files": report.scanned_file_count,
        "summary": {
            "total": report.total_count,
            "errors": report.error_count,
            "warnings": report.warning_count,
            "infos": report.info_count,
        },
        "rules": [
            {
                "rule_id": s.rule_id,
                "rule_name": s.rule_name,
                "total": s.total,
                "errors": s.errors,
                "warnings": s.warnings,
                "infos": s.infos,
            }
            for s in report.rule_stats()
        ],
        "issues": [i.to_dict() for i in report.issues],
    }
    return json.dumps(data, ensure_ascii=False, indent=indent)
