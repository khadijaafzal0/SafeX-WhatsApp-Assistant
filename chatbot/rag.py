from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


class RAGPipeline:

    def __init__(self, vector_store, google_api_key):

        self.vector_store = vector_store

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash",
            google_api_key=google_api_key,
            temperature=0.3
        )

    def get_retriever(self):

        return self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}
        )

    def get_prompt(self):

        template = """
You are SafeX Solutions AI Assistant.

Use ONLY the provided context to answer the user's question.

If the answer is not available in the context, reply exactly:

I couldn't find that information. A human representative will assist you.

Context:
{context}

Question:
{question}

Answer:
"""

        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )

    def build_chain(self):

        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=self.get_retriever(),
            chain_type="stuff",
            chain_type_kwargs={
                "prompt": self.get_prompt()
            },
            return_source_documents=True
        )

        return qa_chain