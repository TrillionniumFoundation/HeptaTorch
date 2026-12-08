#!/usr/bin/env python3
"""Run the exact original852 clamp observer with the successor source admission."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "clamp_activations_f32/qualify.py"
ORIGINAL_SHA256 = "77e1d5b463d7de52d23942c32bdb48c194fc51ead6e880514e3e7a52b223c6b0"


def original_bytes():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular original clamp observer are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the complete852 observer changed")
    compile(raw, str(ORIGINAL), "exec")
    return raw


def main():
    raw = original_bytes()
    spec = importlib.util.spec_from_file_location("parameterized_clamp_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    original = types.ModuleType("parameterized_preserved_clamp_observer")
    original.__file__ = str(ORIGINAL)
    sys.modules[original.__name__] = original
    exec(compile(raw, str(ORIGINAL), "exec"), original.__dict__)
    qualify = original.qualify

    def admitted(args):
        receipt = {"schema": "heptatorch.parameterized-clamp-source-admission.v1",
                   "original_qualifier_sha256": ORIGINAL_SHA256,
                   "original_qualifier_bytes_unchanged": True,
                   "source_admission": "parameterized_leaky_relu_integration.project.verify",
                   "only_existing_source_admission_callback_supplied": True,
                   "expected_original_cases": 852,
                   "expected_original_backwards": 622,
                   "expected_original_runtime_controls": 38,
                   "native_execution_performed_by_this_receipt": False}
        with (args.output / "source-admission-overlay.json").open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        return qualify(args, source_admission=project.verify)

    original.qualify = admitted
    original.main()


if __name__ == "__main__":
    main()
