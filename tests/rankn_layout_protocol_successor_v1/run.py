#!/usr/bin/env python3
"""Run unchanged1692 chained-layout predicates on exact composed2506."""
import argparse
import importlib.util
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source-admission", type=Path, required=True)
    args, remaining = parser.parse_known_args()
    path = Path(__file__).with_name("adapter.py")
    spec = importlib.util.spec_from_file_location("layout_successor_native_adapter", path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    native = adapter.native_module(args.source_admission)
    sys.argv = [sys.argv[0], *remaining]
    native.main()


if __name__ == "__main__":
    main()
