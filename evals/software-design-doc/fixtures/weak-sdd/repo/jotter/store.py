"""Notes are Markdown files named <id>.md; the first line is the title, an optional
'tags:' line follows, then the body. An index file caches titles and tags."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

NOTES_DIR = Path(os.environ.get("JOTTER_HOME", Path.home() / ".jotter")) / "notes"


@dataclass
class Note:
    id: int
    title: str
    body: str
    tags: list[str] = field(default_factory=list)


class NoteStore:
    def __init__(self, root: Path = NOTES_DIR) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.index_path = self.root / "index.json"

    def _index(self) -> dict[str, dict]:
        if self.index_path.exists():
            return json.loads(self.index_path.read_text(encoding="utf-8"))
        return {}

    def add(self, title: str, body: str, tags: list[str]) -> Note:
        index = self._index()
        note = Note(max((int(k) for k in index), default=0) + 1, title, body, tags)
        text = f"# {title}\n" + (f"tags: {', '.join(tags)}\n" if tags else "") + f"\n{body}\n"
        (self.root / f"{note.id}.md").write_text(text, encoding="utf-8")
        index[str(note.id)] = {"title": title, "tags": tags}
        self.index_path.write_text(json.dumps(index), encoding="utf-8")
        return note

    def get(self, note_id: int) -> Note:
        lines = (self.root / f"{note_id}.md").read_text(encoding="utf-8").splitlines()
        meta = self._index()[str(note_id)]
        body_start = 3 if meta["tags"] else 2
        return Note(note_id, meta["title"], "\n".join(lines[body_start:]), meta["tags"])

    def all(self, tag: str | None = None) -> list[Note]:
        notes = [self.get(int(k)) for k in sorted(self._index(), key=int)]
        return [n for n in notes if tag is None or tag in n.tags]
