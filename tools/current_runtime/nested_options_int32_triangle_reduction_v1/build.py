#!/usr/bin/env python3
"""Cold-build the full2400 Int32 triangle and reduction image with every inherited source stage."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "426e75ca849d266bd9d250d373edbf06b64800d61f817619004c03781225b17f"
spec = importlib.util.spec_from_file_location("nested_int32_triangle_reduction_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_int32_triangle_reduction_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-int32-triangle-reduction-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
