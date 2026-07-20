from config import GOOGLE_API_KEY
from chatbot.vectordb import VectorDatabase
from chatbot.rag import RAGPipeline


class SafeXChatbot:

    def __init__(self, faq_path, website_folder, vector_db_path):

        self.vector_db = VectorDatabase(
            faq_path=faq_path,
            website_folder=website_folder
        )

        # Try loading existing vector DB
        try:
            self.vector_store = self.vector_db.load_vector_store(
                vector_db_path
            )

        except Exception:

            print("Vector Store not found.")
            print("Creating a new Vector Store...")

            self.vector_store = self.vector_db.create_vector_store()

            self.vector_db.save_vector_store(
                self.vector_store,
                vector_db_path
            )

        self.rag = RAGPipeline(
            self.vector_store,
            GOOGLE_API_KEY
        )

        self.qa_chain = self.rag.build_chain()

    # ---------------------------------------
    # Ask Question
    # ---------------------------------------

    def ask(self, question):

        result = self.qa_chain.invoke(
            {"query": question}
        )

        return result["result"]