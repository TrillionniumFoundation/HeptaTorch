#!/usr/bin/env python3
"""Execute one complete bitwise family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "095f0d5ea00485d4e59204b4a4f7c42074de4221bc408d2a9e43c57929418325"
spec = importlib.util.spec_from_file_location("complete_selected_bitwise2469_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
