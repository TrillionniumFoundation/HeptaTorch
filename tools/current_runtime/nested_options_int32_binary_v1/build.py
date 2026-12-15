#!/usr/bin/env python3
"""Cold-build the complete2375 pair through the unshortened inherited coordinator."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "6e5ff2913159328aa43dd5817f4d332b66b882392c84b1fc47d51154b1fae821"
spec = importlib.util.spec_from_file_location("nested_int32_binary_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_int32_binary_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-int32-binary-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
