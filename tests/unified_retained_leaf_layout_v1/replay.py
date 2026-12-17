#!/usr/bin/env python3
"""Replay all original retained8 predicates and every whole physical Owner."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("retained_layout_pure_source_adapter", HERE / "adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

if __name__ == "__main__":
    adapter.replay().main()
