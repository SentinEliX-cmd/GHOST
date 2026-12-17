# 👻 GHOST RAG Backend v2.0

CTF knowledge base powered by Flask + SQLite + Ollama embeddings.

## Setup

```bash
# 1. Pull the embedding model
ollama pull nomic-embed-text

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run GHOST
python app.py
```

Backend runs at `http://localhost:5000`

---

## API Endpoints

### Health check
```
GET /health
```

### Ingest a writeup
```
POST /ingest
{
  "title": "picoCTF - buffer overflow 1",
  "content": "Challenge involved a stack buffer overflow...",
  "tags": "pwn, buffer overflow, ret2win",
  "category": "pwn"
}
```

### Query GHOST
```
POST /query
{
  "question": "how do I exploit a stack buffer overflow?",
  "top_k": 3
}
```

### List all writeups
```
GET /writeups
```

### Get a specific writeup
```
GET /writeups/<id>
```

### Delete a writeup
```
DELETE /writeups/<id>
```

---

## Categories
Use consistent category names for better filtering later:
- `pwn` — binary exploitation
- `web` — web exploitation  
- `forensics` — digital forensics
- `crypto` — cryptography
- `re` — reverse engineering
- `misc` — miscellaneous

---

## Architecture
```
React Frontend
     │
     ▼
Flask API (app.py)
     │
     ├── SQLite (ghost.db)  ← stores writeups + embeddings
     └── Ollama (nomic-embed-text) ← generates embeddings
```
