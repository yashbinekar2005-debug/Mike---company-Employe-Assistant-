"""Step 2: Chunking demo - Show how text is split with overlap."""
from langchain_text_splitters import RecursiveCharacterTextSplitter
import pdfplumber

text = ""
with pdfplumber.open("data/pdfs/hr_policy.pdf") as pdf:
    for page in pdf.pages:
        text += page.extract_text() + "\n"

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_text(text)

print(f"Total chunks: {len(chunks)}")
print(f"\n{'='*60}")
print("CHUNK BREAKDOWN (showing first 30 chars of each):")
print(f"{'='*60}")
for i, chunk in enumerate(chunks):
    preview = chunk[:30].replace("\n", "\\n")
    print(f"Chunk {i:2d} ({len(chunk):3d} chars): {preview}...")

print(f"\nTotal: {len(chunks)} chunks created from {len(text)} characters")
print(f"Average chunk size: {sum(len(c) for c in chunks)//len(chunks)} chars")