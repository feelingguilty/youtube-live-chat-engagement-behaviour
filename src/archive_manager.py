import sqlite3
import json
from datetime import datetime

class ArchiveManager:
    def __init__(self, db_path: str = "stream_archive.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME,
                    summary TEXT,
                    is_highlight BOOLEAN,
                    highlight_reason TEXT,
                    trending_topics TEXT,
                    key_moments TEXT,
                    streamer_patterns TEXT,
                    metadata TEXT,
                    chat_context TEXT
                )
            """)

    def add_segment(self, analysis: dict, chat_context: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO segments (
                    timestamp, summary, is_highlight, highlight_reason, 
                    trending_topics, key_moments, streamer_patterns, metadata, chat_context
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                analysis.get("summary"),
                analysis.get("is_highlight"),
                analysis.get("highlight_reason"),
                json.dumps(analysis.get("trending_topics")),
                json.dumps(analysis.get("key_moments")),
                json.dumps(analysis.get("streamer_patterns")),
                json.dumps(analysis.get("metadata")),
                chat_context
            ))

    def get_full_context(self) -> str:
        """Returns a summarized string of the entire archive for context."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT summary, key_moments FROM segments ORDER BY timestamp DESC LIMIT 50")
            rows = cursor.fetchall()
            return "\n".join([f"Summary: {r[0]}\nMoments: {r[1]}" for r in rows])

    def search_highlights(self) -> list:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM segments WHERE is_highlight = 1")
            return cursor.fetchall()
