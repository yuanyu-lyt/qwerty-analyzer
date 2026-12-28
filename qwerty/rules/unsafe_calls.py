"""危险调用检测规则（安全相关）。"""

from __future__ import annotations

import ast
from typing import List, Optional

from ..models import Issue, Severity
from .base import Rule


def _attr_path(node: ast.AST) -> Optional[str]:
    """解析形如 ``os.system`` / ``subprocess.run`` 的调用路径。"""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _attr_path(node.value)
        if base:
            return f"{base}.{node.attr}"
    return None


def _call_kwarg(call: ast.Call, name: str) -> Optional[ast.AST]:
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


class UnsafeCallsRule(Rule):
    """危险 / 不安全调用检测。

    识别常见的高风险调用：动态代码执行（eval/exec）、
    命令注入（os.system、subprocess 未安全使用）、
    不安全反序列化（pickle、yaml）等。
    """

    rule_id = "security/unsafe-calls"
    name = "危险调用"
    description = "检测 eval/exec、命令执行、不安全反序列化等高风险调用。"
    default_severity = Severity.ERROR

    _DYNAMIC_EXEC = {"eval", "exec", "compile", "__import__"}
    _COMMAND = {"os.system", "os.popen", "os.spawnl", "os.spawnlp",
                "os.spawnv", "os.spawnvp"}
    _SUBPROCESS = {"subprocess.call", "subprocess.run", "subprocess.Popen",
                   "subprocess.check_call", "subprocess.check_output"}
    _PICKLE = {"pickle.loads", "pickle.load"}

    def check(self, tree: ast.AST, filename: str,
              source_lines: List[str]) -> List[Issue]:
        issues: List[Issue] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            path = _attr_path(node.func)
            if path is None:
                continue

            if path in self._DYNAMIC_EXEC:
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    f"存在动态代码执行调用 {path}()，可能造成代码注入风险",
                    severity=Severity.ERROR,
                ))
            elif path in self._COMMAND:
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    f"存在 shell 命令调用 {path}()，可能造成命令注入风险",
                    severity=Severity.ERROR,
                ))
            elif path in self._SUBPROCESS:
                shell = _call_kwarg(node, "shell")
                if shell is not None and getattr(shell, "value", False) is True:
                    issues.append(self.make_issue(
                        node, filename, source_lines,
                        f"{path}() 使用了 shell=True，存在命令注入风险",
                        severity=Severity.ERROR,
                    ))
                else:
                    issues.append(self.make_issue(
                        node, filename, source_lines,
                        f"{path}() 建议使用参数列表形式调用以避免注入",
                        severity=Severity.WARNING,
                    ))
            elif path in self._PICKLE:
                issues.append(self.make_issue(
                    node, filename, source_lines,
                    f"使用 {path}() 反序列化不可信数据可能导致任意代码执行",
                    severity=Severity.WARNING,
                ))
            elif path == "yaml.load":
                loader = _call_kwarg(node, "Loader")
                if loader is None:
                    issues.append(self.make_issue(
                        node, filename, source_lines,
                        "yaml.load() 未指定 SafeLoader，存在反序列化风险",
                        severity=Severity.WARNING,
                    ))
        return issues
