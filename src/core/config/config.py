import os
from dotenv import load_dotenv

load_dotenv()

# --- AI & Search Keys ---
GEMINI_API_KEY = str(os.getenv("GEMINI_API_KEY"))
GEMINI_MODEL = str(os.getenv("GEMINI_MODEL"))
GOOGLE_AI_EMBEDDINGS_MODEL = str(os.getenv("GOOGLE_AI_EMBEDDINGS_MODEL"))
TAVILY_API_KEY = str(os.getenv("TAVILY_API_KEY"))

# --- RAG Source Document ---
FILE_PATH = str(os.getenv("FILE_PATH"))

# --- PostgreSQL Persistence ---
POSTGRES_HOST = str(os.getenv("POSTGRES_HOST"))
POSTGRES_PORT = str(os.getenv("POSTGRES_PORT"))
POSTGRES_DB = str(os.getenv("POSTGRES_DB"))
POSTGRES_USER = str(os.getenv("POSTGRES_USER"))
POSTGRES_PASSWORD = str(os.getenv("POSTGRES_PASSWORD"))