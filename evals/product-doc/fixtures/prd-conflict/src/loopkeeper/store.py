"""Local storage for habits and check-ins."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

DATA_FILE = Path.home() / ".loopkeeper.json"


def load(path: Path = DATA_FILE) -> dict[str, list[str]]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save(data: dict[str, list[str]], path: Path = DATA_FILE) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def add(name: str, path: Path = DATA_FILE) -> None:
    data = load(path)
    data.setdefault(name, [])  # duplicate names are silently accepted
    save(data, path)


def done(name: str, path: Path = DATA_FILE) -> None:
    data = load(path)
    data.setdefault(name, []).append(dt.date.today().isoformat())
    save(data, path)


def kept_last_week(dates: list[str]) -> int:
    today = dt.date.today()
    window = {(today - dt.timedelta(days=i)).isoformat() for i in range(7)}
    return len(window & set(dates))
