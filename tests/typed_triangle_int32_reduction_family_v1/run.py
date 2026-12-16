#!/usr/bin/env python3
"""Execute one complete original reduction family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "6eefbabaf7ddbb543e41d5e113c74ae0d15ff4e19c02544ff47e4dceabe82bd3"
spec = importlib.util.spec_from_file_location("complete_selected_reduction2440_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
