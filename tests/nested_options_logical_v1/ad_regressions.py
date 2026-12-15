#!/usr/bin/env python3
"""Execute the complete inherited gate with explicit nested logical2345 admission."""
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("inherit.py")
spec = importlib.util.spec_from_file_location("nestedlogical2345_complete_entry", path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
if __name__ == "__main__":
    helper.execute("ad_regressions.py", __file__)
