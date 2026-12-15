#!/usr/bin/env python3
"""Bind one full original6660 native differential and all original raw CI evidence."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POPULATION = "69f8200e767b15b031165c731d3c3d7d365a7017bf4d838d276e34305cd90994"
PARENT_SOURCE = "b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc"
PARENT_NATIVE = "8f54252be26c5c4319d6943fb72fac4ad38b39ad8eec8b3a6ec30bd2df3a006a"


def need(condition, message):
    if not condition:
        raise ValueError("complete overlap CI: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated Python without site")
    application = args.application.resolve(strict=True)
    evidence = args.evidence.resolve(strict=True)
    inputs = {}

    def bind(path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete input")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields)
             and len(raw) == before.st_size, "input unchanged across complete read")
        current = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        if expected is not None:
            need(all(current[key] == expected[key] for key in current),
                 "complete expected input: " + str(path))
        need(inputs.setdefault(str(path), current) == current, "consistent whole input identity")
        return raw

    def record(path):
        return json.loads(bind(path))

    def contained(root, relative):
        relative = Path(relative)
        need(not relative.is_absolute() and ".." not in relative.parts,
             "contained complete original path")
        return root / relative

    bind(__file__)
    bind(ROOT / ".github/workflows/hia-triangle-write-overlap.yml")
    top = record(application / "report.json")
    native = record(evidence / "overlap-native/report.json")
    replay = record(evidence / "overlap-replay/report.json")
    integrity = record(evidence / "overlap-integrity/report.json")
    custody = record(evidence / "qualification.json")
    public = record(evidence / "overlap-public/report.json")
    after = record(evidence / "overlap-build-after.json")
    derive_path = HERE / "derive.py"
    bind(derive_path)
    spec = importlib.util.spec_from_file_location("complete_overlap_ci_gate_inverse", derive_path)
    derivation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(derivation)
    for gate, observed in (("native", native), ("replay", replay), ("negative", integrity)):
        unused_source, proof = derivation.derive(gate)
        need(proof == observed["source_derivation"]
             and proof["status"] == "PASS_COMPLETE_FROZEN_WRITE_GATE_SOURCE_INVERSE"
             and proof["complete_parent_inverse"] is True
             and proof["original_sources_modified"] is False
             and proof["native_executed"] is False and proof["torch_executed"] is False,
             "complete three-gate proof independently regenerated: " + gate)
        for relative, expected in proof["inputs"].items():
            bind(contained(ROOT, relative), expected)
    source_sha, native_sha = top["source"]["sha256"], top["native_sha256"]
    need(all(len(value) == 64 and all(c in "0123456789abcdef" for c in value)
             for value in (source_sha, native_sha)), "complete actual image and source identities")
    need(top["status"] == "PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY"
         and top["parent_mode"] == "reconstructed_and_cold_built_2330"
         and top["functions"] == 2350 and top["parent"]["functions"] == 2330
         and top["parent"]["sha256"] == PARENT_SOURCE
         and top["complete_products_identical"] and top["complete_parent_inverse"]
         and top["all_inputs_unchanged"], "entire default history and both complete cold builds")
    need(native["status"] == "PASS_NATIVE_TRIANGLE_WRITE_FULL_DIFFERENTIAL"
         and replay["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_RAW_READBACK"
         and integrity["status"] == "PASS_CHANGED_WRITE_PHYSICAL_BYTES_AND_COUNT_REJECTED",
         "same exact full native, pure and negative qualification stages")
    need(native["build"] == native["post_execution_build"] == replay["build"]
         and native["build"]["functions"] == 2350
         and native["build"]["native_sha256"] == native_sha
         and native["build"]["source_sha256"] == source_sha
         and native["build"]["paired_build_report"] == inputs[str(application / "report.json")],
         "one exact actual native source, original paired build and post-execution proof")
    need(native["cases"] == native["planned_cases"] == replay["cases"] == 6660
         and native["population_sha256"] == POPULATION
         and native["reference"] == replay["reference"] == custody["reference"],
         "unchanged entire frozen6660 population and same fresh actual reference")
    expected_counts = dict(cases=6660, bounded=5580, diagnostics=1080,
        native_success=6588, native_refused=72, write_prefix_rollbacks=6588,
        stale_refusals=6660, bounded_mismatches=0, diagnostic_mismatches=0)
    need(native["counts"] == replay["counts"] == expected_counts,
         "all original population outcomes and both numerical mismatch counts")
    need(native["native_executed"] is True and native["actual_torch_comparison"] is True
         and native["complete_write_population_parity_closed"] is True
         and native["diagnostic_population_preserved"] is True
         and replay["complete_write_population_parity_closed"] is True
         and replay["native_executed_by_reader"] is False
         and replay["torch_executed_by_reader"] is False
         and replay["original_evidence_modified"] is False,
         "actual comparison, all original diagnostics and independent pure readback")
    for key in ("frames", "owner_observations", "rollback_frames"):
        need(native[key] == replay[key] and native[key] > 0,
             "complete native and pure frame denominator: " + key)
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_WRITE6660_REFERENCE"
         and custody["cases"] == 6660 and custody["all_complete_inputs_unchanged"] is True
         and custody["original_reports_modified"] is False,
         "all actual reference rows and complete private interpreter custody")
    need(after == native["build"]["complete_build_proof"]
         and after["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK"
         and after["source_sha256"] == source_sha and after["native_sha256"] == native_sha
         and after["parent_mode"] == "reconstructed_and_cold_built_2330"
         and after["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=5)
         and after["complete_files_rechecked"] == len(after["inputs"])
         and after["complete_reports_rechecked"] == len(after["reports"])
         and after["source_inverse_regenerated"] is True
         and after["original_reports_modified"] is False,
         "all complete new products and original historical inputs freshly rechecked")
    need(after["parent_result"]["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_BUILD_RECORD_RECHECK"
         and after["parent_result"]["source_sha256"] == PARENT_SOURCE
         and after["parent_result"]["native_sha256"] == PARENT_NATIVE,
         "exact original2330 complete default parent readback")
    for proof in (after, custody):
        for section in ("inputs", "reports"):
            for filename, expected in proof.get(section, {}).items():
                bind(filename, expected)
    inventory = replay["original_inventory"]
    need(replay["complete_original_files"] == len(inventory)
         and integrity["complete_original_files"] == len(inventory)
         and integrity["original_inventory"] == inventory
         and replay["complete_original_bytes"] == sum(row["bytes"] for row in inventory.values()),
         "complete original native inventory and equal negative-control originals")
    native_root = evidence / "overlap-native"
    actual_paths = set()
    for path in native_root.rglob("*"):
        need(not path.is_symlink(), "ordinary original native evidence tree")
        if path.is_file():
            actual_paths.add(path.relative_to(native_root).as_posix())
    need(actual_paths == set(inventory), "exact full original native file census")
    for relative, expected in inventory.items():
        bind(contained(native_root, relative), expected)
    need(integrity["original_evidence_unchanged"] is True
         and integrity["other_private_files_unchanged"] is True
         and integrity["native_executed"] is False and integrity["torch_executed"] is False
         and [control["kind"] for control in integrity["controls"]] == ["physical", "counter"],
         "both actual unchanged-reader integrity controls")
    for control in integrity["controls"]:
        directory = evidence / "overlap-integrity" / control["kind"]
        private = directory / "changed-evidence"
        changed_file = control["changed_file"]
        need(control["reader_exit_code"] == 1
             and control["unchanged_private_files"] == len(inventory) - 1
             and control["changed_file_before"] == inventory[changed_file]
             and control["changed_file_after"] != control["changed_file_before"],
             "one actual private claim change and intended complete-reader refusal")
        paths = set()
        for path in private.rglob("*"):
            need(not path.is_symlink(), "ordinary complete negative private copy")
            if path.is_file():
                paths.add(path.relative_to(private).as_posix())
        need(paths == set(inventory), "every original file retained in each private control")
        for relative, expected in inventory.items():
            bind(contained(private, relative),
                 control["changed_file_after"] if relative == changed_file else expected)
        bind(directory / "reader.stdout.bin", control["stdout"])
        stderr = bind(directory / "reader.stderr.bin", control["stderr"])
        need(control["expected_stderr_fragment"].encode() in stderr,
             "actual complete stderr contains the intended pure-reader refusal")
    for relative, digest in native["sources"].items():
        raw = bind(contained(ROOT, relative))
        need(hashlib.sha256(raw).hexdigest() == digest, "entire original native producer source")
    need(public["status"] == "PASS_ACTUAL_NATIVE_PUBLIC_WRITE_PROTOCOL48"
         and public["source_sha256"] == source_sha and public["native_sha256"] == native_sha
         and public["cases_count"] == public["successful_public_calls"] == public["stale_public_errors"] == 48
         and public["population_sha256"] == "2938d3e0b3236a487294e69105c8d5fb74ec4c08ab6456a52463b2f57f66f957"
         and public["actual_native_executed"] is True and public["actual_torch_executed"] is False
         and public["numerical_differential_qualified"] is False
         and public["frames"] == 241 and public["owner_snapshots"] == 240
         and public["complete_owner_rollbacks"] == 48,
         "all original48 real public protocol, return identity, ownership and stale cases on the same image")
    need(len(public["cases"]) == len({row["id"] for row in public["cases"]}) == 48
         and all(row["returned_original_destination"] is True
                 and row["no_additional_native_retain"] is True
                 and row["shared_version_checked"] is True
                 and row["stale_native_error"] == 1
                 and row["complete_stale_owner_rollback"] is True for row in public["cases"]),
         "each complete original public case retains every identity and lifetime assertion")
    need(public["source_derivation"]["complete_original_inverse"] is True
         and public["source_derivation"]["entire_original_case_loop_byte_identical"] is True
         and public["source_derivation"]["original_population_modified"] is False,
         "whole original public probe and all original assertions preserved")
    public_root = evidence / "overlap-public"
    public_proof_raw = bind(public_root / "build-read.json", public["build_read"])
    need(json.loads(public_proof_raw) == after, "same full combined build proof before public calls and after all gates")
    for filename, expected in public["source_inputs"].items():
        bind(filename, expected)
    public_files = 0
    for path in public_root.rglob("*"):
        need(not path.is_symlink(), "ordinary complete public protocol evidence")
        if path.is_file():
            bind(path)
            public_files += 1
    for filename, expected in list(inputs.items()):
        bind(filename, expected)
    result = dict(schema="heptatorch.triangle-write-with-views.complete-private-ci.v1",
        status="PASS_COMPLETE_PRIVATE_ORIGINAL6660_OVERLAP_AND_TRUE_VIEWS_CI",
        native_sha256=native_sha, source_sha256=source_sha, functions=2350,
        actual_reference_cases=6660, actual_native_successes=6588, actual_native_refusals=72,
        population_sha256=POPULATION, counts=expected_counts,
        frames=native["frames"], complete_owner_observations=native["owner_observations"],
        rollback_frames=native["rollback_frames"], complete_owner_bytes_read=replay["complete_owner_bytes_read"],
        complete_native_files=len(inventory), negative_controls=2,
        public_protocol_cases=48, public_stale_errors=48, public_complete_files=public_files,
        public_wrapper_numerical_oracle_claimed=False,
        complete_files_bound=len(inputs), inputs=inputs,
        full_default_parent_reconstruction=True, paired_cold_products_identical=True,
        actual_torch_reference_executed_this_ci=True, all_bound_original_bytes_unchanged=True,
        source_identities_generated_by_actual_paired_build=True,
        actual_private_negative_copies_fully_read=True, original_population_modified=False,
        python_exception_type_message_parity_qualified=False,
        native_external_host_buffer_aliasing_qualified=False,
        native_oom_qualified=False, full_original35_default_regression_qualified=False,
        full_pytorch_rewrite_complete=False,
        github_run_id=os.environ.get("GITHUB_RUN_ID"), github_sha=os.environ.get("GITHUB_SHA"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
