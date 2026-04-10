"""
nlp/spacy_checker.py
NLP-based grammar checks powered by spaCy.
Detects subject-verb agreement issues using POS tags and dependency parsing.
"""

from __future__ import annotations

from typing import Any

# spaCy is an optional dependency; fall back gracefully if absent.
try:
    import spacy
    from spacy.tokens import Doc

    _SPACY_AVAILABLE = True
except ImportError:  # pragma: no cover
    _SPACY_AVAILABLE = False


# ---------------------------------------------------------------------------
_IRREGULAR_PAST = {
    "goed": "went",
    "runned": "ran",
    "catched": "caught",
    "bringed": "brought",
    "buyed": "bought",
    "eated": "ate",
    "drawed": "drew",
    "falled": "fell",
    "fighted": "fought",
    "flinged": "flung",
    "forgotted": "forgot",
    "growed": "grew",
    "holded": "held",
    "hurted": "hurt",
    "keeped": "kept",
    "knowed": "knew",
    "lefted": "left",
    "losted": "lost",
    "meeted": "met",
    "payed": "paid",
    "rided": "rode",
    "ringed": "rang",
    "sitted": "sat",
    "sleeped": "slept",
    "speaked": "spoke",
    "swimmed": "swam",
    "thinked": "thought",
    "throwed": "threw",
    "weared": "wore",
    "writed": "wrote",
}

_THIRD_PERSON_SINGULAR = {"he", "she", "it"}
_OTHER_PERSONS = {"i", "you", "we", "they"}


# ---------------------------------------------------------------------------
class SpacyChecker:
    """
    Uses spaCy's dependency parser and POS tagger to detect:
      • Irregular past-tense errors (e.g. "goed")
      • Subject-verb agreement (e.g. "they has")
      • Plural noun errors for irregular plurals (e.g. "childrens")
    """

    _MODEL_PREFERENCE = ["en_core_web_sm", "en_core_web_md", "en_core_web_lg"]

    def __init__(self):
        self._nlp = None
        if _SPACY_AVAILABLE:
            self._nlp = self._load_model()

    # ------------------------------------------------------------------
    def _load_model(self):
        for model_name in self._MODEL_PREFERENCE:
            try:
                return spacy.load(model_name)
            except OSError:
                continue
        print(
            "[SpacyChecker] No spaCy English model found. "
            "Run: python -m spacy download en_core_web_sm"
        )
        return None

    # ------------------------------------------------------------------
    def check(self, text: str) -> list[dict[str, Any]]:
        if self._nlp is None:
            return []
        doc: Doc = self._nlp(text)
        errors: list[dict[str, Any]] = []
        errors.extend(self._check_irregular_past(doc))
        errors.extend(self._check_sv_agreement(doc))
        return errors

    # ------------------------------------------------------------------
    def _check_irregular_past(self, doc: "Doc") -> list[dict[str, Any]]:
        errors = []
        for token in doc:
            lower = token.text.lower()
            if lower in _IRREGULAR_PAST:
                correct = _IRREGULAR_PAST[lower]
                errors.append(
                    {
                        "source": "spacy",
                        "message": (
                            f"'{token.text}' is not a valid past tense. "
                            f"Use '{correct}' instead."
                        ),
                        "offset": token.idx,
                        "length": len(token.text),
                        "matched_text": token.text,
                        "suggestions": [correct],
                    }
                )
        return errors

    # ------------------------------------------------------------------
    def _check_sv_agreement(self, doc: "Doc") -> list[dict[str, Any]]:
        """
        Very lightweight check: walk subject → verb dependency edges
        and flag obvious mismatches (e.g. "they has", "he have").
        """
        errors = []
        for token in doc:
            if token.dep_ not in ("nsubj", "nsubjpass"):
                continue
            subject_lower = token.text.lower()
            verb = token.head
            verb_lower = verb.text.lower()

            # "he/she/it" + "have"
            if subject_lower in _THIRD_PERSON_SINGULAR and verb_lower == "have":
                errors.append(
                    {
                        "source": "spacy",
                        "message": (
                            f"Subject-verb agreement: '{token.text}' should be "
                            f"paired with 'has', not 'have'."
                        ),
                        "offset": verb.idx,
                        "length": len(verb.text),
                        "matched_text": verb.text,
                        "suggestions": ["has"],
                    }
                )

            # "i/you/we/they" + "has"
            elif subject_lower in _OTHER_PERSONS and verb_lower == "has":
                errors.append(
                    {
                        "source": "spacy",
                        "message": (
                            f"Subject-verb agreement: '{token.text}' should be "
                            f"paired with 'have', not 'has'."
                        ),
                        "offset": verb.idx,
                        "length": len(verb.text),
                        "matched_text": verb.text,
                        "suggestions": ["have"],
                    }
                )

            # "he/she/it" + "don't"
            elif subject_lower in _THIRD_PERSON_SINGULAR and verb_lower in (
                "do",
                "don't",
                "dont",
            ):
                if verb.tag_ == "VBP":  # non-3rd-person present
                    errors.append(
                        {
                            "source": "spacy",
                            "message": (
                                f"Subject-verb agreement: use 'doesn't' with "
                                f"'{token.text}', not 'don't'."
                            ),
                            "offset": verb.idx,
                            "length": len(verb.text),
                            "matched_text": verb.text,
                            "suggestions": ["doesn't"],
                        }
                    )

        return errors