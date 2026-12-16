#!/usr/bin/env python3
"""Execute one complete bitwise family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e31c414de20f3773484b0a8324d5048142c153e4c6ac9d5dda37c59a5b413cbf"
spec = importlib.util.spec_from_file_location("complete_selected_bitwise2469_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
