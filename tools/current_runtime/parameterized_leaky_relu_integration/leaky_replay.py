#!/usr/bin/env python3
"""Run every original observer byte with the complete source-admission callback."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "parameterized_leaky_relu_f32/qualify.py"
ORIGINAL_SHA256 = "ffc9d34fe4c5027627905a45f822af0ce82ccd3100fed0d88b669cdeeb2a57ad"


def original_bytes():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular complete observer are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the complete original observer changed")
    compile(raw, str(ORIGINAL), "exec")
    return raw


def main():
    raw = original_bytes()
    spec = importlib.util.spec_from_file_location("full32_complete_source_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    original = types.ModuleType("full32_preserved_parameterized_leaky_relu_f32_observer")
    original.__file__ = str(ORIGINAL)
    sys.modules[original.__name__] = original
    exec(compile(raw, str(ORIGINAL), "exec"), original.__dict__)
    qualify = original.qualify

    def admitted(args):
        receipt = {"schema": "heptatorch.full32-observer-source-admission.v1",
                   "original_qualifier_sha256": ORIGINAL_SHA256,
                   "original_qualifier_bytes_unchanged": True,
                   "source_admission": "parameterized_leaky_relu_integration.project.verify",
                   "only_existing_source_admission_callback_supplied": True,
                   "expected_original_cases": 9672,
                   "expected_original_backwards": 4730,
                   "expected_original_runtime_controls": 78,
                   "native_execution_performed_by_this_receipt": False}
        with (args.output / "source-admission-overlay.json").open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        return qualify(args, source_admission=project.verify)

    original.qualify = admitted
    original.main()


if __name__ == "__main__":
    main()
