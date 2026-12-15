#!/usr/bin/env python3
"""Cold-build complete2409 from the full Int32 and original public F32 ADv2 siblings."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "68914171ab9aa0d4ebffe5a1d4169c1d53baeaab9d02c22b6fafb7cfc8937b56"
spec = importlib.util.spec_from_file_location("nested_int32_public_ad_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("nested_int32_public_ad_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-nested-int32-public-ad-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
