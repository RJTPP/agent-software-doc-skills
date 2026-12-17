"""Print one performer's lines from a plain-text scene."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--role", required=True)
    args = parser.parse_args()
    for line in args.scene.read_text(encoding="utf-8").splitlines():
        role, separator, text = line.partition(":")
        if separator and role.strip().casefold() == args.role.casefold():
            print(text.strip())


if __name__ == "__main__":
    main()
