"""Local extractive copilot with an optional OpenAI-compatible LLM."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from scio import store

TOKEN = re.compile(r"[a-z0-9]+")


def _vectorizer(docs: list[dict]) -> tuple[TfidfVectorizer, object]:
    corpus = [f"{doc['title']} {doc['text']}" for doc in docs]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1)
    matrix = vectorizer.fit_transform(corpus)
    return vectorizer, matrix


def retrieve(question: str, k: int = 4) -> list[dict]:
    docs = store.corpus()
    vectorizer, matrix = _vectorizer(docs)
    query = vectorizer.transform([question])
    scores = cosine_similarity(query, matrix).ravel()
    order = scores.argsort()[::-1][:k]
    hits = []
    for index in order:
        if scores[index] <= 0:
            continue
        doc = docs[int(index)]
        hits.append(
            {
                "id": doc["id"],
                "title": doc["title"],
                "text": doc["text"],
                "score": round(float(scores[index]), 4),
            }
        )
    return hits


def _live_facts() -> str:
    overview = store.overview()
    metrics = store.metrics()
    kpis = overview["kpis"]
    demand = metrics["demand"]
    selected = demand["selected"]
    delay = metrics["delivery"]["test"]["models"][metrics["delivery"]["test"]["selected"]]
    return (
        f"Across labeled deliveries the on-time rate is {kpis['on_time_rate']:.1%} "
        f"and the late rate is {kpis['late_rate']:.1%}. "
        f"June–August on-time rate is {kpis['recent_on_time_rate']:.1%}. "
        f"The selected demand forecast is {selected.replace('_', ' ')} "
        f"at {demand[selected]['wape']:.1%} holdout WAPE. "
        f"The selected delay model has holdout ROC-AUC {delay['roc_auc']:.2f}."
    )


def extractive_answer(question: str) -> dict:
    hits = [hit for hit in retrieve(question) if hit["score"] >= 0.08][:3]
    facts = _live_facts()
    if not hits:
        answer = (
            "I could not match that question to the SCIO notes. "
            + facts
            + " Try asking about late deliveries, demand forecast error, restock, or a category."
        )
        return {"answer": answer, "mode": "extractive", "citations": [], "facts": facts}

    lead = hits[0]
    excerpt = lead["text"].strip().replace("\n", " ")
    if len(excerpt) > 520:
        excerpt = excerpt[:517].rstrip() + "..."
    answer = f"{excerpt} {facts}"
    return {
        "answer": answer,
        "mode": "extractive",
        "citations": [{"id": hit["id"], "title": hit["title"], "score": hit["score"]} for hit in hits],
        "facts": facts,
    }


def _llm_answer(question: str, hits: list[dict], facts: str) -> str | None:
    api_key = os.environ.get("SCIO_LLM_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    base = os.environ.get("SCIO_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("SCIO_LLM_MODEL", "gpt-4o-mini")
    context = "\n\n".join(f"{hit['title']}: {hit['text']}" for hit in hits)
    payload = {
        "model": model,
        "temperature": 0.1,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are the SCIO operations copilot. Answer only from the supplied notes and facts. "
                    "If the notes do not contain the answer, say so. Do not invent metrics. "
                    "Keep the answer under 160 words."
                ),
            },
            {
                "role": "user",
                "content": f"Facts: {facts}\n\nNotes:\n{context}\n\nQuestion: {question}",
            },
        ],
    }
    request = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.loads(response.read().decode())
        return body["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, TimeoutError, json.JSONDecodeError):
        return None


def answer(question: str) -> dict:
    cleaned = question.strip()
    if not cleaned:
        return {
            "answer": "Ask about late deliveries, a category forecast, restock, or a watchlist alert.",
            "mode": "extractive",
            "citations": [],
            "facts": _live_facts(),
        }
    hits = retrieve(cleaned)
    facts = _live_facts()
    generated = _llm_answer(cleaned, hits, facts)
    if generated:
        return {
            "answer": generated,
            "mode": "llm",
            "citations": [{"id": hit["id"], "title": hit["title"], "score": hit["score"]} for hit in hits],
            "facts": facts,
        }
    return extractive_answer(cleaned)
