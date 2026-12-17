#!/usr/bin/env python3
"""Execute240 complete cases with the full captured actual-warning profile."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("layout240_warning_native", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.native().main()
