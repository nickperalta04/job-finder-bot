"""
Tool 2: Resume RAG
Loads a PDF resume, chunks it, embeds it with Google embeddings,
and answers questions via retrieval-augmented generation.
"""

import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv

load_dotenv()

RESUME_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are analyzing a job candidate's resume to answer questions about their qualifications.

Resume content:
{context}

Question: {question}

Answer directly and helpfully. If the resume doesn't contain the information needed, say so clearly.
Focus on being useful for job applications — highlight relevant skills, experience, and gaps."""
)


class ResumeRAG:
    def __init__(self):
        self.retriever = None
        self.resume_loaded = False
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=os.getenv("GEMINI_API_KEY"),
        )
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.1,
        )

    def load(self, pdf_path: str):
        """Load a PDF resume and build the vector store."""
        try:
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=80,
            )
            chunks = splitter.split_documents(documents)

            vectorstore = FAISS.from_documents(chunks, self.embeddings)
            self.retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
            self.resume_loaded = True
            print(f"Resume loaded: {len(chunks)} chunks from {pdf_path}")

        except Exception as e:
            print(f"Failed to load resume: {e}")
            self.resume_loaded = False

    def query(self, question: str) -> str:
        """Answer a question about the resume."""
        if not self.resume_loaded:
            return (
                "No resume loaded yet! Please upload your PDF resume using the sidebar panel. "
                "Once uploaded, I can answer questions like:\n"
                "- 'What are my strongest skills?'\n"
                "- 'Do I qualify for a data analyst role?'\n"
                "- 'What experience do I have in management?'"
            )
        try:
            def format_docs(docs):
                return "\n\n".join(doc.page_content for doc in docs)

            chain = (
                {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
                | RESUME_PROMPT
                | self.llm
                | StrOutputParser()
            )
            return chain.invoke(question)
        except Exception as e:
            return f"Error analyzing resume: {e}"
