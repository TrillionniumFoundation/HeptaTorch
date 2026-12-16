#!/usr/bin/env python3
"""Execute one complete original binary family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "c8c011cf9271a5242b0369668be399e8e90ab1564eb40190fd0f28bf40bb1476"
spec = importlib.util.spec_from_file_location("complete_selected_binary2440_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
