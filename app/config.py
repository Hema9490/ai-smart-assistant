import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)


class Settings:
    APP_NAME = "AI Smart Assistant"
    DB_PATH = os.environ.get("DB_PATH", os.path.join(INSTANCE_DIR, "assistant.db"))

    # Groq offers a free-tier, OpenAI-compatible chat API - sign up free at console.groq.com
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
    GROQ_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

    TOP_K_CHUNKS = int(os.environ.get("TOP_K_CHUNKS", "3"))
    CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "500"))

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")


settings = Settings()
