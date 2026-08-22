import os

import streamlit as st

from src.config import DATA_DIR, SUPPORTED_EXTENSIONS
from src.ingest import ingest_documents
from src.rag import ask_question, get_rag_chain

st.set_page_config(
    page_title="Company Policy Assistant",
    page_icon="📋",
    layout="wide",
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed" not in st.session_state:
    st.session_state.indexed = False


def save_uploaded_file(uploaded_file) -> str:
    os.makedirs(DATA_DIR, exist_ok=True)
    file_path = os.path.join(DATA_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path


def list_uploaded_files():
    if not os.path.exists(DATA_DIR):
        return []
    return [f for f in os.listdir(DATA_DIR) if f.lower().endswith(SUPPORTED_EXTENSIONS)]


with st.sidebar:
    st.header("📁 Document Management")

    uploaded_files = st.file_uploader(
        "Upload Company Policy Documents",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            save_uploaded_file(uploaded_file)
        st.success(f"Uploaded {len(uploaded_files)} file(s). Click 'Index Documents' to process them.")

    st.divider()

    existing_files = list_uploaded_files()
    if existing_files:
        st.subheader("Uploaded Documents")
        for f in existing_files:
            st.text(f"📄 {f}")
    else:
        st.info("No documents uploaded yet.")

    st.divider()

    if st.button("⚡ Index Documents", use_container_width=True):
        with st.spinner("Indexing documents..."):
            chunk_count, error = ingest_documents()
            if error:
                st.error(f"Indexing failed: {error}")
            else:
                st.session_state.indexed = True
                st.success(f"Indexed {chunk_count} chunks successfully!")

    if st.session_state.indexed:
        st.success("✅ Documents are indexed and ready.")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


st.title("📋 AI Company Policy Assistant")
st.caption("Ask questions about your company policies in natural language.")

st.divider()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask about company policies..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    chain = get_rag_chain()

    with st.chat_message("assistant"):
        if chain is None:
            response = "⚠️ No documents have been indexed yet. Please upload and index documents using the sidebar first."
        else:
            with st.spinner("Searching policies..."):
                response = ask_question(chain, prompt)

        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
