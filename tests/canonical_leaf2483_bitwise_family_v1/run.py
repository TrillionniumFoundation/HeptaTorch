#!/usr/bin/env python3
"""Execute one complete bitwise family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "cade7f5f73f7d2d65e3856edfc58c00bf7a240fc817de18f7cf5e813dbfc8c08"
spec = importlib.util.spec_from_file_location("complete_selected_bitwise2469_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
