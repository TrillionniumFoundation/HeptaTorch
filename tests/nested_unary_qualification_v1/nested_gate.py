#!/usr/bin/env python3
"""Execute complete mixed88 numerical and raw-replay predicates on the nested2330 image."""
import importlib.util
from pathlib import Path

path = Path(__file__).resolve().with_name("gate_derivation.py")
spec = importlib.util.spec_from_file_location("nested2330_mixed_gate", path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
if __name__ == "__main__":
    helper.execute(__file__)
