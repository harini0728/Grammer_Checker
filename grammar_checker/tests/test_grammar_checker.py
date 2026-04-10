"""
tests/test_grammar_checker.py
Unit tests for all three checker layers.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from rules.rule_engine import RuleEngine, GrammarRule
from checker.grammar_checker import GrammarChecker


# ---------------------------------------------------------------------------
# RuleEngine tests
# ---------------------------------------------------------------------------
class TestRuleEngine:
    def setup_method(self):
        self.engine = RuleEngine()

    def _messages(self, text):
        return [e["message"] for e in self.engine.check(text)]

    def test_dont_third_person(self):
        errors = self.engine.check("She don't like apples.")
        assert any("doesn't" in e["message"] for e in errors)

    def test_goed(self):
        errors = self.engine.check("He goed to school.")
        assert any("went" in e["message"] for e in errors)

    def test_childrens(self):
        errors = self.engine.check("The childrens are playing.")
        assert any("Children" in e["message"] or "children" in e["message"] for e in errors)

    def test_their_is(self):
        errors = self.engine.check("Their is a problem.")
        assert any("there" in e["message"] for e in errors)

    def test_a_before_vowel(self):
        errors = self.engine.check("She is a engineer.")
        assert any("an" in e["message"] for e in errors)

    def test_very_unique(self):
        errors = self.engine.check("This is very unique.")
        assert any("Unique" in e["message"] or "unique" in e["message"] for e in errors)

    def test_no_false_positive(self):
        errors = self.engine.check("She doesn't like apples.")
        assert errors == []

    def test_add_custom_rule(self):
        self.engine.add_rule(GrammarRule(
            name="test_rule",
            pattern=r"\birregardless\b",
            message="Use 'regardless'.",
            suggestions=["regardless"],
        ))
        errors = self.engine.check("Irregardless of the outcome.")
        assert any("regardless" in e["message"] for e in errors)


# ---------------------------------------------------------------------------
# GrammarChecker integration tests (rule layer only — no external deps)
# ---------------------------------------------------------------------------
class TestGrammarChecker:
    def setup_method(self):
        # Disable spaCy and LanguageTool for unit tests
        self.checker = GrammarChecker(use_language_tool=False, use_spacy=False)

    def test_check_returns_dict(self):
        result = self.checker.check("I has a dream.")
        assert "text" in result
        assert "errors" in result

    def test_empty_text(self):
        result = self.checker.check("")
        assert result["errors"] == []

    def test_summary_no_errors(self):
        msg = self.checker.summary("She doesn't like apples.")
        assert "No grammar errors" in msg

    def test_summary_with_errors(self):
        msg = self.checker.summary("She don't like apples.")
        assert "error" in msg.lower()

    def test_batch(self):
        texts = ["He goed.", "She is fine."]
        results = self.checker.check_batch(texts)
        assert len(results) == 2

    def test_deduplication(self):
        # Same text shouldn't produce duplicate errors for same offset
        result = self.checker.check("She don't go. She don't run.")
        offsets = [(e["message"], e.get("offset")) for e in result["errors"]]
        assert len(offsets) == len(set(offsets))