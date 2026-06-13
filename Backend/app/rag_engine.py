from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ARABIC_DIACRITICS_RE = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670\u06D6-\u06ED]")
TATWEEL_RE = re.compile(r"\u0640")
NON_WORD_RE = re.compile(r"[^\w\s]")
MULTISPACE_RE = re.compile(r"\s+")


ARABIC_CHAR_MAP = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ى": "ي",
        "ؤ": "و",
        "ئ": "ي",
        "ة": "ه",
    }
)


COMMON_STOPWORDS = {
    "ايه", "اي", "هو", "هي", "في", "فين", "من", "على", "عن", "هل", "لو", "او", "ولا", "مع", "الى",
    "ازاي", "ممكن", "عايز", "عاوزه", "عاوز", "اعرف", "ما", "ماذا", "متى", "كام", "كل", "ده", "دي",
}


class RAGEngine:
    def __init__(self, data_path: str):
        self.data_path = Path(data_path)
        self.docs: List[Dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=False)
        self.matrix = None
        self._load_data()

    @staticmethod
    def normalize_text(text: str) -> str:
        if not text:
            return ""
        text = unicodedata.normalize("NFKC", text)
        text = text.translate(ARABIC_CHAR_MAP)
        text = ARABIC_DIACRITICS_RE.sub(" ", text)
        text = TATWEEL_RE.sub("", text)
        text = NON_WORD_RE.sub(" ", text)
        text = MULTISPACE_RE.sub(" ", text).strip().lower()
        return text

    def _build_document_text(self, doc: Dict[str, Any]) -> str:
        pieces = []
        canonical = doc.get("canonical_question", "")
        if canonical:
            pieces.append(canonical)
        alt_qs = doc.get("alternate_questions", []) or []
        if alt_qs:
            pieces.append(" ".join(alt_qs))
        answer = doc.get("answer", "")
        if answer:
            pieces.append(answer)
        intent = doc.get("intent", "")
        if intent:
            pieces.append(intent.replace("_", " "))
        variation = doc.get("variation_group", "")
        if variation:
            pieces.append(variation.replace("_", " "))
        return "\n".join(pieces)

    def _load_data(self) -> None:
        if not self.data_path.exists():
            raise FileNotFoundError(f"Data file not found: {self.data_path}")

        with self.data_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                raw_doc = json.loads(line)
                raw_doc["_search_text"] = self._build_document_text(raw_doc)
                raw_doc["_normalized_search_text"] = self.normalize_text(raw_doc["_search_text"])
                self.docs.append(raw_doc)

        texts = [doc["_normalized_search_text"] for doc in self.docs]
        self.matrix = self.vectorizer.fit_transform(texts)

    def _keyword_overlap_score(self, query: str, doc_text: str) -> float:
        query_tokens = [t for t in query.split() if t and t not in COMMON_STOPWORDS]
        doc_tokens = [t for t in doc_text.split() if t]
        if not query_tokens or not doc_tokens:
            return 0.0
        q_counter = Counter(query_tokens)
        d_counter = Counter(doc_tokens)
        overlap = sum(min(q_counter[token], d_counter[token]) for token in q_counter)
        return overlap / max(1, len(query_tokens))

    def retrieve(self, question: str, top_k: int = 3) -> List[Dict[str, Any]]:
        normalized_q = self.normalize_text(question)
        if not normalized_q:
            return []

        q_vec = self.vectorizer.transform([normalized_q])
        sim_scores = cosine_similarity(q_vec, self.matrix)[0]

        scored: List[Dict[str, Any]] = []
        for idx, doc in enumerate(self.docs):
            keyword_score = self._keyword_overlap_score(normalized_q, doc["_normalized_search_text"])
            starts_bonus = 0.08 if normalized_q in self.normalize_text(doc.get("canonical_question", "")) else 0.0
            alt_bonus = 0.05 if any(normalized_q in self.normalize_text(q) for q in doc.get("alternate_questions", []) or []) else 0.0
            final_score = float(sim_scores[idx]) * 0.72 + keyword_score * 0.23 + starts_bonus + alt_bonus
            final_score = min(final_score, 1.0)
            scored.append(
                {
                    "doc": doc,
                    "score": final_score,
                    "vector_score": float(sim_scores[idx]),
                    "keyword_score": keyword_score,
                }
            )

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[: max(1, min(top_k, 5))]

    @staticmethod
    def compact_sources(retrieved: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        sources = []
        for item in retrieved:
            doc = item["doc"]
            sources.append(
                {
                    "intent": doc.get("intent"),
                    "variation_group": doc.get("variation_group"),
                    "canonical_question": doc.get("canonical_question"),
                    "score": round(item["score"], 4),
                }
            )
        return sources
