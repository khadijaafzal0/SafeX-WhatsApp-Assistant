import os
import pandas as pd

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


class DataPreprocessor:

    def __init__(self, faq_path, website_folder):
        self.faq_path = faq_path
        self.website_folder = website_folder

    # -----------------------------
    # Load FAQ Dataset
    # -----------------------------
    def load_faq_documents(self):

        faq_df = pd.read_excel(self.faq_path)

        documents = []

        for _, row in faq_df.iterrows():

            content = f"""
This is a frequently asked question about SafeX Solutions.

Question:
{row['Question']}

Alternative Questions:
{row['Alternative Questions']}

Keywords:
{row['Keywords']}

Answer:
{row['Answer']}
"""

            doc = Document(
                page_content=content.strip(),
                metadata={
                    "source": "faq",
                    "category": row["Category"],
                    "question": row["Question"]
                }
            )

            documents.append(doc)

        print(f"FAQ Documents Loaded: {len(documents)}")

        return documents

    # -----------------------------
    # Load Website Documents
    # -----------------------------
    def load_website_documents(self):

        website_documents = []

        for file in os.listdir(self.website_folder):

            if file.endswith(".txt"):

                file_path = os.path.join(self.website_folder, file)

                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()

                doc = Document(
                    page_content=text,
                    metadata={
                        "source": "website",
                        "file_name": file
                    }
                )

                website_documents.append(doc)

        print(f"Website Documents Loaded: {len(website_documents)}")

        return website_documents

    # -----------------------------
    # Split Website Documents
    # -----------------------------
    def split_documents(self, website_documents):

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )

        chunks = splitter.split_documents(website_documents)

        print(f"Website Chunks Created: {len(chunks)}")

        return chunks

    # -----------------------------
    # Combine All Documents
    # -----------------------------
    def prepare_documents(self):

        faq_docs = self.load_faq_documents()

        website_docs = self.load_website_documents()

        website_chunks = self.split_documents(website_docs)

        all_documents = faq_docs + website_chunks

        print(f"Total Documents: {len(all_documents)}")

        return all_documents