#!/usr/bin/env python3
"""Execute all original I64 and Int32 binary stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "ff8ab372e7e54ba7d19505198665394ec1887c8d3c2b22f0b4c3b4a27d2c7deb"
spec = importlib.util.spec_from_file_location("independent_binary2440_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
