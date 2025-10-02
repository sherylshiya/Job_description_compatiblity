from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import streamlit as st # For st.spinner and st.success

def create_vector_store(text_chunks: list[str]) -> FAISS:
    """Creates and returns a FAISS vector store from text chunks."""
    with st.spinner("please wait"):
        # Using a local embedding model (downloaded automatically if not present)
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vector_store = FAISS.from_texts(text_chunks, embeddings)
    st.success("Vector store created!")
    return vector_store