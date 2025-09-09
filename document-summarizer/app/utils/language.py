from __future__ import annotations

import re


def detect_language_heuristic(text: str) -> str:
    # Simple heuristic: detect Devanagari (Hindi), Tamil, else English fallback
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"
    return "en"


