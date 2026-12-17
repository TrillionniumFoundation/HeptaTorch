#!/usr/bin/env python3
"""Replay all300 original clone predicates against every actual raw wire/Owner."""
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overlap_complete300_pure_adapter", HERE / "full_adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
scope = adapter.activate("replay", Path(__file__).resolve())
DERIVATION = scope["DERIVATION"]
main = scope["main"]
if __name__ == "__main__":
    main()
