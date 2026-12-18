#!/usr/bin/env python3
"""Re-read the entire successful portable FMA parent and re-execute all original source controls."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FMA = ROOT / "tools/current_runtime/portable_training_f32_tanh_vjp_v1"
COLD = ROOT / "tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1"
SOURCE = dict(bytes=11117679, sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
LOCK = dict(bytes=157291, sha256="5a591e335ee0b8c330cf1891ef8ecaa621dc5d2702380e4ae9bab6442f38d756")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete parent input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable entire parent input " + str(path))
    return raw

def admit(parent_work):
    parent_work = Path(parent_work).absolute()
    captured = {}
    def capture(path):
        path = Path(path)
        raw = read(path)
        wanted = pin(raw)
        need(captured.setdefault(str(path), wanted) == wanted,
             "unchanged complete parent evidence " + str(path))
        return raw
    def module(path, name):
        raw = capture(path)
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        spec.loader.exec_module(value)
        need(capture(path) == raw, "whole parent reader module unchanged")
        return value

    source = capture(parent_work / "aggregate.hepta")
    proof_path = parent_work / "source/source-admission.json"
    proof_raw = capture(proof_path)
    proof = json.loads(proof_raw)
    top_path = parent_work / "source-admission.json"
    top_raw = capture(top_path)
    top = json.loads(top_raw)
    lock_raw = capture(FMA / "inputs-lock.json")
    need(pin(source) == SOURCE and pin(lock_raw) == LOCK and
         capture(parent_work / "source/aggregate.hepta") == source,
         "complete actual checkout-produced FMA source")
    original_composer = module(FMA / "compose.py", "double3395_entire_original_portable_fma")
    checked_lock_raw, checked_lock = original_composer.inputs()
    need(checked_lock_raw == lock_raw and len(checked_lock["files"]) == 841,
         "all original 841 and 825 complete checkout source inputs")
    original_inverse = original_composer.inverse()
    for name, wanted in checked_lock["files"].items():
        need(pin(capture(ROOT / name)) == wanted, "whole original841 input " + name)
    original_reader = module(COLD / "source_admission.py", "double3395_original_fma_source_reader")
    config = dict(source_repository=str(ROOT), portable_source_report=str(top_path),
                  portable_source_report_pin=pin(top_raw), source_report_pin=pin(proof_raw),
                  portable_inputs_lock_pin=LOCK)
    custody = original_reader.admit(config, proof, source, captured, capture, pin, need)
    need(proof["status"] == "PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and
         proof["source"] == SOURCE and proof["functions"] == 3395 and
         proof["all_complete_inputs_unchanged"] and proof["all3395_function_SSA_checked"],
         "entire actual original FMA source proof")
    apply = module(FMA / "apply.py", "double3395_reexecute_original_fma_source_checks")
    parent = parent_work / "parent3395"
    reproduced, reproduced_proof = apply.compose(parent / "aggregate.hepta",
                                                 parent / "source/source-admission.json")
    need(reproduced == source and reproduced_proof == proof,
         "every byte and every field of the original FMA source and full proof reproduced")
    policy = json.loads(capture(FMA / "policy.json"))
    controls8 = reproduced_proof["corruption_controls"]
    need([row["name"] for row in controls8] == policy["original_corruption_controls"] and
         len(controls8) == 8 and all(row["status"] == "PASS_EXPECTED_REJECTION" for row in controls8),
         "all eight original source corruption controls re-executed")
    parent_checker = module(FMA / "parent_admission.py", "double3395_original_parent_controls")
    parent_proof_raw = capture(parent / "source/source-admission.json")
    original_custody = parent_checker.admit(parent / "aggregate.hepta",
                                           parent / "source/source-admission.json",
                                           parent_proof_raw, capture)
    need(original_custody == proof["portable_parent_admission"] == top["actual_parent_custody"],
         "original physical parent custody")
    controls4 = []
    original_top_path = parent / "source-admission.json"
    original_top_raw = capture(original_top_path)
    original_top = json.loads(original_top_raw)
    mutations = (
        ("changed-parent-source", lambda value: value["source"].update(sha256="0" * 64)),
        ("missing-original-phase", lambda value: value["processes"].pop()),
        ("false-original-exit", lambda value: value["processes"][0]["terminal"].update(exit_code=1)),
        ("false-original-stdout-EOF", lambda value: value["processes"][0]["terminal"].update(stdout_EOF=False)),
    )
    for label, mutate in mutations:
        damaged = json.loads(original_top_raw)
        mutate(damaged)
        bad_raw = (json.dumps(damaged, sort_keys=True, indent=2) + "\n").encode()
        need(damaged != original_top, "real parent evidence corruption " + label)
        def altered_reader(path):
            return bad_raw if Path(path) == original_top_path else capture(path)
        try:
            parent_checker.admit(parent / "aggregate.hepta", parent / "source/source-admission.json",
                                 parent_proof_raw, altered_reader)
        except ValueError as error:
            controls4.append(dict(name=label, status="PASS_EXPECTED_REJECTION", error=str(error)))
        else:
            raise ValueError("corrupt actual parent evidence accepted: " + label)
    need(controls4 == top["actual_parent_corruption_controls"],
         "all four original parent-evidence controls re-executed with unchanged outcomes")
    need(original_composer.inputs()[0] == lock_raw and original_composer.inverse() == original_inverse,
         "complete original FMA input lock and whole composer inverse unchanged")
    for path, wanted in tuple(captured.items()):
        need(pin(capture(path)) == wanted, "whole original physical parent input reread")
    return dict(schema="heptatorch.portable-double3395.actual-fma-parent.v1",
                status="PASS_COMPLETE_CHECKOUT_FMA_PARENT_REVALIDATED", parent_work=str(parent_work),
                source=SOURCE, input_lock=LOCK, original_source_inputs=841,
                actual_top_report=pin(top_raw), actual_fma_source_admission=pin(proof_raw),
                original_fma_composer_inverse=original_inverse, complete_original_fma_custody=custody,
                all_original841_and825_inputs_checked=True, all_six_actual_parent_processes_checked=True,
                whole_original_fma_source_and_proof_reproduced=True,
                original_source_corruption_controls=controls8, original_parent_corruption_controls=controls4,
                all_original8_source_controls_reexecuted=True, all_original4_parent_controls_reexecuted=True,
                inputs=captured, all_inputs_unchanged=True, parent_producer_reexecuted=False,
                native_built=False, native_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original parent/source controls")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent-work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    result = admit(args.parent_work)
    with (args.output / "report.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
          ("status", "source", "original_source_inputs", "all_original8_source_controls_reexecuted",
           "all_original4_parent_controls_reexecuted")}), flush=True)

if __name__ == "__main__":
    main()
