#!/usr/bin/env python3
"""Cold-build the complete2469 operand-layout, comparison and bitwise union twice."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "f77a3ebbf56dd54112bb4001b00e6f1217d67d3eb9ca4fbbfa0b9e285a19c601"
spec = importlib.util.spec_from_file_location("ieee2469_whole_cold_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("ieee2469_whole_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-direct-ieee-compare-bitwise2469-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
