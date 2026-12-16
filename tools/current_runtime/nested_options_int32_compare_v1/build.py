#!/usr/bin/env python3
"""Cold-build the complete2444 private Int32 comparison successor twice."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "461094aa8ed4f6acba12b36d50fabc2bc6dfd34a201bbf709826921083441cc0"
spec = importlib.util.spec_from_file_location("int32compare2444_whole_cold_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("int32compare2444_whole_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-int32compare2444-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
