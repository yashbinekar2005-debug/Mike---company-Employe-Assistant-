"""Standalone RAG pipeline (30 lines) - Complete from PDF to answer."""
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from chromadb.utils import embedding_functions
import anthropic

text = ""
with pdfplumber.open("data/pdfs/hr_policy.pdf") as pdf:
    for page in pdf.pages:
        text += page.extract_text() + "\n"

chunks = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_text(text)

ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.Client()
collection = client.create_collection("hr_policies", embedding_function=ef)
collection.add(documents=chunks, ids=[f"chunk_{i}" for i in range(len(chunks))])

query = "How many sick leaves do I get?"
results = collection.query(query_texts=[query], n_results=3)
context = "\n\n".join(results["documents"][0])

claude = anthropic.Anthropic()
response = claude.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=1024,
    system="Answer using ONLY the provided context.",
    messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}]
)

print(response.content[0].text)