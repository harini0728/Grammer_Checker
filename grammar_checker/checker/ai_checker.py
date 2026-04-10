"""
checker/ai_checker.py
AI-powered grammar checker using a strict rule-based system prompt.
Calls the Anthropic / OpenAI API with your custom grammar prompt.
"""

import os
import json
import re
import requests

SYSTEM_PROMPT = """You are a strict, rule-based grammar checking system.

TASK:
- Identify and correct all grammar, spelling, punctuation, and sentence structure errors.
- Preserve the original meaning exactly.
- Apply only necessary corrections (no unnecessary rewriting).

CORE RULES:
1. Do NOT add new information.
2. Do NOT remove or change meaning.
3. Do NOT rewrite the full sentence unless it is completely incorrect.
4. Prefer minimal edits over major changes.
5. Maintain original tone (formal/informal).
6. Keep sentence structure as close as possible.

ERROR TYPES TO DETECT:
- Grammar (subject-verb agreement)
- Tense (past, present, future consistency)
- Article (a, an, the)
- Preposition (in, on, at, etc.)
- Punctuation (capitalization, commas, periods)
- Spelling
- Structure (word order, clause errors)

SPECIAL RULES:
- Capitalize the first word of every sentence.
- Capitalize proper nouns when applicable.
- Do not change words that are already correct.
- If multiple corrections are possible, choose the simplest and most common form.
- Do not enforce stylistic improvements unless they are grammatical errors.
- Leave correct sentences unchanged.

EDGE CASE HANDLING:
- If the sentence is incomplete or unclear, correct only obvious errors.
- If input contains slang or informal language, correct only if grammatically incorrect.
- If multiple sentences are given, process each sentence separately.

OUTPUT FORMAT (STRICT — DO NOT CHANGE):
Return only valid JSON like this:

{
  "original": "<original text>",
  "corrected": "<corrected text>",
  "errors": [
    { "type": "Grammar", "original": "dont", "corrected": "doesn't" },
    { "type": "Punctuation", "original": "she", "corrected": "She" }
  ]
}

If no errors, return:
{
  "original": "<original text>",
  "corrected": "<original text>",
  "errors": []
}
"""


class AIChecker:
    """
    Sends text to an LLM using the strict grammar system prompt.
    Falls back gracefully if API key is missing.
    """

    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.model   = model

    def check(self, text: str) -> list[dict]:
        if not self.api_key:
            return []
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type":  "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system",  "content": SYSTEM_PROMPT},
                        {"role": "user",    "content": text},
                    ],
                    "temperature": 0,
                },
                timeout=15,
            )
            content = response.json()["choices"][0]["message"]["content"]
            data    = json.loads(content)
            return self._parse(data, text)
        except Exception as e:
            print(f"[AIChecker] Error: {e}")
            return []

    def _parse(self, data: dict, original: str) -> list[dict]:
        errors = []
        for err in data.get("errors", []):
            errors.append({
                "source":      "ai",
                "message":     f"{err.get('type','')}: '{err.get('original','')}' → '{err.get('corrected','')}'",
                "matched_text": err.get("original", ""),
                "suggestions": [err.get("corrected", "")],
                "offset":      original.find(err.get("original", "")),
                "length":      len(err.get("original", "")),
            })
        return errors