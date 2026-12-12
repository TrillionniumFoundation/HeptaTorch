#!/usr/bin/env python3
"""Run unchanged 1656 Tensor tests with explicit fixed 1421/27-unit admission.

Only the cold-build admission function is explicitly replaced. Its source,
adapter and unchanged original controller are all bound in the returned build
receipt. No original testcase, protocol or Owner observer is modified.
"""
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2] / "tests/rankn_tensor/qualify.py"
ORIGINAL_SHA = "ad71b4a04124c06e471c2547ac589cb83160c97473c8d046d465a120f7214ba1"
SUPPORT_PINS = {
    "cases.py": "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432",
    "observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    if sys.flags.optimize or sha(ORIGINAL) != ORIGINAL_SHA:
        raise RuntimeError("requires unoptimized Python and exact original Tensor controller")
    if any(sha(ORIGINAL.with_name(name)) != digest for name, digest in SUPPORT_PINS.items()):
        raise RuntimeError("requires unchanged original Tensor recipes and physical observer")
    binding_path = HERE.parents[2] / "tests/rankn_i64_compare/build_binding.py"
    binding = module(binding_path, "fixed1421_complete27_build_admission")
    original = module(ORIGINAL, "unchanged_inherited1656_controller")

    def admit(report_path, binary):
        result = binding.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            adapter_sha256=sha(Path(__file__)), original_controller_sha256=sha(ORIGINAL),
            binding_implementation_sha256=sha(binding_path),
            original_support_sources=SUPPORT_PINS,
            alteration="only fixed source/image/27-unit/28-process cold-build admission; original tests unchanged")
        return result

    original.bind_build = admit
    original.main()


if __name__ == "__main__":
    main()
