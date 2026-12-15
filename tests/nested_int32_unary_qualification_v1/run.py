#!/usr/bin/env python3
"""Execute all original I64 and Int32 unary stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "a3bc05c89d86daff4e2f1d70946268dc9b795993eef55325782b1b8151b53e20"
spec = importlib.util.spec_from_file_location("independent_unary2371_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
