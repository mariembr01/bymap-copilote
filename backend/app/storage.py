import sqlite3, json
from datetime import datetime
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "trace.db"

def _conn():
    return sqlite3.connect(DB)

def init_db():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS offres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT, commerce TEXT, demande TEXT,
            genere TEXT, valide TEXT, status TEXT, validated_at TEXT)""")

def sauver_generation(commerce: dict, demande: str, genere: dict) -> int:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO offres (created_at, commerce, demande, genere, status) VALUES (?,?,?,?,?)",
            (datetime.now().isoformat(), json.dumps(commerce, ensure_ascii=False),
             demande, json.dumps(genere, ensure_ascii=False), "brouillon"))
        return cur.lastrowid

def sauver_validation(offre_id: int, valide: dict) -> bool:
    with _conn() as c:
        cur = c.execute(
            "UPDATE offres SET valide=?, status='validee', validated_at=? WHERE id=?",
            (json.dumps(valide, ensure_ascii=False), datetime.now().isoformat(), offre_id))
        return cur.rowcount > 0