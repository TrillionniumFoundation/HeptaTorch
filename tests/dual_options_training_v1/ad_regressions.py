#!/usr/bin/env python3
"""Execute the entire frozen predecessor entry with explicit combined-image admission."""
import hashlib
import importlib.util
from pathlib import Path

_path = Path(__file__).resolve().with_name("inherit.py")
_raw = _path.read_bytes()
assert hashlib.sha256(_raw).hexdigest() == "6b63efc729874c29a9f2574350bc9f391967161d9e96c49b2eb3b042d9928485"
_spec = importlib.util.spec_from_file_location("dual_options_inherited_entry", _path)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
if __name__ == "__main__":
    _module.execute("ad_regressions.py", __file__)
