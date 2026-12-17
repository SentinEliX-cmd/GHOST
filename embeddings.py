import requests

OLLAMA_URL = "http://localhost:11434/api/embed"
EMBED_MODEL = "nomic-embed-text-v2-moe"

def embed_text(text: str) -> list[float]:
    """Send text to Ollama and get back an embedding vector."""
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": EMBED_MODEL,
            "input": text
        }, timeout=120)
        response.raise_for_status()
        return response.json()["embeddings"][0]
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Ollama is not running. Start it with: ollama serve")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Ollama error: {e}. Pull the model with: ollama pull nomic-embed-text")
