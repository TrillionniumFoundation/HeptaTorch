#!/usr/bin/env python3
"""Execute the completely invertible dual-options2307 build coordinator."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
path = HERE / "derive.py"
raw = path.read_bytes()
spec = importlib.util.spec_from_file_location("dual_options_builder_derivation", path)
module = importlib.util.module_from_spec(spec)
exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
body, proof = module.derive()
namespace = dict(__name__=__name__, __file__=__file__, COORDINATOR_DERIVATION=proof)
exec(compile(body, str(Path(__file__).resolve()) + ":complete-derived-builder", "exec",
             dont_inherit=True, optimize=0), namespace)
assert path.read_bytes() == raw, "complete builder derivation unchanged"
