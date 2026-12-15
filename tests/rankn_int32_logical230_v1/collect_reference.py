#!/usr/bin/env python3
"""Supervise the isolated actual-Torch child and preserve both process streams."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    path = ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    spec = importlib.util.spec_from_file_location("logical230_supervisor", path)
    custody = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    custody.supervise(args.python, HERE/"reference.py", ["--wheel", args.wheel.absolute()], args.output)
    custody.need(hashlib.sha256(path.read_bytes()).hexdigest() == before, "unchanged supervising source")


if __name__ == "__main__":
    main()
