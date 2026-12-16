#!/usr/bin/env python3
"""Execute one complete original reduction family with all private and cold custody."""
import hashlib
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("derive.py")
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "0205857b9e4b93c2d5dc82fc6a25d7a283288ab388eed55fbbce55881d238047"
spec = importlib.util.spec_from_file_location("complete_selected_reduction2483_family_constructor",path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
assert path.read_bytes() == raw
if __name__ == "__main__":
    helper.execute(__file__)
