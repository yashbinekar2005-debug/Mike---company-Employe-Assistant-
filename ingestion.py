import os
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

PDF_DIRECTORY = os.getenv("PDF_DIRECTORY", "./data/pdfs")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "hr_policies"

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a single PDF file."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def extract_text_from_directory(directory: str) -> str:
    """Extract text from all PDFs in a directory."""
    all_text = ""
    for filename in os.listdir(directory):
        if filename.lower().endswith('.pdf'):
            filepath = os.path.join(directory, filename)
            print(f"Extracting: {filename}")
            all_text += extract_text_from_pdf(filepath) + "\n"
    return all_text

def split_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list:
    """Split text into chunks using RecursiveCharacterTextSplitter."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    return splitter.split_text(text)

def build_index():
    """Build the ChromaDB vector index from PDF documents."""
    print("Extracting text from PDFs...")
    text = extract_text_from_directory(PDF_DIRECTORY)
    
    if not text.strip():
        raise ValueError("No text extracted from PDFs. Check PDF_DIRECTORY path.")
    
    print(f"Extracted {len(text)} characters")
    
    print("Splitting text into chunks...")
    chunks = split_text(text)
    print(f"Created {len(chunks)} chunks")
    
    print("Building vector index...")
    ef = embedding_functions.DefaultEmbeddingFunction()
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef
    )
    
    if collection.count() > 0:
        print(f"Collection already exists with {collection.count()} documents. Rebuilding...")
        client.delete_collection(COLLECTION_NAME)
        collection = client.create_collection(
            name=COLLECTION_NAME,
            embedding_function=ef
        )
    
    collection.add(
        documents=chunks,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )
    
    print(f"Index built successfully: {collection.count()} chunks")
    return collection

def get_collection():
    """Get the existing ChromaDB collection."""
    ef = embedding_functions.DefaultEmbeddingFunction()
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    return client.get_collection(name=COLLECTION_NAME, embedding_function=ef)

if __name__ == "__main__":
    build_index()