import os
import sys
import chromadb
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()

def ask(question: str):
    # Connect to the existing ChromaDB
    chroma = chromadb.PersistentClient(path="./chroma_db")
    collection = chroma.get_collection("documents")

    # Find the 3 most relevant chunks
    results = collection.query(
        query_texts=[question],
        n_results=2
    )
    
    chunks = results["documents"][0]
    context = "\n\n---\n\n".join(chunks)
    
    print(f"\nFound {len(chunks)} relevant chunks. Asking Claude...\n")

    # Ask Claude with only the relevant chunks as context
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"""Answer the question using only the context below. 
If the answer isn't in the context, say "I don't see that in the document."

CONTEXT:
{context}

QUESTION: {question}"""
        }]
    )
    
    print("Answer:", response.content[0].text)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python ask.py "your question here"')
        sys.exit(1)
    ask(" ".join(sys.argv[1:]))