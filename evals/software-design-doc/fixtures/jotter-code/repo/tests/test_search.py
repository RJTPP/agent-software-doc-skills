from jotter.search import search
from jotter.store import Note


def test_more_matches_rank_first():
    notes = [Note(1, "Groceries", "buy milk"), Note(2, "Milk recipes", "milk pudding, warm milk")]
    assert [n.id for n in search(notes, "milk")] == [2, 1]


def test_no_match_returns_empty():
    assert search([Note(1, "A", "b")], "zzz") == []
