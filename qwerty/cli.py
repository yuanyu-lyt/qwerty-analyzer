"""命令行入口。

用法示例：
    python -m qwerty.cli path/to/project
    python -m qwerty.cli path/to/project -f html -o report.html
    python -m qwerty.cli path/to/project -f json -o report.json
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional

from .analyzer import QwertyAnalyzer
from .report import render_console, render_html, render_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qwerty",
        description="基于 Python AST 的代码质量静态分析工具",
    )
    parser.add_argument("path", help="要分析的文件或目录路径")
    parser.add_argument(
        "-f", "--format", choices=["console", "json", "html"],
        default="console", help="输出格式（默认 console）",
    )
    parser.add_argument("-o", "--output", help="输出文件路径（不指定则打印到标准输出）")
    parser.add_argument("--max-complexity", type=int, default=10,
                        help="圈复杂度阈值（默认 10）")
    parser.add_argument("--max-cognitive", type=int, default=15,
                        help="认知复杂度阈值（默认 15）")
    parser.add_argument("--max-statements", type=int, default=50,
                        help="过长函数语句数阈值（默认 50）")
    parser.add_argument("--no-recursive", action="store_true",
                        help="不递归扫描子目录")
    parser.add_argument("--fix", action="store_true",
                        help="使用 libcst 自动移除未使用的导入（需要安装 libcst）")
    return parser


def _write_output(text: str, output: Optional[str]) -> None:
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text + "\n")


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    if not os.path.exists(args.path):
        print(f"错误：路径不存在：{args.path}", file=sys.stderr)
        return 2

    analyzer = QwertyAnalyzer(
        max_complexity=args.max_complexity,
        max_cognitive=args.max_cognitive,
        max_statements=args.max_statements,
    )
    report = analyzer.analyze_path(args.path, recursive=not args.no_recursive)

    if args.format == "json":
        output = render_json(report)
    elif args.format == "html":
        output = render_html(report)
    else:
        output = render_console(report)

    _write_output(output, args.output)

    if args.fix:
        _run_fix(args.path)

    return 0


def _run_fix(path: str) -> None:
    try:
        from .fixer import fix_unused_imports
    except ImportError:
        print("提示：自动修复需要安装 libcst（pip install libcst）", file=sys.stderr)
        return
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            for fname in files:
                if fname.endswith(".py"):
                    fix_unused_imports(os.path.join(root, fname))
    else:
        fix_unused_imports(path)


if __name__ == "__main__":
    sys.exit(main())
