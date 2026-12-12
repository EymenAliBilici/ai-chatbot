from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.core.config.config import FILE_PATH
from src.core.config.models import Models


class VectorDB:

    def __init__(self):
        self.file_path = FILE_PATH
        self.persist_directory = Models.persist_directory()
        self.embedding = Models.embedding(task_type="retrieval_document")


    def main(self):
        try:
            loader = PyPDFLoader(file_path=self.file_path)
            docs = loader.load()

            splitter = RecursiveCharacterTextSplitter(
                chunk_size = 1800,
                chunk_overlap = 220
            )

            chunks = splitter.split_documents(docs)

            vector_store = Chroma.from_documents(
                documents=chunks,
                embedding=self.embedding,
                persist_directory=self.persist_directory,
                collection_name="rag_knowledge_base"
            )

            return f"Indexed {len(chunks)} chunks into {vector_store}"

        except Exception as e:
            return f"An Error Occurred  --->>  {e}"


if __name__ == "__main__":
    vector_db = VectorDB()
    result = vector_db.main()
    if result:
        print(result)