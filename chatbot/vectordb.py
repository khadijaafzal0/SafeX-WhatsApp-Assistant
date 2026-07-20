from langchain_community.vectorstores import FAISS

from chatbot.preprocess import DataPreprocessor
from chatbot.embedding import EmbeddingModel


class VectorDatabase:

    def __init__(self, faq_path, website_folder):

        self.preprocessor = DataPreprocessor(
            faq_path=faq_path,
            website_folder=website_folder
        )

        self.embedding_model = EmbeddingModel().get_embeddings()

    # -----------------------------
    # Create Vector Database
    # -----------------------------
    def create_vector_store(self):

        all_documents = self.preprocessor.prepare_documents()

        vector_store = FAISS.from_documents(
            documents=all_documents,
            embedding=self.embedding_model
        )

        print("✅ Vector Database Created Successfully!")

        return vector_store

    # -----------------------------
    # Save Vector Database
    # -----------------------------
    def save_vector_store(self, vector_store, path):

        vector_store.save_local(path)

        print(f"✅ Vector Store Saved at: {path}")

    # -----------------------------
    # Load Vector Database
    # -----------------------------
    def load_vector_store(self, path):

        vector_store = FAISS.load_local(
            path,
            self.embedding_model,
            allow_dangerous_deserialization=True
        )

        print("✅ Vector Store Loaded Successfully!")

        return vector_store