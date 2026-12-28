"""规则单元测试。"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qwerty.analyzer import QwertyAnalyzer  # noqa: E402

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "fixtures", "sample_bad.py")


class RuleTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = QwertyAnalyzer()
        cls.issues = cls.analyzer.analyze_file(FIXTURE)
        cls.by_rule = {}
        for issue in cls.issues:
            cls.by_rule.setdefault(issue.rule_id, []).append(issue)

    def assert_rule_found(self, rule_id):
        self.assertIn(rule_id, self.by_rule,
                      f"规则 {rule_id} 未产生任何问题")


class TestComplexity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = QwertyAnalyzer(max_complexity=3, max_cognitive=3)
        cls.issues = cls.analyzer.analyze_file(FIXTURE)
        cls.rule_ids = {i.rule_id for i in cls.issues}

    def test_cyclomatic(self):
        self.assertIn("complexity/cyclomatic", self.rule_ids)

    def test_cognitive(self):
        self.assertIn("complexity/cognitive", self.rule_ids)


class TestMagicNumber(RuleTestBase):
    def test_magic_number(self):
        self.assert_rule_found("readability/magic-number")


class TestUnsafeCalls(RuleTestBase):
    def test_unsafe_calls(self):
        self.assert_rule_found("security/unsafe-calls")


class TestUnusedImports(RuleTestBase):
    def test_unused_imports(self):
        self.assert_rule_found("maintainability/unused-imports")


class TestUnusedVariables(RuleTestBase):
    def test_unused_variables(self):
        self.assert_rule_found("maintainability/unused-variables")


class TestNaming(RuleTestBase):
    def test_naming(self):
        self.assert_rule_found("style/naming")


class TestDuplicateCode(RuleTestBase):
    def test_duplicate_code(self):
        self.assert_rule_found("maintainability/duplicate-code")


class TestTooManyArguments(RuleTestBase):
    def test_too_many_arguments(self):
        self.assert_rule_found("maintainability/too-many-arguments")


class TestMissingDocstring(RuleTestBase):
    def test_missing_docstring(self):
        self.assert_rule_found("style/missing-docstring")


class TestBareExcept(RuleTestBase):
    def test_bare_except(self):
        self.assert_rule_found("robustness/bare-except")


if __name__ == "__main__":
    unittest.main()
