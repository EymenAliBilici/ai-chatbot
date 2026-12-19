import psycopg
import asyncio
from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from src.core.config.config import FILE_PATH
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
        self.db = Models.connect_postgres


    async def _init_summariser_table(self) -> None:
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS summaries (
                            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                            summary TEXT NOT NULL,
                            document_name VARCHAR(255) UNIQUE NOT NULL,
                            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                        );
                        """
                    )
        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"        


    async def get_document(self, transaction: str) -> str:
        result = await asyncio.to_thread(
            self.vector_store.get, include=["documents", "metadatas"]
        )

        if transaction == "text":
            return "\n\n".join(result.get("documents", []))

        if transaction == "document_name":
            metadatas = result.get("metadatas", [])
            return metadatas[0].get("source", FILE_PATH) if metadatas else FILE_PATH

        return ""


    async def post_ai(self) -> str:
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

        context_text = await self.get_document("text")
        chain = prompt | self.LLM | StrOutputParser()
        return await chain.ainvoke({"context": context_text})


    async def post_summary_to_db(self) -> str:
        await self._init_summariser_table()
        summary = await self.post_ai()
        document_name = await self.get_document("document_name")

        query = """
            INSERT INTO summaries (summary, document_name)
            VALUES (%s, %s)
            ON CONFLICT (document_name) DO UPDATE SET
                summary = EXCLUDED.summary,
                created_at = NOW()
            RETURNING id;
        """

        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(query, (summary, document_name))
                    row = await cursor.fetchone()
                    row_id = row["id"]
            return f"Summary saved successfully for: {document_name} (ID: {row_id})"

        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"


    async def get_summary(self) -> str:
        try:
            async with await self.db() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute(
                        "SELECT summary FROM summaries WHERE document_name ILIKE %s;",
                        (FILE_PATH,),
                    )
                    row = await cursor.fetchone()
                    return row["summary"] if row else ""

        except psycopg.Error as e:
            return f"PostgreSQL Database Error --->> {e}"



async def main():
    summariser = Summariser()
    print(await summariser.post_summary_to_db())



if __name__ == "__main__":
    asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)