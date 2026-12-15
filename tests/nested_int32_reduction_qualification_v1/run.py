#!/usr/bin/env python3
"""Execute all original I64 and Int32 reduction stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "07541e0a5368c6cbaf34c69591075e8d7f0eba461952f83dad9ead87443f03fc"
spec = importlib.util.spec_from_file_location("independent_reduction2400_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
