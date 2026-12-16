#!/usr/bin/env python3
"""Run all original1692 actual chained-layout recipes through migrated native60021."""
import importlib.util
from pathlib import Path


def main():
    path = Path(__file__).with_name("adapter.py")
    spec = importlib.util.spec_from_file_location("layout60021_native_adapter", path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.native_module().main()


if __name__ == "__main__":
    main()
