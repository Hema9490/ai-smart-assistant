from flask import Blueprint, jsonify, current_app
from app.db import get_connection

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("/stats")
def stats():
    conn = get_connection(current_app.config["DB_PATH"])
    try:
        doc_count = conn.execute("SELECT COUNT(*) AS c FROM documents").fetchone()["c"]
        chunk_count = conn.execute("SELECT COUNT(*) AS c FROM chunks").fetchone()["c"]

        total_questions = conn.execute(
            "SELECT COUNT(*) AS c FROM chat_messages WHERE role = 'user'"
        ).fetchone()["c"]

        avg_latency_row = conn.execute(
            """SELECT AVG(latency_ms) AS avg_latency FROM chat_messages
               WHERE role = 'assistant' AND latency_ms IS NOT NULL"""
        ).fetchone()
        avg_latency = round(avg_latency_row["avg_latency"], 1) if avg_latency_row["avg_latency"] else 0

        fallback_count = conn.execute(
            "SELECT COUNT(*) AS c FROM chat_messages WHERE role = 'assistant' AND used_fallback = 1"
        ).fetchone()["c"]
        assistant_count = conn.execute(
            "SELECT COUNT(*) AS c FROM chat_messages WHERE role = 'assistant'"
        ).fetchone()["c"]
        fallback_rate = round((fallback_count / assistant_count) * 100, 1) if assistant_count else 0

        # last 7 days of question volume, for the trend chart
        daily = conn.execute(
            """SELECT substr(created_at, 1, 10) AS day, COUNT(*) AS c
               FROM chat_messages WHERE role = 'user'
               GROUP BY day ORDER BY day DESC LIMIT 7"""
        ).fetchall()

        return jsonify({
            "document_count": doc_count,
            "chunk_count": chunk_count,
            "total_questions": total_questions,
            "avg_latency_ms": avg_latency,
            "fallback_rate_pct": fallback_rate,
            "daily_questions": [{"day": r["day"], "count": r["c"]} for r in reversed(daily)],
        })
    finally:
        conn.close()
