#!/usr/bin/env python3
"""Run all original97 cases and every control with a named protocol profile."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--profile", choices=("original", "successor"), required=True)
    arguments, remainder = parser.parse_known_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "all original assertions under an isolated interpreter")
    b.need("--local-observed-oracle" not in remainder, "all eleven original strict provenance checks are required")
    gate, unused = derive.load(b.Context(arguments.context), arguments.profile)
    sys.argv[1:] = remainder
    return gate.main()


if __name__ == "__main__":
    raise SystemExit(main())
