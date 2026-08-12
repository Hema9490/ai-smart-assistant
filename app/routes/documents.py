from flask import Blueprint, request, jsonify, current_app
from app.db import get_connection, now_iso
from app.services.retrieval import chunk_text

bp = Blueprint("documents", __name__, url_prefix="/api/documents")


def _doc_to_dict(row, chunk_count):
    return {
        "id": row["id"],
        "title": row["title"],
        "source_type": row["source_type"],
        "chunk_count": chunk_count,
        "created_at": row["created_at"],
    }


@bp.get("")
def list_documents():
    conn = get_connection(current_app.config["DB_PATH"])
    try:
        docs = conn.execute(
            "SELECT * FROM documents ORDER BY created_at DESC"
        ).fetchall()
        result = []
        for d in docs:
            count = conn.execute(
                "SELECT COUNT(*) AS c FROM chunks WHERE document_id = ?", (d["id"],)
            ).fetchone()["c"]
            result.append(_doc_to_dict(d, count))
        return jsonify(result)
    finally:
        conn.close()


@bp.post("")
def create_document():
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "").strip()
    content = (payload.get("content") or "").strip()

    if not title:
        return jsonify({"error": "title is required"}), 400
    if not content:
        return jsonify({"error": "content is required"}), 400

    conn = get_connection(current_app.config["DB_PATH"])
    try:
        cur = conn.execute(
            "INSERT INTO documents (title, source_type, created_at) VALUES (?, ?, ?)",
            (title, "text", now_iso()),
        )
        doc_id = cur.lastrowid

        pieces = chunk_text(content)
        for i, piece in enumerate(pieces):
            conn.execute(
                "INSERT INTO chunks (document_id, content, position) VALUES (?, ?, ?)",
                (doc_id, piece, i),
            )
        conn.commit()

        doc = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        return jsonify(_doc_to_dict(doc, len(pieces))), 201
    finally:
        conn.close()


@bp.delete("/<int:document_id>")
def delete_document(document_id):
    conn = get_connection(current_app.config["DB_PATH"])
    try:
        doc = conn.execute(
            "SELECT * FROM documents WHERE id = ?", (document_id,)
        ).fetchone()
        if not doc:
            return jsonify({"error": "Document not found"}), 404
        conn.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        conn.commit()
        return jsonify({"message": "Document deleted"})
    finally:
        conn.close()
