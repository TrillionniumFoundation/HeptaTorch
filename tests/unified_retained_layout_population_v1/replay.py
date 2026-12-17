#!/usr/bin/env python3
"""Consume every original240 request, response and complete physical Owner."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("layout240_pure_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.replay().main()
