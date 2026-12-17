#!/usr/bin/env python3
"""Execute one complete original reduction family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "02478ae95332e1dfb33a799d801c75f794ea237aee0fdeb0e67d7079afefb28e"
spec = importlib.util.spec_from_file_location("complete_selected_reduction2483_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
