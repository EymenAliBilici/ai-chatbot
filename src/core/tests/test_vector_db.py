from langchain_chroma import Chroma
from src.core.config.models import Models

class TestVectorDB:

    def __init__(self):
        self.persist_directory = Models.persist_directory()
        self.embedding = Models.embedding(task_type="retrieval_query")
        self.vector_store = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embedding,
            collection_name="rag_knowledge_base"
        )


    def main(self, limit: int = 5):
        result = self.vector_store.get(include=["embeddings", "documents", "metadatas"])
        total_chunks = len(result["ids"])
        print(f"Total Chunk Count : {total_chunks}")

        if total_chunks == 0:
            print("Chunks couldn't found in 'rag_knowledge_base'. Run vector_db.py first.")
            return

        print(f"\nFirst {min(limit, total_chunks)} Vectors --->>>\n")

        records = zip(
            result["documents"][:limit],
            result["embeddings"][:limit],
            result["metadatas"][:limit],
        )

        for idx, (doc, emb, meta) in enumerate(records, start=1):
            print("=" * 35)
            print(f" -----  Chunk {idx}  ----- ")
            print(f"Character Count  --->>  {len(doc)}")
            print(f"Content          --->>  {doc[:200]}...")
            print(f"Metadatas        --->>  {meta}")
            print(f"Vector Preview   --->>  {emb[:5]} (dim={len(emb)})")
            print("=" * 35)


if __name__ == "__main__":
    test_vector_db = TestVectorDB()
    test_vector_db.main(limit=2)