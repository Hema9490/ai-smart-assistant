from flask import Blueprint, request, jsonify, current_app
from app.db import get_connection, now_iso
from app.services.retrieval import search_chunks
from app.services.llm import generate_answer

bp = Blueprint("chat", __name__, url_prefix="/api/chat")


def _save_message(conn, session_id, role, content, latency_ms=None, used_fallback=False):
    conn.execute(
        """INSERT INTO chat_messages
           (session_id, role, content, latency_ms, used_fallback, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (session_id, role, content, latency_ms, int(used_fallback), now_iso()),
    )


@bp.post("")
def chat():
    payload = request.get_json(silent=True) or {}
    session_id = (payload.get("session_id") or "").strip()
    message = (payload.get("message") or "").strip()

    if not session_id:
        return jsonify({"error": "session_id is required"}), 400
    if not message:
        return jsonify({"error": "message is required"}), 400

    conn = get_connection(current_app.config["DB_PATH"])
    try:
        # Pull every chunk across every document as the retrieval corpus.
        rows = conn.execute(
            "SELECT id, content, document_id FROM chunks"
        ).fetchall()
        all_chunks = [(r["id"], r["content"]) for r in rows]

        top_chunks = search_chunks(message, all_chunks)
        answer, latency_ms, used_fallback = generate_answer(message, top_chunks)

        _save_message(conn, session_id, "user", message)
        _save_message(
            conn, session_id, "assistant", answer,
            latency_ms=latency_ms, used_fallback=used_fallback,
        )
        conn.commit()

        return jsonify({
            "answer": answer,
            "latency_ms": latency_ms,
            "used_fallback": used_fallback,
            "sources": [c[1][:120] for c in top_chunks],
        })
    finally:
        conn.close()


@bp.get("/history/<session_id>")
def history(session_id):
    conn = get_connection(current_app.config["DB_PATH"])
    try:
        rows = conn.execute(
            """SELECT role, content, latency_ms, used_fallback, created_at
               FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC""",
            (session_id,),
        ).fetchall()
        return jsonify([dict(r) for r in rows])
    finally:
        conn.close()
