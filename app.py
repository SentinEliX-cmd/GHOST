from flask import Flask, request, jsonify
from flask_cors import CORS
from db import init_db, insert_writeup, get_all_writeups, delete_writeup, get_writeup_by_id
from embeddings import embed_text
import numpy as np
import requests

app = Flask(__name__)
CORS(app)  # Allow React frontend to call this API
init_db()

OLLAMA_URL  = "http://localhost:11434/api/generate"
GHOST_MODEL = "ghost-llm"


# ── Helpers ───────────────────────────────────────────────────────────────────

def cosine_similarity(a: list, b: list) -> float:
    a, b = np.array(a), np.array(b)
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    if norm == 0:
        return 0.0
    return float(np.dot(a, b) / norm)


def generate_answer(question: str, chunks: list) -> str:
    """Pass retrieved chunks + question to ghost-llm and get a synthesized answer."""
    context = "\n\n---\n\n".join([
        f"[{c['title']}] (category: {c['category']}, score: {c['score']})\n{c['content']}"
        for c in chunks
    ])

    prompt = f"""You have been given the following relevant CTF writeups from your knowledge base:

{context}

---

Question: {question}

Using the writeups above as reference, answer the question with specific techniques, commands, or steps where applicable."""

    try:
        response = requests.post(OLLAMA_URL, json={
            "model": GHOST_MODEL,
            "prompt": prompt,
            "stream": False
        }, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "No response generated.")
    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running."
    except Exception as e:
        return f"Error generating answer: {str(e)}"


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "GHOST is alive 👻", "version": "2.0"})


@app.route('/ingest', methods=['POST'])
def ingest():
    """
    Ingest a CTF writeup into GHOST.
    Body: { title, content, tags (optional), category (optional) }
    """
    data = request.get_json()
    title    = data.get('title', 'Untitled').strip()
    content  = data.get('content', '').strip()
    tags     = data.get('tags', '')
    category = data.get('category', '')   # e.g. forensics, web, pwn, crypto, re

    if not content:
        return jsonify({"error": "content is required"}), 400

    try:
        embedding = embed_text(content)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503

    row_id = insert_writeup(title, content, tags, category, embedding)
    return jsonify({"status": "ingested", "id": row_id, "title": title}), 201


@app.route('/query', methods=['POST'])
def query():
    """
    Query GHOST with a natural language question.
    Body: { question, top_k (optional, default 3) }
    Returns the most relevant writeups ranked by cosine similarity.
    """
    data     = request.get_json()
    question = data.get('question', '').strip()
    top_k    = int(data.get('top_k', 3))

    if not question:
        return jsonify({"error": "question is required"}), 400

    try:
        query_embedding = embed_text(question)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503

    all_docs = get_all_writeups()
    if not all_docs:
        return jsonify({"results": [], "message": "No writeups ingested yet."})

    scored = []
    for doc in all_docs:
        score = cosine_similarity(query_embedding, doc['embedding'])
        scored.append({
            "id":       doc['id'],
            "title":    doc['title'],
            "content":  doc['content'],
            "tags":     doc['tags'],
            "category": doc['category'],
            "score":    round(score, 4)
        })

    scored.sort(key=lambda x: x['score'], reverse=True)
    top_chunks = scored[:top_k]

    # Generate synthesized answer from retrieved chunks
    answer = generate_answer(question, top_chunks)

    return jsonify({
        "answer": answer,
        "sources": [
            {"id": c['id'], "title": c['title'], "category": c['category'], "score": c['score']}
            for c in top_chunks
        ]
    })


@app.route('/writeups', methods=['GET'])
def list_writeups():
    """List all ingested writeups (no embeddings in response)."""
    docs = get_all_writeups()
    return jsonify({
        "count": len(docs),
        "writeups": [
            {"id": d['id'], "title": d['title'], "tags": d['tags'], "category": d['category'], "created_at": d['created_at']}
            for d in docs
        ]
    })


@app.route('/writeups/<int:writeup_id>', methods=['GET'])
def get_writeup(writeup_id):
    doc = get_writeup_by_id(writeup_id)
    if not doc:
        return jsonify({"error": "Writeup not found"}), 404
    return jsonify(doc)


@app.route('/writeups/<int:writeup_id>', methods=['DELETE'])
def remove_writeup(writeup_id):
    deleted = delete_writeup(writeup_id)
    if not deleted:
        return jsonify({"error": "Writeup not found"}), 404
    return jsonify({"status": "deleted", "id": writeup_id})


# ── Entry ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print("👻 GHOST RAG Backend starting on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)