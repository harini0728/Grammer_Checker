"""
rules/rule_engine.py
Custom rule-based grammar checker using regex patterns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class GrammarRule:
    name: str
    pattern: str
    message: str
    suggestions: list[str] = field(default_factory=list)
    flags: int = re.IGNORECASE


# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------
RULES: list[GrammarRule] = [
    # Subject-verb agreement
    GrammarRule(
        name="sv_dont",
        pattern=r"\b(he|she|it)\s+don't\b",
        message="Use 'doesn't' with third-person singular subjects (he/she/it).",
        suggestions=["doesn't"],
    ),
    GrammarRule(
        name="sv_doesnt",
        pattern=r"\b(i|you|we|they)\s+doesn't\b",
        message="Use 'don't' with I/you/we/they.",
        suggestions=["don't"],
    ),
    GrammarRule(
        name="sv_has",
        pattern=r"\b(i|you|we|they)\s+has\b",
        message="Use 'have' with I/you/we/they.",
        suggestions=["have"],
    ),
    GrammarRule(
        name="sv_have",
        pattern=r"\b(he|she|it)\s+have\b",
        message="Use 'has' with third-person singular subjects.",
        suggestions=["has"],
    ),
    GrammarRule(
        name="sv_loves_i",
        pattern=r"\bi\s+loves\b",
        message="Use 'love' with first-person singular (I).",
        suggestions=["love"],
    ),
    # Irregular verb errors
    GrammarRule(
        name="irr_goed",
        pattern=r"\bgoed\b",
        message="'Goed' is not a word. Use 'went' (past tense of 'go').",
        suggestions=["went"],
    ),
    GrammarRule(
        name="irr_catched",
        pattern=r"\bcatched\b",
        message="'Catched' is not a word. Use 'caught'.",
        suggestions=["caught"],
    ),
    GrammarRule(
        name="irr_runned",
        pattern=r"\brunned\b",
        message="'Runned' is not a word. Use 'ran'.",
        suggestions=["ran"],
    ),
    GrammarRule(
        name="irr_bringed",
        pattern=r"\bbringed\b",
        message="'Bringed' is not a word. Use 'brought'.",
        suggestions=["brought"],
    ),
    GrammarRule(
        name="irr_buyed",
        pattern=r"\bbuyed\b",
        message="'Buyed' is not a word. Use 'bought'.",
        suggestions=["bought"],
    ),
    # Noun pluralisation
    GrammarRule(
        name="plural_childrens",
        pattern=r"\bchildrens\b",
        message="'Childrens' is incorrect. 'Children' is already plural.",
        suggestions=["children"],
    ),
    GrammarRule(
        name="plural_mens",
        pattern=r"\bmens\b",
        message="'Mens' is incorrect. 'Men' is already plural.",
        suggestions=["men"],
    ),
    GrammarRule(
        name="plural_womens",
        pattern=r"\bwomens\b",
        message="'Womens' is incorrect. 'Women' is already plural.",
        suggestions=["women"],
    ),
    # There / Their / They're
    GrammarRule(
        name="there_their",
        pattern=r"\btheir\s+(is|are|was|were)\b",
        message="Use 'there' (not 'their') to indicate existence or location.",
        suggestions=["there"],
    ),
    GrammarRule(
        name="there_theyre",
        pattern=r"\btheir\s+(going|coming|doing|running|playing)\b",
        message="Consider 'they're' (they are) instead of 'their'.",
        suggestions=["they're"],
    ),
    # Double negatives
    GrammarRule(
        name="double_neg",
        pattern=r"\b(don't|doesn't|didn't|won't|can't|couldn't)\s+\w*\s*(nothing|nobody|nowhere|never|no one)\b",
        message="Avoid double negatives. Use 'anything', 'anyone', 'anywhere', or 'ever'.",
        suggestions=["anything", "anyone", "anywhere", "ever"],
    ),
    # Article errors
    GrammarRule(
        name="article_a_vowel",
        pattern=r"\ba\s+([aeiouAEIOU]\w+)",
        message="Use 'an' before words starting with a vowel sound.",
        suggestions=["an"],
    ),
    GrammarRule(
        name="article_an_consonant",
        pattern=r"\ban\s+([^aeiouAEIOU\s]\w+)",
        message="Use 'a' before words starting with a consonant sound.",
        suggestions=["a"],
    ),
    # Redundant phrases
    GrammarRule(
        name="redundant_reason_why",
        pattern=r"\bthe\s+reason\s+why\s+is\s+because\b",
        message="'The reason why is because' is redundant. Use 'The reason is that'.",
        suggestions=["The reason is that"],
    ),
    GrammarRule(
        name="redundant_very_unique",
        pattern=r"\bvery\s+unique\b",
        message="'Unique' means one-of-a-kind; it cannot be qualified. Drop 'very'.",
        suggestions=["unique"],
    ),
    # Add inside RULES list:

GrammarRule(
    name="we_was",
    pattern=r"\bwe\s+was\b",
    message="Use 'were' with 'we', not 'was'.",
    suggestions=["we were"],
),
GrammarRule(
    name="everyone_have",
    pattern=r"\beveryone\s+have\b",
    message="Use 'has' or 'had' with 'everyone'.",
    suggestions=["everyone has", "everyone had"],
),
GrammarRule(
    name="didnt_knew",
    pattern=r"\bdidn['']t\s+knew\b",
    message="Use 'didn't know', not 'didn't knew'.",
    suggestions=["didn't know"],
),
GrammarRule(
    name="to_stays",
    pattern=r"\bto\s+stays\b",
    message="Use base verb after 'to'. Use 'to stay'.",
    suggestions=["to stay"],
),
GrammarRule(
    name="at_the_end",
    pattern=r"\bat\s+the\s+end\b",
    message="Use 'in the end' as a fixed phrase.",
    suggestions=["In the end"],
),
]


# ---------------------------------------------------------------------------
class RuleEngine:
    """Apply regex-based grammar rules to a text string."""

    def __init__(self, rules: list[GrammarRule] | None = None):
        self._rules = rules or RULES
        # Pre-compile patterns
        self._compiled = [
            (r, re.compile(r.pattern, r.flags)) for r in self._rules
        ]

    # ------------------------------------------------------------------
    def check(self, text: str) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        for rule, pattern in self._compiled:
            for match in pattern.finditer(text):
                errors.append(
                    {
                        "source": "rule",
                        "rule_name": rule.name,
                        "message": rule.message,
                        "offset": match.start(),
                        "length": match.end() - match.start(),
                        "matched_text": match.group(),
                        "suggestions": rule.suggestions,
                    }
                )
        return errors

    # ------------------------------------------------------------------
    def add_rule(self, rule: GrammarRule) -> None:
        """Dynamically add a custom rule."""
        self._rules.append(rule)
        self._compiled.append((rule, re.compile(rule.pattern, rule.flags)))