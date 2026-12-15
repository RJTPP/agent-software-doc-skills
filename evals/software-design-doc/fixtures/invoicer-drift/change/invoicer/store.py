"""Invoices live in a local SQLite database."""

import json
import sqlite3
from pathlib import Path

from invoicer.models import Invoice

DEFAULT_PATH = Path.home() / ".invoicer" / "invoices.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS invoices (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    client TEXT NOT NULL,
    items TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    paid_on TEXT,
    created_on TEXT NOT NULL
)
"""


class Store:
    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute(SCHEMA)

    def add(self, client: str, items: list[dict], today: str) -> Invoice:
        with self.db:
            cursor = self.db.execute(
                "INSERT INTO invoices (client, items, created_on) VALUES (?, ?, ?)",
                (client, json.dumps(items), today),
            )
        return Invoice(cursor.lastrowid, client, items, created_on=today)

    def mark_paid(self, number: int, today: str) -> dict:
        with self.db:
            self.db.execute("UPDATE invoices SET status = 'paid', paid_on = ? WHERE number = ?", (today, number))
        return dict(self.db.execute("SELECT * FROM invoices WHERE number = ?", (number,)).fetchone())

    def delete_open(self, number: int) -> bool:
        with self.db:
            cursor = self.db.execute("DELETE FROM invoices WHERE number = ? AND status = 'open'", (number,))
        return cursor.rowcount == 1

    def list(self, status: str | None = None) -> list[dict]:
        query, args = "SELECT * FROM invoices", ()
        if status:
            query, args = query + " WHERE status = ?", (status,)
        return [dict(row) for row in self.db.execute(query + " ORDER BY number DESC", args)]
