#!/usr/bin/env python3
"""Report the four original Torch outcomes and exact observed Versions only.

This is a reference-only custody reader. It does not import Torch, launch a
child, execute a candidate, compare against a native model or adjust Version.
All original producer files and observation records remain outside its output.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

REFERENCE_DIRECTORY = "tools/current_runtime/typed_autograd217_v1/reference217-v1"
PINS = {
    "collect.py": [
        8202,
        "4a165e62153a09b28b17f697aedd39f3007d99784dc17f266bdd15ba5b4c5669"
    ],
    "fixed-four-plan.json": [
        24470,
        "3a6744e20407b6e9b3fd05d073a9a06e7bb5929b15216412b581d87182bc6173"
    ],
    "reference-observer.py": [
        12583,
        "496bfcb4bea108c4694be7b0ee4c4ea40390bb41ccd581e33e4f0036b2e6e3d8"
    ],
    "reference.py": [
        4570,
        "c33be2569256c4c057e0a78f5b585a187b66809b490586e268e23caeafb8b038"
    ],
    "reference_support.py": [
        5224,
        "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
    ],
    "reader_support.py": [
        2671,
        "e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191"
    ],
    "native_records.py": [
        11539,
        "7b0f2dd91eab3b7265bccdf0c3c46b1e83e9f3c2cc8dfd6bb6d8fb9a275f8366"
    ],
    "reference_records.py": [
        16356,
        "54d05b4ddc9bbc3af0e2bce44ea768765ceecbf0ddf6495f27ee0b6af4d0316d"
    ],
    "compare-reference.py": [
        18357,
        "536994558209f070ed2db42aab70013c367968518a9813dadaa27ef6b92eab26"
    ]
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def stable_bootstrap(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link frozen reader bootstrap")
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                          row.st_mtime_ns, row.st_ctime_ns, row.st_nlink)
    need(fields(before) == fields(after) and len(raw) == before.st_size,
         "complete bootstrap remains unchanged")
    size, digest = PINS["reader_support.py"]
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest,
         "exact whole original reader bootstrap")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "isolated reference-only summary")
    repository = args.repository.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    source_root = repository / REFERENCE_DIRECTORY
    output = args.output.resolve()
    need(not output.exists() and not output.is_relative_to(repository)
         and not output.is_relative_to(reference),
         "fresh summary directory outside original records and source")
    bootstrap = source_root / "reader_support.py"
    raw = stable_bootstrap(bootstrap)
    support = types.ModuleType("reader_support")
    support.__file__ = str(bootstrap)
    sys.modules["reader_support"] = support
    exec(compile(raw, str(bootstrap), "exec", dont_inherit=True, optimize=0), support.__dict__)
    inputs = support.Inputs()
    output.mkdir(parents=True, exist_ok=False)
    try:
        for name, (size, digest) in PINS.items():
            inputs.read(source_root / name, dict(bytes=size, sha256=digest))
        need({p.name for p in source_root.iterdir() if p.is_file()
              and p.suffix in (".py", ".json")} == set(PINS),
             "all nine frozen reference execution and comparison sources")
        inputs.read(Path(__file__).resolve())
        reader = support.module(source_root / "reference_records.py",
            "reference_only217_complete_record_reader", PINS["reference_records.py"][1], inputs)
        actual, proof = reader.read_all(reference, repository, inputs)
        need(len(actual) == 4 and proof["counts"]["cases"] == 4,
             "all four actual reference outcomes retained")
        cases = []
        for row in actual:
            case = dict(case_id=row["case_id"], dtype=row["dtype"], order=row["order"],
                actual_status=row["status"], actual_stage=row["stage"],
                original_exception=row.get("error"),
                actual_versions=[dict(checkpoint=item["label"],
                    versions={role: snapshot["version"]
                              for role, snapshot in item["snapshots"].items()})
                    for item in row["timeline"]],
                error_snapshots=row.get("error_snapshots"),
                original_controls=row["controls"],
                final_actual_weak_liveness=row["final_weak_liveness"],
                Version_values_copied_without_arithmetic_or_normalization=True)
            cases.append(case)
            print(json.dumps(case, sort_keys=True, allow_nan=False), flush=True)
        need("torch" not in sys.modules, "the summary imports no Torch runtime")
        ledger = inputs.recheck()
        errors = proof["counts"]["errors"]
        result = dict(schema="heptatorch.typed-autograd217.reference-only-summary.v1",
            status="PASS_REFERENCE_CAPTURE_ONLY" if errors == 0 else "FAIL_REFERENCE_CASE_ERRORS_CAPTURED",
            actual_cases=4, actual_counts=proof["counts"], actual_case_outcomes=cases,
            reference_record_proof=proof, all_original_inputs_rechecked=True,
            complete_input_files=len(ledger), new_native_processes=0,
            native_model_executed=False, native_comparison_performed=False,
            summary_Torch_imported=False, expected_gradient_or_Version_generated=False,
            observation_equality_with_native_established=False,
            all_original_errors_and_partial_observations_retained=True,
            general_DAG_or_complete_autograd_claimed=False)
        support.dump(output / "input-ledger.json", ledger)
        support.dump(output / "report.json", result)
        print(json.dumps(dict(status=result["status"], actual_counts=result["actual_counts"],
            native_executed=False, native_comparison_performed=False,
            expected_Version_generated=False), sort_keys=True), flush=True)
        return 0 if errors == 0 else 1
    except BaseException as error:
        failure = dict(status="FAIL_REFERENCE_RECORD_CUSTODY", error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), native_executed=False,
            automatic_retry=False, all_original_records_preserved=True,
            observed_input_ledger=inputs.rows)
        try:
            inputs.recheck()
            failure["inputs_rechecked_after_failure"] = True
        except BaseException as secondary:
            failure["recheck_failure"] = dict(type=type(secondary).__name__,
                error=str(secondary), traceback=traceback.format_exc())
        support.dump(output / "failure.json", failure)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
