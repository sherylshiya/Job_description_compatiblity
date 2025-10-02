import io
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import streamlit as st # For st.spinner and st.error

def extract_text_from_pdf(pdf_file: io.BytesIO) -> str:
    """Extracts text from a PDF file object."""
    text = ""
    try:
        reader = PdfReader(pdf_file)
        for page in reader.pages:
            text += page.extract_text() or ""
    except Exception as e:
        st.error(f"Error extracting text from PDF: {e}")
        return ""
    return text

def get_text_chunks(text: str) -> list[str]:
    """Splits a given text into smaller, manageable chunks."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    chunks = text_splitter.split_text(text)
    return chunks