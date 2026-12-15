import argparse

from jotter.search import search
from jotter.store import NoteStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="jotter")
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("title")
    add.add_argument("body")
    add.add_argument("--tag", action="append", default=[])
    lst = sub.add_parser("list")
    lst.add_argument("--tag")
    find = sub.add_parser("search")
    find.add_argument("query")
    show = sub.add_parser("show")
    show.add_argument("id", type=int)
    args = parser.parse_args(argv)

    store = NoteStore()
    if args.command == "add":
        if not args.title.strip():
            parser.error("a note needs a title")
        print(store.add(args.title, args.body, args.tag).id)
    elif args.command == "list":
        for note in store.all(args.tag):
            print(f"{note.id}\t{note.title}")
    elif args.command == "search":
        for note in search(store.all(), args.query):
            print(f"{note.id}\t{note.title}")
    elif args.command == "show":
        note = store.get(args.id)
        print(f"{note.title}\n\n{note.body}")
    return 0
