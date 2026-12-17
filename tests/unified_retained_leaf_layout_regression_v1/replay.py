#!/usr/bin/env python3
"""Replay every original731 case, request, response, Owner and EOF on2699."""
import importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("common2699_pure731_adapter", Path(__file__).with_name("adapter.py"))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == "__main__":
    adapter.replay_main()
