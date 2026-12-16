#!/usr/bin/env python3
"""Execute one complete original comparison family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "df00ec5dc337547cde0088128f81e72911df4fa25c932bffcabb672e18373a17"
spec = importlib.util.spec_from_file_location("complete_selected_compare2444_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
