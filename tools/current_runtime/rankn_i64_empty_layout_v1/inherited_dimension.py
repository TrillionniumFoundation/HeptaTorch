#!/usr/bin/env python3
"""Run the unchanged complete opcode151 matrix on the explicit1396 candidate."""
import hashlib
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/rankn_i64_dim_reduce/qualify.py"
ORIGINAL_SHA = "9af47ef33091020d11f2eb7bae0476069c31d98e1bd8e2c048b0190fdb3ea7a7"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    if sys.flags.optimize or sha(ORIGINAL) != ORIGINAL_SHA:
        raise RuntimeError("exact unchanged151 controller and unoptimized Python required")
    original = module(ORIGINAL, "unchanged_dimension151_controller")
    binding_path = HERE / "build_binding.py"
    binding = module(binding_path, "dimension1396_build_admission")

    def admit(report_path, binary):
        result = binding.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            adapter_sha256=sha(Path(__file__)), original_controller_sha256=sha(ORIGINAL),
            binding_implementation_sha256=sha(binding_path),
            alteration="only exact1396 complete build admission; every151 testcase and observation assertion unchanged")
        return result

    original.binder = SimpleNamespace(bind_build=admit)
    original.main()


if __name__ == "__main__":
    main()
