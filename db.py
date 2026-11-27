import json
import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path(__file__).parent / "history.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transcriptions (
                id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                duration REAL,
                timestamp INTEGER NOT NULL
            )
        """)
        conn.commit()


def save(text: str, duration: float) -> dict:
    import time
    item = {
        "id": str(uuid.uuid4()),
        "text": text,
        "duration": round(duration, 2),
        "timestamp": int(time.time() * 1000),
    }
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO transcriptions (id, text, duration, timestamp) VALUES (?, ?, ?, ?)",
            (item["id"], item["text"], item["duration"], item["timestamp"]),
        )
        conn.commit()
    return item


def get_recent(limit: int = 5) -> list[dict]:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, text, duration, timestamp FROM transcriptions ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"id": r[0], "text": r[1], "duration": r[2], "timestamp": r[3]} for r in rows]


def build_voice_prompt(custom_vocab: list[str]) -> str:
    """Build a Whisper prompt from custom vocab + recent transcription words."""
    recent = get_recent(20)
    # Extract unique words from recent transcriptions (3+ chars, not common stopwords)
    stopwords = {"the", "and", "for", "are", "but", "not", "you", "all", "any", "can", "her",
                 "was", "one", "our", "out", "day", "get", "has", "him", "his", "how", "its",
                 "may", "new", "now", "old", "see", "two", "way", "who", "boy", "did", "man"}
    learned_words = set()
    for item in recent:
        for word in item["text"].split():
            clean = word.strip(".,!?;:\"'").lower()
            if len(clean) >= 3 and clean not in stopwords:
                learned_words.add(word.strip(".,!?;:\"'"))

    all_terms = list(custom_vocab) + [w for w in learned_words if w not in custom_vocab]
    prompt = ", ".join(all_terms[:50])  # Whisper prompt limit
    return prompt


def get_latest() -> dict | None:
    items = get_recent(1)
    return items[0] if items else None
