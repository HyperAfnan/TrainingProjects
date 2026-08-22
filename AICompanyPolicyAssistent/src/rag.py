from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import GOOGLE_API_KEY, LLM_MODEL
from src.prompt import RAG_PROMPT, SYSTEM_PROMPT
from src.utils import get_retriever


def get_llm():
    return ChatGoogleGenerativeAI(
        model=LLM_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.3,
    )


def get_rag_chain():
    retriever = get_retriever()
    if retriever is None:
        return None

    llm = get_llm()
    combine_docs_chain = create_stuff_documents_chain(llm, RAG_PROMPT)
    chain = create_retrieval_chain(retriever, combine_docs_chain)

    return chain


def ask_question(chain, question: str) -> str:
    result = chain.invoke({
        "input": question,
        "system_prompt": SYSTEM_PROMPT,
    })
    return result["answer"]