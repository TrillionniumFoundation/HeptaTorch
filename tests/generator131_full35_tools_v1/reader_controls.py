#!/usr/bin/env python3
"""Exercise the complete reader against the real six-process result.

Counterfactual byte overlays are confined to a newly loaded reader's regular
file function. They do not edit original files, substitute a native process,
or qualify a new build. Each control declares the original file being read.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--reader", type=Path, required=True)
    p.add_argument("--build", type=Path, required=True)
    p.add_argument("--expected-build-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    root = args.build.resolve(strict=True)
    reader = args.reader.resolve(strict=True)
    out = args.output.absolute()
    assert not out.exists() and not out.is_relative_to(root)
    out.mkdir(parents=True)
    initial = load(reader, "generator_tool_reader_positive")
    source_raw = reader.read_bytes()
    originals = {str(path): initial.regular(path)[1]
                 for path in root.rglob("*") if path.is_file()}
    positive = initial.readback(root, args.expected_build_sha256)
    assert positive["actual_native_processes"] == 6
    (out / "positive-readback.json").write_bytes(encode(positive))
    original_build = json.loads((root / "build.json").read_bytes())
    cases = []

    def one(label, overlays, expected_build, error_contains):
        module = load(reader, "generator_tool_reader_control_" + str(len(cases)))
        actual_read = module.regular
        reads = []
        def overlaid(path):
            path = Path(path).absolute()
            raw, fact = actual_read(path)
            entry = overlays.get(str(path))
            if entry is not None:
                raw = entry
                fact = dict(fact, **module.identity(raw))
                reads.append(str(path))
            return raw, fact
        module.regular = overlaid
        try:
            module.readback(root, expected_build)
        except (ValueError, AssertionError, KeyError) as error:
            text = str(error)
            assert error_contains in text, (label, error_contains, text)
            result = dict(case=label, status="REFUSED_AS_REQUIRED",
                error_type=type(error).__name__, error=text, overlaid_files=sorted(overlays),
                overlaid_bytes_read=bool(reads), hypothetical_overlay_only=True,
                original_files_modified=False)
            assert reads
        else:
            raise AssertionError("invalid evidence was accepted: " + label)
        cases.append(result)

    def changed_report(label, mutation, message):
        value = copy.deepcopy(original_build)
        mutation(value)
        raw = encode(value)
        one(label, {str(root / "build.json"): raw}, hashlib.sha256(raw).hexdigest(), message)

    for key, value in (
        ("status", "PASS"), ("schema", "heptatorch.complete-runtime-build.v1"),
    ):
        changed_report("wrong-" + key, lambda r,k=key,v=value:r.__setitem__(k,v),
                       "explicit successful independent tool build")
    for key, value in (
        ("actual_native_processes", 5), ("actual_compiler_processes", 2),
        ("actual_linker_processes", 2), ("compiler_rebuilt", True),
        ("bridge_rebuilt", True), ("application_executed", True),
        ("torch_executed", True), ("old_cold_build_modified", True),
        ("runtime_qualification_transferred", True), ("full_pytorch_rewrite_complete", True),
        ("original_entry_deadline_seconds", 31), ("native_tool_build_deadline_seconds", 121),
        ("all_inputs_unchanged", False), ("error", "unacknowledged native failure"),
    ):
        changed_report("wrong-" + key, lambda r,k=key,v=value:r.__setitem__(k,v),
                       "fixed build and application qualification boundaries")
    changed_report("omit-final-native-link", lambda r:r["processes"].pop(),
                   "exact six ordered native processes")
    changed_report("swap-compiler-and-linker-order",
                   lambda r:r["processes"].__setitem__(slice(0,2),list(reversed(r["processes"][:2]))),
                   "exact six ordered native processes")
    changed_report("wrong-source-inverse", lambda r:r["source_inverses"]["entropy_lookup"].__setitem__("unchanged_complete_functions",42),
                   "every complete HIA source inverse replayed")
    for key, value in (("exit_code",-9),("stdout_EOF",False),("stderr_EOF",False),
                       ("timed_out",True),("actual_executable_observed",False)):
        record = copy.deepcopy(original_build)
        record["processes"][0][key] = value
        raw = encode(record)
        one("native-" + key,
            {str(root/"build.json"):raw,
             str(root/"processes/compile-entropy/terminal.json"):encode(record["processes"][0])},
            hashlib.sha256(raw).hexdigest(), "successful real process")
    file_cases = [
        ("whole-native-product", root/"generator-session-linker",
         "actual complete linked product"),
        ("whole-kernel-selected-executable",root/"processes/compile-entropy/actual-exe.bin",
         "whole kernel-selected executable"),
        ("whole-native-compilation-input",root/"processes/compile-entropy/input.bin",
         "all complete original streams"),
        ("whole-native-object-output",root/"processes/compile-entropy/stdout.bin",
         "all complete original streams"),
        ("whole-native-link-request",root/"processes/link-entropy/input.bin",
         "all complete original streams"),
        ("nonempty-original-stderr",root/"processes/link-entropy/stderr.bin",
         "all complete original streams"),
        ("whole-original-birth",root/"processes/compile-entropy/birth.proc-stat.bin",
         "complete original process birth"),
        ("whole-fixed-source-helper",root/"sources/tools/current_runtime/linker_image16_v1/source.py",
         "fixed Git source bytes"),
        ("whole-fixed-bootstrap",root/"inputs/original-bootstrap-capsule.tar.xz",
         "fixed bootstrap: complete fixed capsule"),
        ("wrong-original-case-entropy-tool",root/"stack-build/native/stack-linker-entropy",
         "original case entropy-tool exposure"),
    ]
    for label,path,message in file_cases:
        one(label,{str(path):path.read_bytes()+b"\0"},args.expected_build_sha256,message)
    assert reader.read_bytes() == source_raw
    after = {str(path):initial.regular(path)[1] for path in root.rglob("*") if path.is_file()}
    assert after == originals
    report = dict(schema="heptatorch.generator131.full35-tool-reader-controls.v1",
        status="PASS_COMPLETE_REAL_BUILD_REPLAY_AND_REJECTION_CONTROLS",
        positive_controls=1, rejection_controls=len(cases), cases=cases,
        actual_original_build_sha256=args.expected_build_sha256,
        fixed_reader=initial.identity(source_raw), complete_actual_original_files=len(originals),
        all_actual_original_files_unchanged=True, full_original_positive_readback=initial.identity(
            (out/"positive-readback.json").read_bytes()),
        negative_inputs_are_explicit_counterfactual_byte_overlays=True,
        original_files_or_process_records_rewritten=False,
        native_processes_executed_by_controls=0, torch_executed_by_controls=False,
        full_pytorch_rewrite_complete=False)
    (out/"controls.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ("status","positive_controls",
          "rejection_controls","complete_actual_original_files","all_actual_original_files_unchanged")},sort_keys=True))


if __name__ == "__main__":
    main()
