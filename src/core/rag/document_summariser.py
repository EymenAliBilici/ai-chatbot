from uuid import uuid4
import pymysql
from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from src.core.config.config import DATABASE, FILE_PATH, HOST, PASSWORD, PORT, USER
from src.core.config.models import Models


class Summariser:

    def __init__(self) -> None:
        self.embedding = Models.embedding(task_type="retrieval_query")
        self.persist_directory = Models.persist_directory()
        self.vector_store = Chroma(
            embedding_function=self.embedding,
            persist_directory=self.persist_directory,
            collection_name="rag_knowledge_base",
        )
        self.LLM = Models.LLM()
        self._init_summariser_table()

    def _connect_db(self):
        return pymysql.connect(
            user=USER,
            port=int(PORT),
            password=PASSWORD,
            host=HOST,
            database=DATABASE,
            cursorclass=pymysql.cursors.DictCursor,
        )

    def _init_summariser_table(self) -> None:
        conn = self._connect_db()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS summaries (
                        id VARCHAR(255) PRIMARY KEY NOT NULL,
                        summary TEXT NOT NULL,
                        document_name VARCHAR(255) UNIQUE NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            conn.commit()
        finally:
            conn.close()

    def get_document(self, transaction: str) -> str:
        result = self.vector_store.get(include=["documents", "metadatas"])

        if transaction == "text":
            return "\n\n".join(result.get("documents", []))

        if transaction == "document_name":
            metadatas = result.get("metadatas", [])
            return metadatas[0].get("source", FILE_PATH) if metadatas else FILE_PATH

        return ""

    def post_ai(self) -> str:
        prompt_template = """
            You are a senior technical document analyst creating a high-precision routing index summary for an AI retrieval agent.
            An autonomous agent will read your summary to decide whether a user's query can be answered using this internal knowledge base or requires a live web search.

            ### Core Objectives
            1. **Comprehensive Topic Coverage:** Capture the document's primary subject, core thesis, technical mechanisms, real-world applications, limitations, and broader societal or ethical implications.
            2. **High Keyword & Entity Density:** Explicitly preserve all key proper nouns, software frameworks, tools, models, methodologies, and domain-specific terminology exactly as they appear in the source text.
            3. **Problem-to-Impact Mapping:** Clearly connect the causes, technical enablers, benefits, and risks discussed in the document.

            ### Strict Constraints
            - **Language Parity:** Write strictly in the exact language of the provided context (do not translate).
            - **Length & Character Budget:** Write a single, concise paragraph of 6 to 7 sentences, strictly **under 1,400 characters** total. Keep each sentence crisp and concise.
            - **Zero Hallucination:** Rely exclusively on facts explicitly stated in the context. Never infer, generalize beyond the text, or inject outside knowledge.
            - **Clean Output Format:** Output plain text only. Do not use markdown formatting, bullet points, titles, quotes around the response, or conversational filler.

            ### Source Context
            {context}
        """

        prompt = ChatPromptTemplate.from_messages([
            ("system", prompt_template),
            ("human", "Summarise the context above according to the rules."),
        ])

        chain = (
            {"context": RunnableLambda(lambda _: self.get_document("text"))}
            | prompt
            | self.LLM
            | StrOutputParser()
        )

        return chain.invoke({})

    def post_summary_to_db(self) -> str:
        summary = self.post_ai()
        document_name = self.get_document("document_name")
        summary_id = str(uuid4())

        conn = self._connect_db()
        try:
            with conn.cursor() as cursor:
                query = """
                    INSERT INTO summaries (id, summary, document_name)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        summary = VALUES(summary),
                        created_at = CURRENT_TIMESTAMP
                """
                cursor.execute(query, (summary_id, summary, document_name))
            conn.commit()
            return f"Summary saved successfully for: {document_name}"

        except pymysql.Error as e:
            return f"MySQL Database Error --->> {e}"

        finally:
            conn.close()

    def get_summary(self) -> str:
        conn = self._connect_db()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT summary FROM summaries WHERE document_name = %s",
                    (FILE_PATH,),
                )
                row = cursor.fetchone()
                return row["summary"] if row else ""

        except pymysql.Error as e:
            return f"MySQL Server Error --->> {e}"

        finally:
            conn.close()


if __name__ == "__main__":
    summariser = Summariser()
    print(summariser.post_summary_to_db())
