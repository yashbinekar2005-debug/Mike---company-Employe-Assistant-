import re
import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from llm import get_llm

load_dotenv()

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "hr_policies"

llm = get_llm()

# Words that add no meaning to a query and can confuse smaller LLMs
FILLER_PHRASES = [
    "tell me about", "can you tell me", "i want to know",
    "i would like to know", "could you tell me", "do you know",
    "please tell me", "i need to know", "i was wondering",
    "can i get", "can i have", "i would like",
]
FILLER_WORDS = [
    "new", "current", "latest", "old", "updated", "recent",
    "the", "a", "an",
]

SYSTEM_PROMPT = """You are a policy document QA bot. You are given a policy context and a question. You must answer ONLY from the context. If the context contains the answer, quote or summarize it directly. Do not ask follow-up questions, do not offer generic help, do not repeat the question back. Just give the answer from the context."""

def clean_query(query: str) -> str:
    """Remove conversational filler words from the query."""
    q = query.lower().strip()
    for phrase in sorted(FILLER_PHRASES, key=len, reverse=True):
        q = q.replace(phrase, "")
    # Remove filler words (each as whole word)
    for w in sorted(FILLER_WORDS, key=len, reverse=True):
        q = re.sub(r"\b" + re.escape(w) + r"\b", "", q)
    q = re.sub(r"\s+", " ", q).strip()
    q = q.strip("?.,!;:")
    return q

def get_collection():
    ef = embedding_functions.DefaultEmbeddingFunction()
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    return client.get_collection(name=COLLECTION_NAME, embedding_function=ef)

def retrieve_context(query: str, n_results: int = 3) -> str:
    collection = get_collection()
    results = collection.query(query_texts=[query], n_results=n_results)
    if results["documents"] and results["documents"][0]:
        return "\n\n".join(results["documents"][0])
    return ""

def query_rag(query: str) -> str:
    cleaned = clean_query(query)

    # If cleaning leaves a bare topic, expand it to a proper question
    if len(cleaned.split()) <= 3:
        search_query = cleaned
        final_query = f"what is {cleaned}"
    else:
        search_query = cleaned
        final_query = cleaned

    context = retrieve_context(search_query)

    if not context:
        return "I couldn't find any relevant policy information for your question."

    user_prompt = f"Context:\n{context}\n\nQuestion: {final_query}"
    return llm.generate(SYSTEM_PROMPT, [{"role": "user", "content": user_prompt}])

def classify_intent(message: str) -> str:
    msg = message.lower()

    if any(k in msg for k in ["leaves left", "leave balance", "how many leaves", "leave balance"]):
        return "leave_balance"
    if any(k in msg for k in ["apply for leave", "apply leave", "want leave", "leave from", "request leave"]):
        return "apply_leave"
    if any(k in msg for k in ["salary slip", "payslip", "pay slip", "salary statement"]):
        return "salary_slip"
    if any(k in msg for k in ["health insurance claim", "claim process", "insurance claim", "medical claim"]):
        return "health_insurance_video"

    return "rag"

if __name__ == "__main__":
    test_queries = [
        "What is the casual leave policy?",
        "How many sick leaves do I get?",
        "What is the work from home policy?"
    ]

    for q in test_queries:
        print(f"\nQuery: {q}")
        print(f"Cleaned: {clean_query(q)}")
        print(f"Intent: {classify_intent(q)}")
        print(f"Answer: {query_rag(q)}")
