#!/usr/bin/env python3
"""Execute the admitted original Sum32 binding with its explicit2269 binding."""
import importlib.util
from pathlib import Path


def _bootstrap():
    path = Path(__file__).resolve().parent / "derive.py"
    spec = importlib.util.spec_from_file_location("owned2269_sum32_binding_derivation", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    body, proof, original = module.derive("binding")
    globals().update(DERIVATION_FILE=path, DERIVATION_PROOF=proof, DERIVED_ORIGINAL_PATH=original)
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), globals())


_bootstrap()
