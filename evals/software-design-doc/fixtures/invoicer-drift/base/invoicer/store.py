"""Invoices live in one human-readable JSON file."""

import json
from dataclasses import asdict
from pathlib import Path

from invoicer.models import Invoice

DEFAULT_PATH = Path.home() / ".invoicer" / "invoices.json"


class Store:
    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = path

    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, rows: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def add(self, client: str, items: list[dict], today: str) -> Invoice:
        rows = self._load()
        invoice = Invoice(len(rows) + 1, client, items, created_on=today)
        rows.append(asdict(invoice))
        self._save(rows)
        return invoice

    def mark_paid(self, number: int, today: str) -> dict:
        rows = self._load()
        row = rows[number - 1]
        row["status"], row["paid_on"] = "paid", today
        self._save(rows)
        return row

    def list(self) -> list[dict]:
        return sorted(self._load(), key=lambda row: row["number"], reverse=True)
