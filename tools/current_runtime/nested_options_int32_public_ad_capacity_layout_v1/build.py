#!/usr/bin/env python3
"""Cold-build the complete2413 capacity and private binary layout source twice."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "fc66bd4f190d2fdb4c8b7be5dff90042334074161c7642f759f6be79ed5a7a3c"
spec = importlib.util.spec_from_file_location("layout2413_whole_cold_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("layout2413_whole_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-capacity-layout2413-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
