import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import chromadb
import anthropic
from ingest import extract_text_chunks

load_dotenv()

app = FastAPI(title="Doc Chat API")
claude = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class AskRequest(BaseModel):
    question: str

class AskResponse(BaseModel):
    answer: str
    chunks_used: int

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    # Only allow PDF and txt
    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "txt"]:
        raise HTTPException(status_code=400, detail="Only PDF and TXT files supported")

    # Save the file to disk
    file_path = f"{UPLOAD_DIR}/{file.filename}"
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Chunk and embed into ChromaDB
    chunks = extract_text_chunks(file_path)

    client = chromadb.PersistentClient(path="./chroma_db")
    try:
        client.delete_collection("documents")
    except:
        pass
    collection = client.create_collection("documents")

    for i, chunk in enumerate(chunks):
        collection.add(documents=[chunk], ids=[f"chunk_{i}"])

    return {"message": f"Uploaded and indexed {file.filename}", "chunks": len(chunks)}

@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    client = chromadb.PersistentClient(path="./chroma_db")

    try:
        collection = client.get_collection("documents")
    except:
        raise HTTPException(status_code=400, detail="No document uploaded yet. Call /upload first.")

    results = collection.query(query_texts=[request.question], n_results=2)
    chunks = results["documents"][0]
    context = "\n\n---\n\n".join(chunks)

    response = claude.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"""Answer the question using only the context below.
If the answer isn't in the context, say "I don't see that in the document."

CONTEXT:
{context}

QUESTION: {request.question}"""
        }]
    )

    return AskResponse(
        answer=response.content[0].text,
        chunks_used=len(chunks)
    )