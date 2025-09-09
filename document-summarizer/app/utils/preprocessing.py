from __future__ import annotations

import re


MAX_TEXT_LENGTH = 50000


EMOJI_PATTERN = re.compile(
    r"[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\u2600-\u26FF\u2700-\u27BF]",
    flags=re.UNICODE,
)


def strip_emojis(text: str) -> str:
    return EMOJI_PATTERN.sub("", text)


def remove_urls(text: str) -> str:
    return re.sub(r"https?://\S+", "", text)


def normalize_bullets(text: str) -> str:
    # Convert bullet markers to periods for better sentence splitting
    text = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\u25CF\u25A0\-\u2027\u25AA\u25AB\u25C9\u25CB]+\s*", ". ", text)
    text = re.sub(r"[\u2705\u270A\u2714\u2713\u2611\u2612]+\s*", ". ", text)
    text = text.replace("✔️", ". ").replace("💼", ". ")
    return text


def clean_text(text: str) -> str:
    text = text.replace("\r", " ").replace("\t", " ")
    text = strip_emojis(text)
    text = remove_urls(text)
    text = normalize_bullets(text)
    # Normalize colon bullets like "Title : -" or "Heading:"
    text = re.sub(r"\s*:\s*[-–—]?\s*", ": ", text)
    # collapse multiple punctuation and spaces
    text = re.sub(r"\s*([.!?])\s*", r"\1 ", text)
    text = re.sub(r"([.!?]){2,}", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_sentences_simple(text: str) -> list[str]:
    # Split on sentence enders and newlines after normalization
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    sentences = [p.strip() for p in parts if p and len(p.strip()) > 1]
    return sentences


def clamp_text_length(text: str, max_len: int = MAX_TEXT_LENGTH) -> str:
    text = clean_text(text)
    return text[:max_len]


