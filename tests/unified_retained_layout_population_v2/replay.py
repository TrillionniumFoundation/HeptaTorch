#!/usr/bin/env python3
"""Replay every240 native frame and Owner with complete actual-warning custody."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("layout240_warning_pure", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.replay().main()
