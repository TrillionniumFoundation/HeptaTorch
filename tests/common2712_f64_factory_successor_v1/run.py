#!/usr/bin/env python3
"""Run every unchanged F64 successor predicate on the actual2712 image."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
        raise ValueError("use isolated Python -I -B with assertions enabled")
    spec = importlib.util.spec_from_file_location("common2712_f64_full_runner_adapter", HERE / "adapter.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    module, unused = adapter.load()
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
