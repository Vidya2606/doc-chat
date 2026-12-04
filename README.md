# doc-chat

Ask questions about any PDF or text file using AI. Built with ChromaDB (vector search) + Claude.

## How it works

1. **Ingest** — reads your document, splits it into chunks, embeds each chunk, stores in a local vector database
2. **Ask** — embeds your question, finds the most relevant chunks, sends them to Claude for an answer

This is the RAG pattern (Retrieval-Augmented Generation) — the foundation of most AI document tools.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:
```
ANTHROPIC_API_KEY=your-key-here
```

## Usage

**Step 1 — ingest your document:**
```bash
python ingest.py /path/to/your/file.pdf
python ingest.py /path/to/your/file.txt
```

**Step 2 — ask questions:**
```bash
python ask.py "What are the main topics covered?"
python ask.py "Summarize the key points"
```

## Supported formats
- PDF (`.pdf`)
- Plain text (`.txt`)

## Stack
- [ChromaDB](https://www.trychroma.com/) — local vector database
- [Anthropic Claude](https://www.anthropic.com/) — answer generation
- [pypdf](https://pypdf.readthedocs.io/) — PDF text extraction# test
