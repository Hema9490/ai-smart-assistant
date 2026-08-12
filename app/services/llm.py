"""
LLM generation layer. Calls Groq's free, OpenAI-compatible chat completions
API when GROQ_API_KEY is set. If no key is configured (e.g. a fresh clone,
CI, or this offline dev sandbox), falls back to a deterministic extractive
answer built from the retrieved context, so the app and its tests never
hard-depend on a paid/external service.
"""
import time
import requests
from app.config import settings

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions using ONLY the "
    "provided context. If the answer isn't in the context, say you don't "
    "have enough information. Be concise."
)


def _fallback_answer(query, context_chunks):
    """Extractive fallback: return the most relevant chunk(s) verbatim-ish."""
    if not context_chunks:
        return (
            "I don't have any documents to search yet. Add a document first, "
            "then ask me about it."
        )
    joined = " ".join(c[1] for c in context_chunks[:2])
    return (
        "(Running in fallback mode - no LLM API key configured.) "
        f"Here's the most relevant information I found: {joined[:500]}"
    )


def generate_answer(query, context_chunks):
    """
    Returns (answer_text, latency_ms, used_fallback: bool).
    context_chunks: list of (chunk_id, content) tuples from the retriever.
    """
    start = time.perf_counter()

    if not settings.GROQ_API_KEY:
        answer = _fallback_answer(query, context_chunks)
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return answer, latency_ms, True

    context_text = "\n\n".join(f"- {c[1]}" for c in context_chunks) or "No matching context found."
    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion: {query}"},
        ],
        "temperature": 0.3,
        "max_tokens": 400,
    }
    headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}

    try:
        resp = requests.post(settings.GROQ_BASE_URL, json=payload, headers=headers, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        answer = data["choices"][0]["message"]["content"].strip()
        used_fallback = False
    except Exception:
        answer = _fallback_answer(query, context_chunks)
        used_fallback = True

    latency_ms = round((time.perf_counter() - start) * 1000, 1)
    return answer, latency_ms, used_fallback
