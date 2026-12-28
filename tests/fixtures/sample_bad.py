"""用于测试的样例文件：故意包含多种代码质量问题。"""

import os
import sys
import json as unused_json


def badFunction(x):
    """命名不规范、含魔法数字与高圈复杂度的函数。"""
    if x > 100:
        y = x * 3.14159
    elif x > 50:
        y = x + 2
    else:
        y = x - 1
    for i in range(10):
        y += i
    while y < 1000:
        y = y * 1.5
    try:
        result = y / 0
    except ZeroDivisionError:
        result = 0
    return result


def process_command(cmd):
    """危险调用与未使用变量示例。"""
    unused_local = 42
    os.system(cmd)
    exec("print('hello')")
    return True


def duplicate_a(items):
    total = 0
    for it in items:
        total = total + it
    return total


def duplicate_b(items):
    total = 0
    for it in items:
        total = total + it
    return total


class badclass:
    def MethodName(self):
        return 1


def too_many_args_function(a, b, c, d, e, f):
    """参数过多的函数示例（6 个参数）。"""
    return a + b + c + d + e + f


def no_docstring_function(a, b):
    return a + b


class NoDocstringClass:
    def some_method(self):
        return 1


def risky_division(a, b):
    try:
        return a / b
    except:
        return None
