#!/usr/bin/env python3
"""Execute all original I64 and Int32 reduction stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "814a5d9fc9941aa2cc86d9529db9c18f5b59a0ff5baef846c2b4ce8b56abd82d"
spec = importlib.util.spec_from_file_location("independent_reduction2413_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
