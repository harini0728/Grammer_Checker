# Grammar Checker

Detect basic grammar errors in English text using a **three-layer pipeline**:

| Layer | Module | Dependency |
|---|---|---|
| Rule-based regex | `rules/rule_engine.py` | none |
| NLP (POS + dependency) | `nlp/spacy_checker.py` | spaCy |
| External grammar API | `utils/language_tool.py` | LanguageTool HTTP API |

---

## Project Structure

```
grammar_checker/
├── main.py                  # CLI entry point
├── requirements.txt
├── checker/
│   ├── __init__.py
│   └── grammar_checker.py   # Orchestrator
├── nlp/
│   ├── __init__.py
│   └── spacy_checker.py     # spaCy-based checks
├── rules/
│   ├── __init__.py
│   └── rule_engine.py       # Regex rule bank
└── utils/
    ├── __init__.py
    └── language_tool.py     # LanguageTool API wrapper
```

---

## Installation

```bash
# 1. Clone / download the project
cd grammar_checker

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Download a spaCy English model
python -m spacy download en_core_web_sm
```

### LanguageTool (optional but recommended)

The checker works without LanguageTool, but you get more errors when it's available.

**Option A — use the free public API** (default, no setup needed, rate-limited to ~20 req/min).

**Option B — run a local server** (unlimited, faster):
```bash
# Java 8+ required
curl -L https://languagetool.org/download/LanguageTool-stable.zip -o lt.zip
unzip lt.zip
java -cp LanguageTool-*/languagetool-server.jar \
     org.languagetool.server.HTTPServer --port 8081 --allow-origin '*' &
```
Then point the checker at it:
```python
from utils.language_tool import LanguageToolChecker
lt = LanguageToolChecker(server_url="http://localhost:8081/v2/check")
```

---

## Usage

### CLI demo
```bash
python main.py
```

### Python API
```python
from checker.grammar_checker import GrammarChecker

gc = GrammarChecker()

# Single text
result = gc.check("She don't like apples.")
for err in result["errors"]:
    print(err["source"], "—", err["message"])
    print("  Suggestions:", err["suggestions"])

# Human-readable summary
print(gc.summary("He goed to school yesterday."))

# Batch
results = gc.check_batch(["I has a dream.", "Their is no spoon."])
```

### Add a custom rule
```python
from rules.rule_engine import GrammarRule
from checker.grammar_checker import GrammarChecker

gc = GrammarChecker()
gc.rule_engine.add_rule(GrammarRule(
    name="irregardless",
    pattern=r"\birregardless\b",
    message="'Irregardless' is non-standard. Use 'regardless'.",
    suggestions=["regardless"],
))
```

---

## Error Dict Schema

```python
{
    "source":       "rule" | "spacy" | "languagetool",
    "message":      str,           # human-readable description
    "offset":       int | None,    # char index in original text
    "length":       int | None,    # length of the offending span
    "matched_text": str,           # offending substring
    "suggestions":  list[str],     # possible corrections
    # rule-only:
    "rule_name":    str,
    # languagetool-only:
    "rule_id":      str,
    "category":     str,
}
```

---

## Roadmap (Phase 2 — ML models)

- [ ] Fine-tune a BERT / RoBERTa model on the [JFLEG](https://github.com/keisks/jfleg) or [CoNLL-2014](https://www.comp.nus.edu.sg/~nlp/conll14st.html) dataset
- [ ] GECToR-style sequence tagger for grammatical error correction
- [ ] Integrate Hugging Face `transformers` pipeline
- [ ] REST API with FastAPI

---

## Running Tests

```bash
pytest tests/ -v
```

---

## License
MIT