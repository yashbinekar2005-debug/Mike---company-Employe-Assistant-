"""Step 5: Full query pipeline demo - Retrieve and generate."""
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pdfplumber
import chromadb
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

test_queries = [
    "What is the casual leave policy?",
    "How many sick leaves do I get?",
    "What is the probation period?",
    "Work from home policy",
]

claude = anthropic.Anthropic()

for query in test_queries:
    print(f"\n{'='*70}")
    print(f"QUERY: {query}")
    print(f"{'='*70}")
    
    results = collection.query(query_texts=[query], n_results=3)
    context = "\n\n".join(results["documents"][0])
    
    print(f"\nRetrieved chunks ({len(results['documents'][0])}):")
    for i, doc in enumerate(results["documents"][0]):
        print(f"  [{i+1}] {doc[:80]}... ({len(doc)} chars)")
    
    response = claude.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=512,
        system="Answer using ONLY the provided context.",
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}]
    )
    
    print(f"\nANSWER: {response.content[0].text}")