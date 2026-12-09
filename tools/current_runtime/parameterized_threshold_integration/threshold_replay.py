#!/usr/bin/env python3
"""Run every original observer byte with the complete source-admission callback."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "parameterized_threshold_f32/qualify.py"
ORIGINAL_SHA256 = "22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"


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
    spec = importlib.util.spec_from_file_location("full33_complete_source_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    original = types.ModuleType("full33_preserved_parameterized_leaky_relu_f32_observer")
    original.__file__ = str(ORIGINAL)
    sys.modules[original.__name__] = original
    exec(compile(raw, str(ORIGINAL), "exec"), original.__dict__)
    qualify = original.qualify

    def admitted(args):
        receipt = {"schema": "heptatorch.full33-observer-source-admission.v1",
                   "original_qualifier_sha256": ORIGINAL_SHA256,
                   "original_qualifier_bytes_unchanged": True,
                   "source_admission": "parameterized_threshold_integration.project.verify",
                   "only_existing_source_admission_callback_supplied": True,
                   "expected_original_cases": 9680,
                   "expected_original_backwards": 6952,
                   "expected_original_runtime_controls": 158,
                   "native_execution_performed_by_this_receipt": False}
        with (args.output / "source-admission-overlay.json").open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        return qualify(args, source_admission=project.verify)

    original.qualify = admitted
    original.main()


if __name__ == "__main__":
    main()
