#!/usr/bin/env python3
"""Cold-build the whole2468 union twice after the exact two-dead-block correction."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "a54916a2c7c5ab91d7f34b2c0cf35e88965fd71a1db9cf8e27733589f6d441d8"
spec = importlib.util.spec_from_file_location("bitwise2468_whole_cold_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("bitwise2468_whole_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-direct-compare-bitwise-CFG2468-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
