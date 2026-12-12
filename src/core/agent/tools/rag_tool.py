from src.core.config.models import Models
from langchain_chroma import Chroma
from langchain_core.tools.retriever import create_retriever_tool
from langchain_core.tools import Tool

class RagTool:

    @staticmethod
    def get_rag_tool() -> Tool:

        embedding = Models.embedding(task_type="retrieval_query")

        vector_store = Chroma(
            embedding_function=embedding,
            persist_directory=Models.persist_directory(),
            collection_name="rag_knowledge_base"
        )

        retriever = vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 3,
                "fetch_k": 10,       
                "lambda_mult": 0.7,
            },
        )

        return create_retriever_tool(
            retriever,
            name="rag_knowledge_base",
            description="Searches the RAG knowledge base for relevant documents."
        )
