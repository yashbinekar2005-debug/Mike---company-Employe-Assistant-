"""Step 4: ChromaDB storage demo - Build and inspect persistent index."""
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pdfplumber
import chromadb
import os

text = ""
with pdfplumber.open("data/pdfs/hr_policy.pdf") as pdf:
    for page in pdf.pages:
        text += page.extract_text() + "\n"

chunks = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_text(text)

ef = embedding_functions.DefaultEmbeddingFunction()
client = chromadb.PersistentClient(path="./chroma_db_demo")

collection = client.create_collection("hr_policies_demo", embedding_function=ef)

collection.add(
    documents=chunks,
    ids=[f"chunk_{i}" for i in range(len(chunks))]
)

print(f"Collection: {collection.name}")
print(f"Document count: {collection.count()}")

# Inspect stored data
all_data = collection.get()
print(f"\nStored IDs ({len(all_data['ids'])}):")
for doc_id in all_data["ids"][:5]:
    print(f"  {doc_id}")
if len(all_data["ids"]) > 5:
    print(f"  ... and {len(all_data['ids'])-5} more")

# Show ChromaDB metadata files
print(f"\nChromaDB persistence directory:")
for f in os.listdir("./chroma_db_demo"):
    print(f"  {f}")