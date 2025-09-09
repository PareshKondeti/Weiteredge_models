from __future__ import annotations

import math
from typing import List, Dict, Any, Tuple

import nltk
import re
from app.utils.preprocessing import clean_text, split_sentences_simple
import os
import json
import requests
import os
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None
 



class Summarizer:
    def __init__(self):
        self._ensure_nltk()

    def _ensure_nltk(self) -> None:
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')

    def health_status(self) -> Dict[str, Any]:
        return {
            "summarization_loaded": True,
            "mode": "openrouter+extractive",
        }

    def prepare_text_for_summarization(self, text: str, language: str) -> Tuple[str, Dict[str, Any]]:
        meta: Dict[str, Any] = {"translated": False, "source_language": language}
        pre = clean_text(text)
        return pre, meta

    def _score_sentences(self, text: str) -> List[Tuple[str, float]]:
        # TextRank-like scoring implemented without scipy/networkx
        sentences = split_sentences_simple(text)
        if not sentences:
            return []
        n = len(sentences)
        tokenized = [set(w.lower() for w in re.findall(r"[A-Za-z]+", s)) for s in sentences]
        # Build similarity matrix
        sim = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                a, b = tokenized[i], tokenized[j]
                if not a or not b:
                    continue
                jacc = len(a & b) / float(len(a | b))
                if jacc > 0:
                    sim[i][j] = jacc
                    sim[j][i] = jacc
        # Normalize rows
        row_sums = [sum(sim[i]) for i in range(n)]
        # Power iteration
        scores = [1.0] * n
        d = 0.85
        for _ in range(25):
            new_scores = [(1 - d)] * n
            for i in range(n):
                for j in range(n):
                    if row_sums[j] > 0:
                        new_scores[i] += d * (sim[j][i] / row_sums[j]) * scores[j]
            scores = new_scores
        scored = list(zip(sentences, scores))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored

    def _target_tokens(self, length: str) -> Tuple[int, int]:
        if length == 'short':
            return 30, 80
        if length == 'long':
            return 180, 300
        return 120, 180

    def extractive_summary(self, text: str, length: str = 'medium') -> List[str]:
        scored = self._score_sentences(text)
        if not scored:
            return []
        min_toks, max_toks = self._target_tokens(length)
        # take top N by rank, then order by original appearance to form coherent paragraph
        top_sentences = [s for s, _ in scored[: min(12, len(scored))]]
        # map to index
        sentence_list = split_sentences_simple(text)
        index_map = {s: i for i, s in enumerate(sentence_list)}
        ordered = sorted(top_sentences, key=lambda s: index_map.get(s, 10**9))
        # trim to target token budget
        selected: List[str] = []
        total_tokens = 0
        for s in ordered:
            n = len(s.split())
            if total_tokens + n > max_toks:
                continue
            selected.append(s)
            total_tokens += n
            if total_tokens >= min_toks:
                break
        if not selected and scored:
            selected = [scored[0][0]]
        return selected

    def abstractive_summary(self, text: str, length: str = 'medium', model: str = 'openai/gpt-4o') -> str:
        # Use openai-python SDK with OpenRouter for abstractive summarization
        if model == 'google/gemini-2.5-flash-image-preview:free':
            model_id = 'google/gemini-2.5-flash-image-preview:free'
            print("[Summarizer] Using Google Gemini 2.5 Flash Image Preview via OpenRouter for abstractive summarization.")
        elif model == 'google/gemini-2.0-flash-exp:free':
            model_id = 'google/gemini-2.0-flash-exp:free'
            print("[Summarizer] Using Google Gemini 2.0 Flash Exp via OpenRouter for abstractive summarization.")
        elif model == 'tngtech/deepseek-r1t2-chimera:free':
            model_id = 'tngtech/deepseek-r1t2-chimera:free'
            print("[Summarizer] Using DeepSeek R1T2 Chimera via OpenRouter for abstractive summarization.")
        elif model == 'meta-llama/llama-4-maverick:free':
            model_id = 'meta-llama/llama-4-maverick:free'
            print("[Summarizer] Using Meta Llama 4 Maverick via OpenRouter for abstractive summarization.")
        elif model == 'meta-llama/llama-4-scout:free':
            model_id = 'meta-llama/llama-4-scout:free'
            print("[Summarizer] Using Meta Llama 4 Scout via OpenRouter for abstractive summarization.")
        else:
            model_id = 'openai/gpt-4o'
            print("[Summarizer] Using OpenAI GPT-4o via OpenRouter for abstractive summarization.")
        return self._openai_sdk_summarize(text, model_id)

    def _openai_sdk_summarize(self, text: str, model_id: str = 'openai/gpt-4o') -> str:
        # Get max_tokens from environment variable or default to 3500
        try:
            max_tokens = int(os.getenv("OPENROUTER_MAX_TOKENS", "3500"))
        except Exception:
            max_tokens = 3500
        # Preprocess: join lines, remove bullets, make a paragraph
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        lines = [re.sub(r'^[\-•\*\d\.]*\s*[:.\-]?\s*', '', l) for l in lines]
        merged = []
        buffer = ''
        for l in lines:
            if len(l) < 40 or l.endswith(':'):
                buffer += l.rstrip(':') + ' '
            else:
                merged.append(buffer + l)
                buffer = ''
        if buffer:
            merged.append(buffer.strip())
        paragraph = ' '.join(merged)
        paragraph = re.sub(r'\s*([.,!?;:])\s*', r'\1 ', paragraph)
        paragraph = re.sub(r'\s+', ' ', paragraph).strip()
        # Truncate for safety
        words = paragraph.split()
        if len(words) > 800:
            paragraph = ' '.join(words[:800])
        if len(paragraph) > 4000:
            paragraph = paragraph[:4000]
        # Guiding prompt
        prompt = f"Summarize the following document in 2-3 sentences:\n{paragraph}"
        if OpenAI is None:
            print("[Summarizer] openai-python SDK is not installed. Falling back to extractive summary.")
            sents = self.extractive_summary(text)
            para = " ".join(s for s in sents)
            para = re.sub(r"\s*\.\s*\.", ".", para)
            para = re.sub(r"\s+([.,!?])", r"\1", para)
            return para.strip()
        try:
            api_key = os.getenv("OPENROUTER_API_KEY")
            if not api_key:
                raise RuntimeError("OPENROUTER_API_KEY not set")
            client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=api_key,
            )
            completion = client.chat.completions.create(
                model=model_id,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"[Summarizer] OpenAI SDK (OpenRouter) failed: {e}")
            # Fallback: extractive summary
            sents = self.extractive_summary(text)
            para = " ".join(s for s in sents)
            para = re.sub(r"\s*\.\s*\.", ".", para)
            para = re.sub(r"\s+([.,!?])", r"\1", para)
            return para.strip()

    def _chunk_text(self, text: str, chunk_size: int = 800) -> List[str]:
        # Hugging Face bart-large-cnn has a max input of ~1024 tokens, so we use ~800 words for safety
        sentences = nltk.sent_tokenize(text)
        chunks: List[str] = []
        current: List[str] = []
        current_len = 0
        for s in sentences:
            n = len(s.split())
            # If adding this sentence would exceed the chunk size, start a new chunk
            if current_len + n > chunk_size and current:
                chunks.append(" ".join(current))
                current = []
                current_len = 0
            # If a single sentence is too long, truncate it
            if n > chunk_size:
                s = " ".join(s.split()[:chunk_size])
                n = chunk_size
            current.append(s)
            current_len += n
        if current:
            chunks.append(" ".join(current))
        return chunks or [text]

    def to_key_points(self, data: List[str] | str, max_points: int = 10) -> List[str]:
        if isinstance(data, list):
            return data[:max_points]
        sentences = nltk.sent_tokenize(data)
        return sentences[:max_points]

    # ...existing code...


