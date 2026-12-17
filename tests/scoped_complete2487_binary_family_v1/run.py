#!/usr/bin/env python3
"""Execute one complete original binary family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "07ccf48ae6219c7de6f916ec3ec6777c1269abe866b5375a2c9a251748099421"
spec = importlib.util.spec_from_file_location("complete_selected_binary2487_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
