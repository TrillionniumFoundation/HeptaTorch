#!/usr/bin/env python3
"""Execute one complete original binary family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "5d71a41ffbf9ffa304092bd9e689877ed0451100fc51eca2329788d48bf1926f"
spec = importlib.util.spec_from_file_location("complete_selected_binary2487_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
