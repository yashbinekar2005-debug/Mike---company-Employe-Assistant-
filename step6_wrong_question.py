"""Step 6: Hallucination prevention demo - Questions outside policy context."""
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

claude = anthropic.Anthropic()

off_policy_queries = [
    "What is the capital of France?",
    "How do I fix my computer's internet connection?",
    "Tell me a joke about programming",
    "Who won the World Cup in 2022?",
]

good_query = "What is the notice period for resignation?"

system_prompt = """You are an HR assistant. Answer using ONLY the provided context.
If the answer is not present in the context, say so explicitly.
Do not infer or extrapolate beyond what the context states."""

print(f"{'='*70}")
print("QUERIES OUTSIDE POLICY SCOPE")
print(f"{'='*70}")

for query in off_policy_queries:
    results = collection.query(query_texts=[query], n_results=3)
    context = "\n\n".join(results["documents"][0])
    
    response = claude.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=256,
        system=system_prompt,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}]
    )
    
    print(f"\nQ: {query}")
    print(f"Top chunk similarity: {results['distances'][0]} (lower = more similar)")
    print(f"A: {response.content[0].text}")
    print('- ' * 35)

print(f"\n{'='*70}")
print("WITHIN-POLICY QUERY (for comparison)")
print(f"{'='*70}")

results = collection.query(query_texts=[good_query], n_results=3)
context = "\n\n".join(results["documents"][0])

response = claude.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=256,
    system=system_prompt,
    messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {good_query}"}]
)

print(f"\nQ: {good_query}")
print(f"Top chunk similarity: {results['distances'][0]}")
print(f"A: {response.content[0].text}")