# AI Smart Assistant with Dashboard
**Live demo:** https://ai-smart-assistant-1-7nfr.onrender.com
(Free Render plan: the first load can take up to 50 seconds, and demo data resets when the app restarts.)


A retrieval-augmented-generation (RAG) chat assistant with an analytics dashboard.
Upload documents, ask questions about them in natural language, and track usage
metrics (response latency, question volume, fallback rate) on a live dashboard.

## How it works (RAG pipeline)

1. **Ingest** – a document is split into ~500-character chunks on sentence boundaries.
2. **Index** – each chunk is vectorized with TF-IDF (scikit-learn).
3. **Retrieve** – on each question, the query is vectorized and compared to every
   chunk via cosine similarity; the top-k most relevant chunks are selected.
4. **Generate** – the question + retrieved chunks are sent to an LLM (Groq's free,
   OpenAI-compatible API) to produce a grounded answer. If no API key is configured,
   the app automatically falls back to an extractive answer built directly from the
   retrieved text, so the app is always fully functional out of the box.

## Tech stack

- **Backend:** Flask, sqlite3 (no ORM)
- **Retrieval:** scikit-learn (TF-IDF + cosine similarity)
- **LLM:** Groq API (Llama 3.1), OpenAI-compatible chat completions
- **Frontend:** vanilla HTML/CSS/JS, Chart.js for the dashboard
- **Testing:** unittest (30 tests — unit + integration, mocked LLM calls)
- **Deployment:** Render (gunicorn)

## Project structure

```
ai-smart-assistant/
├── app/
│   ├── config.py           # env-driven settings
│   ├── db.py                # sqlite3 schema + connection helper
│   ├── services/
│   │   ├── retrieval.py     # chunking + TF-IDF search
│   │   └── llm.py           # Groq call + deterministic fallback
│   ├── routes/
│   │   ├── documents.py     # /api/documents
│   │   ├── chat.py          # /api/chat
│   │   └── dashboard.py     # /api/dashboard/stats
│   ├── templates/           # chat UI + dashboard pages
│   └── static/               # css/js
├── tests/                   # 30 unit + integration tests
├── run.py                   # entry point
├── requirements.txt
└── Procfile                 # for Render
```

## Running locally

```bash
pip install -r requirements.txt
cp .env.example .env        # optionally add a free Groq API key
python run.py
```

Visit `http://localhost:5000` for the chat UI and `http://localhost:5000/dashboard`
for the analytics dashboard.

Without a `GROQ_API_KEY`, the assistant still works end-to-end — it just answers
using the retrieved context directly instead of an LLM-generated response
("fallback mode"), which is clearly labeled in the UI and tracked on the dashboard.

## Running tests

```bash
python -m unittest discover -s tests -v
```

30 tests covering: text chunking, TF-IDF retrieval ranking, LLM fallback logic
(with mocked API calls), document CRUD + cascade delete, chat + session history,
and dashboard stats aggregation.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/documents` | List all documents |
| POST | `/api/documents` | Add a document (chunks + indexes it) |
| DELETE | `/api/documents/<id>` | Delete a document and its chunks |
| POST | `/api/chat` | Ask a question, get a RAG-grounded answer |
| GET | `/api/chat/history/<session_id>` | Get chat history for a session |
| GET | `/api/dashboard/stats` | Usage metrics for the dashboard |
| GET | `/health` | Health check |

## Deployment (Render)

1. Push this repo to GitHub.
2. On Render: New → Web Service → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn run:app`
5. (Optional) Add `GROQ_API_KEY` as an environment variable for live LLM answers.
