#!/usr/bin/env python3
"""Execute one complete original comparison family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "21e58b2cad3c3db0a212421f6f2e1d2c9f39fb5ce027763de575130fb2df4013"
spec = importlib.util.spec_from_file_location("complete_selected_compare2483_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
