#!/usr/bin/env python3
"""Execute every fixed Bool/I64 case and the complete original Owner controls."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bool_bitwise_whole_coordinator", HERE / "coordinator.py")
adapter = importlib.util.module_from_spec(spec); spec.loader.exec_module(adapter)
original = adapter.load()
DERIVATION = original.DERIVATION
native, binder, control, domain = original.native, original.binder, original.control, original.domain
s, cases, read_reference, main = original.s, original.cases, original.read_reference, original.main

if __name__ == "__main__":
    main()
