"""
utils/language_tool.py
Thin wrapper around the LanguageTool HTTP API (v2).

By default it tries the public LanguageTool API at
  https://api.languagetool.org/v2/check
You can point it at a local LanguageTool server instead:
  lt = LanguageToolChecker(server_url="http://localhost:8081/v2/check")

The public API has rate limits (20 req/min for anonymous).
Install a local server: https://dev.languagetool.org/http-server
"""

from __future__ import annotations

import json
from typing import Any
from urllib import request, error, parse


_PUBLIC_API = "https://api.languagetool.org/v2/check"


# ---------------------------------------------------------------------------
class LanguageToolChecker:
    """
    Wraps the LanguageTool HTTP API to detect grammar errors.

    Parameters
    ----------
    server_url : str
        Full URL to the LanguageTool /v2/check endpoint.
    language : str
        BCP-47 language code, e.g. "en-US", "en-GB", "de-DE".
    timeout : int
        HTTP request timeout in seconds.
    """

    def __init__(
        self,
        server_url: str = _PUBLIC_API,
        language: str = "en-US",
        timeout: int = 10,
    ):
        self._url = server_url
        self._language = language
        self._timeout = timeout

    # ------------------------------------------------------------------
    def check(self, text: str) -> list[dict[str, Any]]:
        """
        Send *text* to LanguageTool and return normalised error dicts.
        Returns an empty list if the server is unreachable.
        """
        payload = parse.urlencode(
            {"text": text, "language": self._language}
        ).encode()

        req = request.Request(
            self._url,
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

        try:
            with request.urlopen(req, timeout=self._timeout) as response:
                data = json.loads(response.read().decode())
        except (error.URLError, error.HTTPError, TimeoutError) as exc:
            # Server not available — skip silently
            print(f"[LanguageTool] Unavailable: {exc}")
            return []
        except Exception as exc:
            print(f"[LanguageTool] Unexpected error: {exc}")
            return []

        return self._parse(data)

    # ------------------------------------------------------------------
    @staticmethod
    def _parse(data: dict) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        for match in data.get("matches", []):
            rule = match.get("rule", {})
            errors.append(
                {
                    "source": "languagetool",
                    "rule_id": rule.get("id", ""),
                    "category": rule.get("category", {}).get("name", ""),
                    "message": match.get("message", ""),
                    "offset": match.get("offset"),
                    "length": match.get("length"),
                    "matched_text": match.get("context", {}).get("text", ""),
                    "suggestions": [
                        r["value"] for r in match.get("replacements", [])
                    ],
                }
            )
        return errors