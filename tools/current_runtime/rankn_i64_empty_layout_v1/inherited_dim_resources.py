#!/usr/bin/env python3
"""Repeat the unchanged actual151 OOM/recovery gate on explicit1396."""
import hashlib
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/rankn_i64_dim_reduce/resources.py"
ORIGINAL_SHA = "b22e908ff050996e59852f041ce7a17f33a2ecd2e2027368ca2b3cac9b6e80c6"
QUALIFIER = ORIGINAL.with_name("qualify.py")
QUALIFIER_SHA = "9af47ef33091020d11f2eb7bae0476069c31d98e1bd8e2c048b0190fdb3ea7a7"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    if sys.flags.optimize or sha(ORIGINAL) != ORIGINAL_SHA or sha(QUALIFIER) != QUALIFIER_SHA:
        raise RuntimeError("exact unchanged151 resource controller and qualifier required")
    binding_path = HERE / "build_binding.py"
    binding = module(binding_path, "dimension_resource1396_build_admission")
    original = module(ORIGINAL, "unchanged_dimension_resource_controller")
    original_loader = original.module

    def admit(report_path, binary):
        result = binding.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            adapter_sha256=sha(Path(__file__)), original_resource_controller_sha256=sha(ORIGINAL),
            original_dimension_controller_sha256=sha(QUALIFIER), binding_implementation_sha256=sha(binding_path),
            alteration="only exact1396 complete build admission; all151 OOM/recovery commands and assertions unchanged")
        return result

    def load(path, name):
        result = original_loader(path, name)
        if path.resolve() == QUALIFIER.resolve():
            result.binder = SimpleNamespace(bind_build=admit)
        return result

    original.module = load
    original.main()


if __name__ == "__main__":
    main()
