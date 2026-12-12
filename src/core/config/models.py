from src.core.config.config import GEMINI_API_KEY, GEMINI_MODEL, GOOGLE_AI_EMBEDDINGS_MODEL
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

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