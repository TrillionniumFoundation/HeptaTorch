#!/usr/bin/env python3
"""Execute the twelve entire comparison stages and both original private/cold custody endpoints."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "d28c7cf797001e565f0132a743caf649232e67daeff95cf8d8abcc6cb9257315"
spec = importlib.util.spec_from_file_location("independent_compare2444_constructor", path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
