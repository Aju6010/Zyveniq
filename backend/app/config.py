import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./thinkcode.db")
SESSION_SECRET = os.getenv("SESSION_SECRET", "development-only-change-me-32-characters")
COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
JUDGE0_URL = os.getenv("JUDGE0_URL", "").rstrip("/")
JUDGE0_API_KEY = os.getenv("JUDGE0_API_KEY", "")
AI_BASE_URL = os.getenv("AI_BASE_URL", "").rstrip("/")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "")

