#!/usr/bin/env python3
"""Execute every new rank5..64 retained-layout recipe on exact common2699."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("layout240_native_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.native().main()
