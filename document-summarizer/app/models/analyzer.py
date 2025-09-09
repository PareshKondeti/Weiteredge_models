from __future__ import annotations

from typing import Dict, Any, List

import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
import re
from collections import Counter


class Analyzer:
    def __init__(self):
        self._ensure_nltk()
        self._vader = SentimentIntensityAnalyzer()
        # spaCy disabled to avoid torch dependency on Windows. Using heuristics for NER.

    def _ensure_nltk(self) -> None:
        try:
            nltk.data.find('sentiment/vader_lexicon.zip')
        except LookupError:
            nltk.download('vader_lexicon')

    def health_status(self) -> Dict[str, Any]:
        return {"sentiment_ready": True, "spacy_model": None}

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        scores = self._vader.polarity_scores(text)
        compound = scores.get("compound", 0.0)
        label = "positive" if compound > 0.05 else ("negative" if compound < -0.05 else "neutral")
        return {"label": label, "confidence": abs(compound)}

    def extract_keywords(self, text: str) -> Any:
        # Lightweight keyword extraction without external corpora
        lowered = text.lower()
        tokens = re.findall(r"[a-zA-Z][a-zA-Z\-]+", lowered)
        stopwords = {
            'the','and','is','in','to','of','for','on','with','as','by','an','a','be','are','was','were','it','that',
            'from','this','at','or','we','you','your','our','their','they','he','she','his','her','its','not','but',
            'have','has','had','will','would','can','could','should','may','might','about','into','than','then',
            'also','which','these','those','over','under','between','within','out','up','down','more','most','such',
            'using','used','use','based','per','each','any','all','both','other','new','same','include','including'
        }
        filtered = [t for t in tokens if len(t) > 2 and t not in stopwords]
        counts = Counter(filtered)
        return [w for w, _ in counts.most_common(20)]

    def extract_entities(self, text: str) -> Dict[str, Any]:
        # Heuristic NER: crude patterns for PERSON/ORG/LOC
        entities: Dict[str, List[str]] = {"PERSON": [], "ORG": [], "GPE": []}
        # PERSON: sequences of two or more capitalized words
        for match in re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b", text):
            if match not in entities["PERSON"]:
                entities["PERSON"].append(match)
        # ORG: words ending with Inc, LLC, Ltd, Corp, University, Institute, Labs
        for match in re.findall(r"\b([A-Z][A-Za-z& ]+(?:Inc\.|LLC|Ltd\.|Corp\.|University|Institute|Labs))\b", text):
            if match not in entities["ORG"]:
                entities["ORG"].append(match)
        # GPE: simple country/city words
        for match in re.findall(r"\b(India|USA|United States|UK|China|Europe|Delhi|Mumbai|Chennai|London|Paris)\b", text):
            if match not in entities["GPE"]:
                entities["GPE"].append(match)
        # Remove empty lists
        return {k: v for k, v in entities.items() if v}

    def classify_topic(self, text: str) -> str:
        # Lightweight heuristic fallback for topic classification
        lowered = text.lower()
        if any(k in lowered for k in ["finance", "market", "revenue", "stock", "profit"]):
            return "finance"
        if any(k in lowered for k in ["health", "clinical", "medical", "disease", "vaccine"]):
            return "health"
        if any(k in lowered for k in ["ai", "machine learning", "software", "computer", "technology"]):
            return "technology"
        if any(k in lowered for k in ["law", "court", "legal", "regulation"]):
            return "legal"
        return "general"


