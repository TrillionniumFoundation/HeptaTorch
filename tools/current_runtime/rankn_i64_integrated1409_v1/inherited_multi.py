#!/usr/bin/env python3
"""Execute every unchanged opcode152 fixture on the complete 1409 image."""
import hashlib
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/rankn_i64_multi_reduce/qualify.py"
ORIGINAL_SHA = "2f04d22326291e99fc1dd3ce90f20a483258a9aca7d9e3c22f10de023b0c445d"
BINDING_SHA = "9c8094e1c916bc6860a8f570081852dba57a20234ebadd2400cc54b72ba10410"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    if sys.flags.optimize or sha(ORIGINAL) != ORIGINAL_SHA:
        raise RuntimeError("exact unchanged multi-axis controller and unoptimized Python required")
    binding_path = HERE / "build_binding.py"
    if sha(binding_path) != BINDING_SHA:
        raise RuntimeError("exact complete 1409 build binder required")
    original = module(ORIGINAL, "unchanged_multi152_controller")
    binding = module(binding_path, "integrated1409_multi_build_binding")
    original_loader = original.module
    adapter_sha = sha(Path(__file__))

    def admit(report_path, binary):
        result = binding.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            adapter_sha256=adapter_sha, original_controller_sha256=ORIGINAL_SHA,
            binding_implementation_sha256=BINDING_SHA,
            alteration="only exact1409 complete source/tool/object/image admission; every152 fixture and assertion unchanged")
        return result

    def load(path, name):
        if path.resolve() == ORIGINAL.with_name("build_binding.py").resolve():
            return SimpleNamespace(bind_build=admit)
        return original_loader(path, name)

    original.module = load
    original.main()
    if sha(ORIGINAL) != ORIGINAL_SHA or sha(binding_path) != BINDING_SHA or sha(Path(__file__)) != adapter_sha:
        raise RuntimeError("controller or explicit admission changed during execution")


if __name__ == "__main__":
    main()
