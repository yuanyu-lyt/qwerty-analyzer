"""检测规则集合。

汇总并导出全部内置规则，供分析器统一注册与执行。
"""

from .base import Rule
from .complexity import CyclomaticComplexityRule, CognitiveComplexityRule
from .duplicate import DuplicateCodeRule
from .long_function import LongFunctionRule
from .magic_number import MagicNumberRule
from .naming import NamingRule
from .unsafe_calls import UnsafeCallsRule
from .unused_imports import UnusedImportsRule
from .unused_variables import UnusedVariablesRule
from .too_many_args import TooManyArgumentsRule
from .missing_docstring import MissingDocstringRule
from .bare_except import BareExceptRule

ALL_RULES: list[type[Rule]] = [
    CyclomaticComplexityRule,
    CognitiveComplexityRule,
    LongFunctionRule,
    MagicNumberRule,
    UnsafeCallsRule,
    UnusedImportsRule,
    UnusedVariablesRule,
    NamingRule,
    DuplicateCodeRule,
    TooManyArgumentsRule,
    MissingDocstringRule,
    BareExceptRule,
]

__all__ = [
    "Rule",
    "ALL_RULES",
    "CyclomaticComplexityRule",
    "CognitiveComplexityRule",
    "LongFunctionRule",
    "MagicNumberRule",
    "UnsafeCallsRule",
    "UnusedImportsRule",
    "UnusedVariablesRule",
    "NamingRule",
    "DuplicateCodeRule",
    "TooManyArgumentsRule",
    "MissingDocstringRule",
    "BareExceptRule",
]
