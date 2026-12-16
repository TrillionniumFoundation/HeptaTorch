#!/usr/bin/env python3
"""Run all original retained8 cases against the actual repaired common image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("retained_layout_native_source_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

if __name__ == "__main__":
    adapter.native().main()
