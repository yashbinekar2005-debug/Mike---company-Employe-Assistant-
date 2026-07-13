"""Step 1: PDF extraction demo - Extract text and show structure."""
import pdfplumber
import os

pdf_path = "data/pdfs/hr_policy.pdf"

if not os.path.exists(pdf_path):
    print(f"PDF not found at {pdf_path}")
    print("Place your HR policy PDF at this path and re-run.")
    exit(1)

text = ""
with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        text += page.extract_text() + "\n"

print(f"Total pages: {len(pdf.pages)}")
print(f"Total characters: {len(text)}")
print(f"Total words: {len(text.split())}")
print(f"\nFirst 500 characters:\n{'-'*40}")
print(text[:500])
print(f"\nLast 500 characters:\n{'-'*40}")
print(text[-500:])