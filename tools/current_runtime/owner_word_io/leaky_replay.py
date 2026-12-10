#!/usr/bin/env python3
"""Run the unchanged complete LeakyReLU observer on the five-helper projection."""
import hashlib
import json
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "parameterized_leaky_relu_f32/qualify.py"
ORIGINAL_SHA256 = "ffc9d34fe4c5027627905a45f822af0ce82ccd3100fed0d88b669cdeeb2a57ad"


def main():
    if sys.flags.optimize or ORIGINAL.is_symlink() or not ORIGINAL.is_file():
        raise ValueError("unoptimized Python and the regular complete original observer are required")
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("the complete original 9672-case observer changed")
    project = types.ModuleType("owner_word_io_project")
    project.__file__ = str(HERE / "project.py")
    exec(compile((HERE / "project.py").read_bytes(), project.__file__, "exec"), project.__dict__)
    watched = project.inputs()
    watched[Path(__file__).resolve()] = Path(__file__).read_bytes()
    original = types.ModuleType("owner_word_io_preserved_9672_observer")
    original.__file__ = str(ORIGINAL)
    exec(compile(raw, str(ORIGINAL), "exec"), original.__dict__)
    qualify = original.qualify

    def admitted(args):
        project.need(args.second_build is not None and args.predecessor_build is not None,
                     "dual actual cold builds and the real 927 predecessor are required")
        receipt = {
            "schema": "heptatorch.owner-word-io-complete-observer-admission.v1",
            "original_qualifier_sha256": ORIGINAL_SHA256,
            "original_qualifier_bytes_unchanged": True,
            "source_admission": "owner_word_io.project.verify_from_fixed858",
            "only_existing_source_admission_callback_supplied": True,
            "expected_original_cases": 9672, "expected_original_backwards": 4730,
            "expected_original_runtime_controls": 78,
            "observer_predicates_requests_and_cases_unchanged": True,
            "native_execution_performed_by_this_receipt": False,
        }
        (args.output / "source-admission-overlay.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        started = time.perf_counter()
        result = qualify(args, source_admission=project.verify_from_fixed858)
        project.need(all(path.read_bytes() == content for path, content in watched.items()),
                     "the entire added admission layer is unchanged")
        (args.output / "owner-word-io-run.json").write_text(json.dumps({
            "status": result["status"], "seconds": time.perf_counter() - started,
            "cases": result["cases"], "controls": len(result["controls"]),
            "source_sha256": result["source_sha256"], "native_sha256": result["native_sha256"],
            "admission_input_sha256": {str(path): project.sha(content)
                                        for path, content in watched.items()},
            "all_added_inputs_unchanged": True, "full_pytorch_rewrite_complete": False,
        }, indent=2, sort_keys=True) + "\n")
        return result

    original.qualify = admitted
    original.main()


if __name__ == "__main__":
    main()
