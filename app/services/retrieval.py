"""
Retrieval layer for the RAG pipeline.

Uses TF-IDF vectorization + cosine similarity (scikit-learn) to find the most
relevant chunks for a query. This keeps the service lightweight enough to run
on a free-tier host (no GPU, no large embedding model download) while still
implementing the standard retrieval-augmented-generation pattern: chunk ->
vectorize -> similarity search -> feed top matches to the LLM as context.

Swap-in path for production: replace `TfidfVectorizer` with a sentence-
transformers embedding model + a FAISS/Chroma index for semantic (not just
lexical) similarity at scale.
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.config import settings


def chunk_text(text, chunk_size=None):
    """Split text into roughly `chunk_size`-character chunks on sentence boundaries."""
    chunk_size = chunk_size or settings.CHUNK_SIZE
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks, current = [], ""
    for sentence in sentences:
        if len(current) + len(sentence) > chunk_size and current:
            chunks.append(current.strip())
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current.strip())
    return chunks or [text.strip()]


def search_chunks(query, chunks, top_k=None):
    """
    Given a query and a list of (chunk_id, content) tuples, return the top_k
    most relevant chunks by TF-IDF cosine similarity.
    """
    top_k = top_k or settings.TOP_K_CHUNKS
    if not chunks:
        return []

    contents = [c[1] for c in chunks]
    corpus = contents + [query]
    vectorizer = TfidfVectorizer(stop_words="english")

    try:
        matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        # empty vocabulary (e.g. query is only stopwords) - fall back to first chunks
        return chunks[:top_k]

    query_vec = matrix[-1]
    doc_matrix = matrix[:-1]
    scores = cosine_similarity(query_vec, doc_matrix).flatten()

    ranked = sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)
    return [chunk for chunk, score in ranked[:top_k] if score > 0] or chunks[:top_k]
