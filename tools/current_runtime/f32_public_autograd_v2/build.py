#!/usr/bin/env python3
"""Cold-build explicit F32 public AD version2 through the complete inherited coordinator."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "3e9b9aad600eaf4a57fc2e091a3a59482a463d686e888af3d74fe01a0f67c23e"
spec = importlib.util.spec_from_file_location("f32_public_ad_v2_complete_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("f32_public_ad_v2_complete_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-F32-public-AD-v2-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
