#!/usr/bin/env python3
"""Cold-build the complete2366 pair through the unshortened inherited coordinator."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "8d0782df4e0bea486622d572308797e2473874ba8a48846b91d2ecc15a3618b4"
spec = importlib.util.spec_from_file_location("nested_triangle_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_triangle_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-triangle-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
