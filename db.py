import sqlite3
import json

DB_PATH = "ghost.db"

def init_db():
    """Initialize the SQLite database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS writeups (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT NOT NULL,
            content   TEXT NOT NULL,
            tags      TEXT DEFAULT '',
            category  TEXT DEFAULT '',
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_writeup(title: str, content: str, tags: str, category: str, embedding: list) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        'INSERT INTO writeups (title, content, tags, category, embedding) VALUES (?, ?, ?, ?, ?)',
        (title, content, tags, category, json.dumps(embedding))
    )
    row_id = c.lastrowid
    conn.commit()
    conn.close()
    return row_id

def get_all_writeups() -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, title, content, tags, category, embedding, created_at FROM writeups')
    rows = c.fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "title": r[1],
            "content": r[2],
            "tags": r[3],
            "category": r[4],
            "embedding": json.loads(r[5]),
            "created_at": r[6]
        }
        for r in rows
    ]

def delete_writeup(writeup_id: int) -> bool:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM writeups WHERE id = ?', (writeup_id,))
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def get_writeup_by_id(writeup_id: int) -> dict | None:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, title, content, tags, category, created_at FROM writeups WHERE id = ?', (writeup_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "title": row[1], "content": row[2], "tags": row[3], "category": row[4], "created_at": row[5]}
    return None
