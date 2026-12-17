#!/usr/bin/env python3
"""Independently execute the entire original131 pure reader without native or Torch."""
import argparse
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source-root", "build", "stack-build", "records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    path = HERE / "coordinator.py"
    raw = path.read_bytes()
    helper = types.ModuleType("generator2350_independent_original_pure_derivation")
    helper.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    helper.need(path.read_bytes() == raw, "whole independent coordinator source unchanged during load")
    return helper.read_existing(args)

if __name__ == "__main__":
    raise SystemExit(main())
