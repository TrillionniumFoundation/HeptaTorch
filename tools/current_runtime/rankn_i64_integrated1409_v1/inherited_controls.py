#!/usr/bin/env python3
"""Run unchanged finite controls against the complete fixed 1409 image.

Only exact native build admission changes. Original requests, references,
numerical assertions and transactional observations remain unchanged.
"""
import hashlib
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BINDING_SHA = "9c8094e1c916bc6860a8f570081852dba57a20234ebadd2400cc54b72ba10410"
GATES = {
    "dimension-resources": (
        "tests/rankn_i64_dim_reduce/resources.py",
        "b22e908ff050996e59852f041ce7a17f33a2ecd2e2027368ca2b3cac9b6e80c6"),
    "multi-controls": (
        "tests/rankn_i64_multi_reduce/controls.py",
        "fb4a318ae3b15957a6f78249f1e85f41a5c5ac83ba43a16394c7011f669fec51"),
    "empty": (
        "tools/current_runtime/rankn_i64_empty_layout_v1/qualify.py",
        "dcaad153ed101fbb226b80c54bcf918a68f5e63e9436a0787e41b16bae2e6446"),
    "empty-extra": (
        "tools/current_runtime/rankn_i64_empty_layout_v1/qualify_extra.py",
        "259914697d1fa8da29193be9297ff0cbf4f845d0a3079db4e98470ce5915e093"),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    if sys.flags.optimize:
        raise RuntimeError("unoptimized Python required")
    if len(sys.argv) < 2 or sys.argv[1] not in GATES:
        raise SystemExit("first argument must be one of: " + ", ".join(GATES))
    gate = sys.argv.pop(1)
    relative, expected = GATES[gate]
    original_path = ROOT / relative
    binder_path = HERE / "build_binding.py"
    pins = {original_path: expected, binder_path: BINDING_SHA,
            Path(__file__).resolve(): sha(Path(__file__))}
    helper_name = {"dimension-resources": "tests/rankn_i64_dim_reduce/qualify.py",
                   "multi-controls": "tests/rankn_i64_multi_reduce/qualify.py"}.get(gate)
    if helper_name:
        pins[ROOT / helper_name] = {
            "dimension-resources": "9af47ef33091020d11f2eb7bae0476069c31d98e1bd8e2c048b0190fdb3ea7a7",
            "multi-controls": "2f04d22326291e99fc1dd3ce90f20a483258a9aca7d9e3c22f10de023b0c445d",
        }[gate]
    for path, digest in pins.items():
        if sha(path) != digest:
            raise RuntimeError("exact unchanged inherited source required: " + str(path))
    original = module(original_path, "unchanged1409_control_" + gate.replace("-", "_"))
    binding = module(binder_path, "strict1409_complete_control_build")

    def admit(report_path, binary, parent_control=False):
        if parent_control:
            raise RuntimeError("this adapter admits only the corrected complete 1409 image")
        result = binding.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            gate=gate, adapter_sha256=pins[Path(__file__).resolve()],
            original_controller_sha256=expected, binding_implementation_sha256=BINDING_SHA,
            unchanged_sources={str(path.relative_to(ROOT)): digest for path, digest in pins.items()},
            alteration="only complete fixed1409 source/tool/object/image admission; test requests and assertions unchanged")
        return result

    if gate == "dimension-resources":
        loader = original.module

        def load(path, name):
            loaded = loader(path, name)
            if path.resolve() == (ROOT / helper_name).resolve():
                loaded.binder = SimpleNamespace(bind_build=admit)
            return loaded

        original.module = load
    elif gate == "multi-controls":
        loader = original.q.module

        def load(path, name):
            if path.resolve() == original_path.with_name("build_binding.py").resolve():
                return SimpleNamespace(bind_build=admit)
            return loader(path, name)

        original.q.module = load
    else:
        loader = original.load if gate == "empty-extra" else original.module

        def load(path, name):
            if path.resolve() == original_path.with_name("build_binding.py").resolve():
                return SimpleNamespace(bind_build=admit)
            return loader(path, name)

        if gate == "empty-extra":
            original.load = load
        else:
            original.module = load
    original.main()
    for path, digest in pins.items():
        if sha(path) != digest:
            raise RuntimeError("inherited source changed during actual execution: " + str(path))


if __name__ == "__main__":
    main()
