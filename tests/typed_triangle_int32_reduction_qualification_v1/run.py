#!/usr/bin/env python3
"""Execute all original I64 and Int32 reduction stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "509776948d3c9c139c2ad4d8c08b6c68a098a6b4cc6bc010d978e6a8595fa01c"
spec = importlib.util.spec_from_file_location("independent_reduction2440_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
