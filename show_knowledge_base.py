"""Terminal visualization of all indexed chunks in the ChromaDB collection."""
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import os

load_dotenv()

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "hr_policies"

def show_knowledge_base():
    """Display all chunks stored in the vector index."""
    ef = embedding_functions.DefaultEmbeddingFunction()
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    
    try:
        collection = client.get_collection(name=COLLECTION_NAME, embedding_function=ef)
    except ValueError:
        print("No collection found. Build the index first with: python app.py")
        return
    
    count = collection.count()
    print(f"\n{'='*80}")
    print(f"KNOWLEDGE BASE: {count} chunks in '{COLLECTION_NAME}' collection")
    print(f"{'='*80}\n")
    
    all_docs = collection.get()
    
    for i, (doc_id, doc) in enumerate(zip(all_docs["ids"], all_docs["documents"])):
        print(f"{'─'*80}")
        print(f"CHUNK {i+1}/{count}  [{doc_id}]")
        print(f"{'─'*80}")
        print(doc[:500] + ("..." if len(doc) > 500 else ""))
        print()
    
    print(f"{'='*80}")
    print(f"Total: {count} chunks")
    print(f"{'='*80}")

if __name__ == "__main__":
    show_knowledge_base()