#!/usr/bin/env python3
"""Execute one complete bitwise family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "01d427e2245a2174d1dd2350274aefc2a3993f58a9741e9f1432c4200f43ff91"
spec = importlib.util.spec_from_file_location("complete_selected_bitwise2469_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
