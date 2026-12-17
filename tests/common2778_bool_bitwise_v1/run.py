#!/usr/bin/env python3
"""Run all frozen465 cases against the actual common2778 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("common2778_bool_whole_derivation", HERE / "derive.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
original = adapter.load_native()
DERIVATION = original.DERIVATION
native, binder, control, domain = original.native, original.binder, original.control, original.domain
s, cases, read_reference, main = original.s, original.cases, original.read_reference, original.main

if __name__ == "__main__":
    main()
