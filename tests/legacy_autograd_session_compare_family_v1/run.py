#!/usr/bin/env python3
"""Execute one complete original comparison family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "6f7e074678bc8356b3b30edd76ae10a176927f887263b544f73d7955cc79d87b"
spec = importlib.util.spec_from_file_location("complete_selected_compare2483_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
