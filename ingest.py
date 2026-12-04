import os
import sys
import chromadb
from pypdf import PdfReader
from dotenv import load_dotenv

load_dotenv()

def extract_text_chunks(file_path: str, chunk_size: int = 500) -> list[str]:
    ext = file_path.lower().split(".")[-1]
    
    if ext == "pdf":
        reader = PdfReader(file_path)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
    
    elif ext == "txt":
        with open(file_path, "r", encoding="utf-8") as f:
            full_text = f.read()
    
    else:
        raise ValueError(f"Unsupported file type: .{ext}  (supported: pdf, txt)")
    
    # Split into overlapping chunks — same logic regardless of format
    words = full_text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - 50):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks

def ingest(file_path: str):
    print(f"Reading {file_path}...")
    chunks = extract_text_chunks(file_path)
    print(f"Split into {len(chunks)} chunks")

    client = chromadb.PersistentClient(path="./chroma_db")
    
    # Delete collection if it exists (fresh start)
    try:
        client.delete_collection("documents")
    except:
        pass
    
    collection = client.create_collection("documents")

    print("Embedding and storing chunks...")
    for i, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk],
            ids=[f"chunk_{i}"]
        )
    
    print(f"Done! Stored {len(chunks)} chunks in ChromaDB.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <path-to-pdf>")
        sys.exit(1)
    ingest(sys.argv[1])