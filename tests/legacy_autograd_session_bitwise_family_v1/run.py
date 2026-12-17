#!/usr/bin/env python3
"""Execute one complete bitwise family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "8bea2c3e453fcddf19fca15dac67d5c9195c6fb966050e04d1d08b38bb7f729a"
spec = importlib.util.spec_from_file_location("complete_selected_bitwise2469_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
