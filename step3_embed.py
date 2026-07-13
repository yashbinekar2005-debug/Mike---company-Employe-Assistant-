"""Step 3: Embedding demo - Show how chunks become vectors and compute similarity."""
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pdfplumber
import numpy as np

text = ""
with pdfplumber.open("data/pdfs/hr_policy.pdf") as pdf:
    for page in pdf.pages:
        text += page.extract_text() + "\n"

chunks = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_text(text)

ef = embedding_functions.DefaultEmbeddingFunction()

embeddings = ef(chunks)

print(f"Chunks: {len(chunks)}")
print(f"Embedding vector dimension: {len(embeddings[0])}")
print(f"Data type: {type(embeddings[0][0]).__name__}")
print(f"\nFirst chunk preview: {chunks[0][:50]}...")
print(f"First 5 values of its embedding: {embeddings[0][:5]}")
print(f"\nEmbedding min: {np.min(embeddings):.4f}, max: {np.max(embeddings):.4f}")
print(f"Embedding mean: {np.mean(embeddings):.4f}, std: {np.std(embeddings):.4f}")

# Cosine similarity demo
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

similarity = cosine_similarity(embeddings[0], embeddings[1])
print(f"\nCosine similarity between chunk 0 and chunk 1: {similarity:.4f}")

similarity = cosine_similarity(embeddings[0], embeddings[-1])
print(f"Cosine similarity between chunk 0 and chunk {len(chunks)-1}: {similarity:.4f}")