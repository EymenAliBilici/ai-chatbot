from src.core.config.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GOOGLE_AI_EMBEDDINGS_MODEL,
    POSTGRES_DB,
    POSTGRES_HOST,
    POSTGRES_PASSWORD,
    POSTGRES_PORT,
    POSTGRES_USER
)
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from psycopg.rows import dict_row
from urllib.parse import quote_plus
import psycopg


class Models:

    @staticmethod
    def LLM() -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(api_key=GEMINI_API_KEY , model=GEMINI_MODEL,)

    @staticmethod
    def embedding(task_type : str = "retrieval_query") -> GoogleGenerativeAIEmbeddings:
        return GoogleGenerativeAIEmbeddings(model=GOOGLE_AI_EMBEDDINGS_MODEL , google_api_key=GEMINI_API_KEY , task_type=task_type,)
    
    @staticmethod
    def persist_directory() -> str:
        return "chroma/db"

    @staticmethod
    def get_postgres_connection_url() -> str:
        ENCODED_PASSWORD = quote_plus(POSTGRES_PASSWORD)
        POSTGRES_URL = f"postgresql://{POSTGRES_USER}:{ENCODED_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}?connect_timeout=5"
        return POSTGRES_URL

    @staticmethod
    async def connect_postgres() -> psycopg.AsyncConnection:    
        return await psycopg.AsyncConnection.connect(
            Models.get_postgres_connection_url(),
            autocommit=True,
            row_factory=dict_row,
            connect_timeout=5,
        )
        