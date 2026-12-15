#!/usr/bin/env python3
"""Cold-build the complete nested+dual+training source through the full inherited driver."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e6a1b7bf8a191d05fe44977f2a6df67d54efc08f7ab6f255e10e83cc14551ef9"
spec = importlib.util.spec_from_file_location("nested_dual_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_dual_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-driver", "exec", dont_inherit=True, optimize=0), module.__dict__)
if __name__ == "__main__":
    module.main()
