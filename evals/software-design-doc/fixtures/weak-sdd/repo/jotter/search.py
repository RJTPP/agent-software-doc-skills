"""Case-insensitive substring search over titles and bodies, ranked by match count."""

from jotter.store import Note


def search(notes: list[Note], query: str) -> list[Note]:
    needle = query.lower()
    scored = []
    for note in notes:
        hits = note.title.lower().count(needle) * 2 + note.body.lower().count(needle)
        if hits:
            scored.append((hits, note))
    return [note for _, note in sorted(scored, key=lambda pair: -pair[0])]
