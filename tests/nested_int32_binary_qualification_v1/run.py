#!/usr/bin/env python3
"""Execute all original I64 and Int32 binary stages with complete private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "346d6022035fc52b228972dc9f5081d8f278916afa37a3fcbf54e2b762e2788d"
spec = importlib.util.spec_from_file_location("independent_binary2375_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
