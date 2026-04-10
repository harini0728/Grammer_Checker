"""
checker/grammar_checker.py
Core grammar checker — orchestrates rule-based and NLP-based detection.
"""

from __future__ import annotations

from typing import Any

from nlp.spacy_checker import SpacyChecker
from rules.rule_engine import RuleEngine
from utils.language_tool import LanguageToolChecker


class GrammarChecker:
    """
    Main grammar checker that combines:
      1. Custom rule-based detection (RuleEngine)
      2. spaCy NLP-based detection (SpacyChecker)
      3. LanguageTool API-based detection (LanguageToolChecker)
    """

    def __init__(self, use_language_tool: bool = True, use_spacy: bool = True):
        self.rule_engine = RuleEngine()
        self.spacy_checker = SpacyChecker() if use_spacy else None
        self.lt_checker = LanguageToolChecker() if use_language_tool else None

    # ------------------------------------------------------------------
    def check(self, text: str) -> dict[str, Any]:
        """
        Run all enabled checkers on *text* and return a unified report.

        Returns
        -------
        {
            "text":   str,
            "errors": [
                {
                    "source":      "rule" | "spacy" | "languagetool",
                    "message":     str,
                    "offset":      int | None,
                    "length":      int | None,
                    "suggestions": list[str],
                }
            ],
        }
        """
        if not text or not text.strip():
            return {"text": text, "errors": []}

        errors: list[dict[str, Any]] = []

        # 1. Custom rules (always active, no external dependency)
        errors.extend(self.rule_engine.check(text))

        # 2. spaCy NLP checks
        if self.spacy_checker:
            errors.extend(self.spacy_checker.check(text))

        # 3. LanguageTool (may be unavailable if server is not running)
        if self.lt_checker:
            errors.extend(self.lt_checker.check(text))

        # Deduplicate by (message, offset) pairs
        seen: set[tuple] = set()
        unique_errors: list[dict[str, Any]] = []
        for err in errors:
            key = (err["message"], err.get("offset"))
            if key not in seen:
                seen.add(key)
                unique_errors.append(err)

        # ── Scoring ────────────────────────────────────────────────────
        score_data = self._calculate_score(text, unique_errors)

        return {
            "text":   text,
            "errors": unique_errors,
            "score":  score_data,
        }

    # ------------------------------------------------------------------
    def _calculate_score(self, text: str, errors: list[dict]) -> dict[str, Any]:
        """
        Calculate an accurate grammar score based on:
        - Number of errors vs total words
        - Error severity (grammar > style > spelling)
        - Sentence count and error density
        """
        import re

        words     = [w for w in text.split() if w.strip()]
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        word_count     = max(len(words), 1)
        sentence_count = max(len(sentences), 1)

        # Weight each error by severity
        severity_weights = {
            "rule":         1.5,   # custom rule hits — high confidence
            "spacy":        1.3,   # NLP structural errors
            "languagetool": 1.0,   # broad API — some false positives
        }

        weighted_error_total = 0.0
        categories = {"grammar": 0, "style": 0, "spelling": 0, "other": 0}

        for err in errors:
            source  = err.get("source", "rule")
            weight  = severity_weights.get(source, 1.0)
            weighted_error_total += weight

            # Categorise
            msg = err.get("message", "").lower()
            rule_name = err.get("rule_name", "").lower()
            if any(k in msg for k in ["agreement", "verb", "tense", "plural",
                                       "article", "preposition", "double neg",
                                       "subject", "use 'were'", "use 'have'",
                                       "use 'has'", "didn't know", "irregular"]):
                categories["grammar"] += 1
            elif any(k in msg for k in ["style", "unique", "redundant", "clarity"]):
                categories["style"] += 1
            elif any(k in msg for k in ["spell", "spelling"]):
                categories["spelling"] += 1
            else:
                categories["grammar"] += 1   # default unknown → grammar

        # Error density = weighted errors per word
        error_density = weighted_error_total / word_count

        # Penalty per sentence (avg errors per sentence)
        errors_per_sentence = len(errors) / sentence_count

        # Base score starts at 100
        # Deduct based on density (scaled aggressively for accuracy)
        density_penalty    = min(error_density * 120, 70)   # max -70 from density
        sentence_penalty   = min(errors_per_sentence * 15, 25)  # max -25 from sentence rate
        score = 100 - density_penalty - sentence_penalty
        score = max(0, min(100, round(score)))

        # Label
        if score >= 85:
            label = "Excellent"
        elif score >= 70:
            label = "Good"
        elif score >= 50:
            label = "Needs Work"
        elif score >= 30:
            label = "Poor"
        else:
            label = "Very Poor"

        return {
            "score":            score,
            "label":            label,
            "word_count":       word_count,
            "sentence_count":   sentence_count,
            "error_count":      len(errors),
            "errors_per_sentence": round(errors_per_sentence, 2),
            "categories":       categories,
        }

    # ------------------------------------------------------------------
    def check_batch(self, texts: list[str]) -> list[dict[str, Any]]:
        """Run *check* on a list of texts."""
        return [self.check(t) for t in texts]

    # ------------------------------------------------------------------
    def summary(self, text: str) -> str:
        """Return a human-readable summary of errors found in *text*."""
        result = self.check(text)
        errors = result["errors"]
        if not errors:
            return "✅ No grammar errors detected."
        lines = [f"❌ {len(errors)} error(s) found:"]
        for i, err in enumerate(errors, 1):
            suggestions = (
                f"  💡 Suggestions: {', '.join(err['suggestions'][:3])}"
                if err.get("suggestions")
                else ""
            )
            lines.append(f"  {i}. [{err['source']}] {err['message']}{suggestions}")
        return "\n".join(lines)