#!/usr/bin/env python3
"""Run the complete300 fixed overlapping-leaf population and preserved controls."""
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("overlap_complete300_native_adapter", HERE / "full_adapter.py")
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
scope = adapter.activate("run", Path(__file__).resolve())
DERIVATION = scope["DERIVATION"]
for name in ("load", "identity", "base", "binding", "cases", "reference", "need", "Runner", "source_paths",
             "resources", "read_reference", "retained_refusal", "main"):
    globals()[name] = scope[name]
if __name__ == "__main__":
    main()
