#!/usr/bin/env python3
"""Cold-build the complete2380 pair through the unshortened inherited coordinator."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "3c97ed1152df6c3556b75e91bca5bf8b917cbcbb2583fc3acf5f4c8023f2fbc6"
spec = importlib.util.spec_from_file_location("nested_triangle_ad_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_triangle_ad_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-triangle-ad-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
