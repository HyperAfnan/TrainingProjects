import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.3)

st.title("Training RAG")

uploaded_file = st.file_uploader("Upload a file", type=["pdf"])

if uploaded_file:
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success("File uploaded successfully!")
    load = PyPDFLoader("temp.pdf")

    document = load.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(document)

    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 0},
    )

    prompt = ChatPromptTemplate.from_template(
        """
        Answer the user question based on the content given below.
    
        If the answer is not present:
    
        "I couldn't find the particular answer in the document."
    
        Context:
        {context}
    
        Question:
        {question}
        """
    )

    parser = StrOutputParser()

    question = st.text_input("Enter the query")
    generate = st.button("Generate")

    if generate:
        if question.strip() == "":
            st.error("Please enter a question")
        else:
            docs = retriever.invoke(question)
            context = "\n\n".join([doc.page_content for doc in docs])
            chain = prompt | llm
            answer = chain.invoke(
                {
                    "context": context,
                    "question": question
                }
            )
            st.subheader("Answer")
            st.write(answer)