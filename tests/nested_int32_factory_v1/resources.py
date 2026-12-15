#!/usr/bin/env python3
"""Preserve the original resource CLI for the complete unedited count-refusal controller."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args, rest = parser.parse_known_args()
    spec = importlib.util.spec_from_file_location("nested_int32_factory_complete_entry", HERE / "adapters.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.run_entry("resource-" + args.mode, args.output, rest)


if __name__ == "__main__":
    main()
