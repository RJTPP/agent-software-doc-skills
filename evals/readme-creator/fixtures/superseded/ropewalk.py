"""Work out the rope length for a mooring."""

import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--depth", type=float, required=True, help="water depth in metres")
parser.add_argument("--scope", type=float, default=5, help="rope length per metre of depth")
args = parser.parse_args()
print(f"{args.depth * args.scope:g} m")
