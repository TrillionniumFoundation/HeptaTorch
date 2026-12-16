#!/usr/bin/env python3
"""Cold-build the complete2461 direct raw16 leaf-layout successor twice."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035"
spec = importlib.util.spec_from_file_location("direct_layout2461_whole_cold_builder_derivation", path)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
source, proof = adapter.derive()
module = types.ModuleType("direct_layout2461_whole_cold_builder")
module.__file__ = str(Path(__file__).resolve())
module.COORDINATOR_DERIVATION = proof
exec(compile(source, str(path) + ":complete-direct-layout2461-driver", "exec",
             dont_inherit=True, optimize=0), module.__dict__)
assert path.read_bytes() == raw
if __name__ == "__main__":
    module.main()
