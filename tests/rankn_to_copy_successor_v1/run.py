#!/usr/bin/env python3
"""Execute every original typed-copy predicate on exact logical2462 or its explicit final F64 profile."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    spec = importlib.util.spec_from_file_location("to_copy_successor_adapter", HERE / "adapter.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.runner().main()


if __name__ == "__main__":
    main()
