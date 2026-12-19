#!/usr/bin/env python3
"""Run the full original profile and qualification file readers on actual3700 records.

This reads original build files. It does not compile, link, execute a native
runtime or Torch, sample another process, or confer original35 numerical credit.
"""
import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import sys
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("original35_qualification_capsule", HERE / "capsule.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def physical_identity(info):
    return dict(device=info.st_dev, inode=info.st_ino, mode=stat.S_IMODE(info.st_mode),
        links=info.st_nlink, bytes=info.st_size, mtime_ns=info.st_mtime_ns, ctime_ns=info.st_ctime_ns)


def write_new(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    C.need(path.parent.resolve(strict=True) == path.parent, "canonical new output parent")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    C.need(C.read(path, C.pin(raw)) == raw, "complete new source/readback bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "the original isolated no-site no-bytecode Python execution")
    files, policy, bridge, source_report = C.verify(args.expected_lock_sha256)
    output = args.output
    C.need(output == C.OUTPUT_ROOT / "qualification-admission"
           and output.parent.resolve(strict=True) == output.parent and not output.exists(),
           "a fresh independent file-admission output root")
    output.mkdir()
    profile_repo = Path(policy["profile_repository"])
    active = profile_repo / "tools/current_runtime/original35_common3700_profile_v3"
    profile_path = active / "profile.py"
    profile_raw = C.read(profile_path, policy["original_profile_script"]["pin"])
    P = C.load(profile_path, profile_raw, "original35_current3700_complete_unchanged_profile")
    sources = P.Inputs()
    def bound(path, expected):
        raw = sources.bind(Path(path), expected["sha256"])
        C.need(len(raw) == expected["bytes"] and stat.S_IMODE(Path(path).lstat().st_mode) == 0o644,
               "all source/report lengths and original 0644 modes")
        return raw
    for relative, expected in policy["original_profile_sources"].items():
        bound(profile_repo / relative, expected)
    old_outer_raw = bound(Path(policy["actual_profile_report"]["path"]), policy["actual_profile_report"]["pin"])
    old_outer = json.loads(old_outer_raw)
    old_profile_raw = bound(Path(policy["actual_profile"]["path"]), policy["actual_profile"]["pin"])
    old_admission_raw = bound(Path(policy["actual_admission"]["path"]), policy["actual_admission"]["pin"])
    old_admission = json.loads(old_admission_raw)
    C.need(old_outer["status"] == "PASS_COMPLETE_CURRENT3700_ORIGINAL35_SOURCE_PROFILE_ONLY"
           and old_outer["all_75_source_members_unchanged"] is True
           and old_outer["profile"] == C.pin(old_profile_raw)
           and old_outer["admission"] == C.pin(old_admission_raw)
           and old_profile_raw == files["actual-profile.json"]
           and old_admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY",
           "the complete actual prior profile records and original scopes")
    C.need(set(old_outer["source_members"]) | set(old_outer["physical_copy_sources"])
           == set(policy["original_profile_sources"]), "whole original75 source population")
    original_copies = {}
    for relative, entry in policy["physical_copy_sources"].items():
        original = Path(entry["path"])
        raw = bound(original, entry["pin"])
        physical = physical_identity(original.lstat())
        C.need(old_outer["physical_copy_sources"][relative]["path"] == str(original)
               and old_outer["physical_copy_sources"][relative]["pin"] == C.pin(raw)
               and old_outer["physical_copy_sources"][relative]["identity"] == physical
               and sources.values[profile_repo / relative] == raw,
               "all real original copied-source bytes and original physical identities")
        original_copies[relative] = dict(path=str(original), identity=physical, pin=C.pin(raw))
    profile = json.loads(old_profile_raw)
    callback = profile_repo / "tools/current_runtime/original35_common3700_source_inverse_v1/source_inverse.py"
    argv = [str(profile_path), "--first", profile["build_directory"],
        "--second", profile["second_build_directory"], "--source-inverse", str(callback),
        "--expected-first-build-sha256", profile["build_sha256"],
        "--expected-second-build-sha256", profile["second_build_sha256"],
        "--expected-source-inverse-sha256", policy["callback_sha256"],
        "--output", str(output / "profile-replay")]
    before_argv, captured = sys.argv[:], io.StringIO()
    started = time.monotonic()
    try:
        sys.argv = argv
        with contextlib.redirect_stdout(captured):
            P.main()
    finally:
        sys.argv = before_argv
    profile_elapsed = time.monotonic() - started
    replay_profile = C.read(output / "profile-replay/profile.json")
    replay_admission = C.read(output / "profile-replay/admission.json")
    C.need(replay_profile == old_profile_raw and replay_admission == old_admission_raw,
           "the entire original profile and 954135-byte admission reproduce byte for byte")
    write_new(output / "complete-profile-replay.stdout", captured.getvalue().encode())
    candidate = Path(policy["candidate_repository"])
    C.need(candidate == output / "candidate-repository" and not candidate.exists(),
           "new independent qualification source repository")
    staged = {
        "tools/current_runtime/qualification.py": files["derived-qualification.py"],
        "tools/current_runtime/build.py": files["derived-build.py"],
        "tools/stack_budget/inspect_stack.py": files["inspect_stack.py"],
        "tools/current_runtime/original35_common3700_profile_v1/builder_bridge.py": files["builder_bridge.py"],
        "tools/current_runtime/original35_common3700_profile_v1/basis-build.py": files["basis-build.py"],
    }
    for relative, raw in staged.items():
        write_new(candidate / relative, raw)
    qualification_path = candidate / "tools/current_runtime/qualification.py"
    Q = C.load(qualification_path, C.read(qualification_path), "original35_actual3700_complete_qualification")
    C.need(Q.SOURCE == C.SOURCE and Q.IMAGE == C.IMAGE and Q.FUNCTIONS == 3700 and Q.UNITS == 32,
           "actual qualification module binds the observed source, image and denominator")
    manifest = json.loads(files["actual-source-manifest.json"])
    readers, results, union = [], [], {}
    for name, directory, expected, original_name in (
        ("first", Path(profile["build_directory"]), profile["build_sha256"], "original-first-build.json"),
        ("second", Path(profile["second_build_directory"]), profile["second_build_sha256"], "original-second-build.json"),
    ):
        inputs = P.Inputs()
        started = time.monotonic()
        built = Q.admit_build(directory, inputs.bind, expected)
        elapsed = time.monotonic() - started
        raw_receipt = inputs.values[directory / "build.json"]
        C.need(raw_receipt == files[original_name] and built == json.loads(raw_receipt),
               "the original complete build receipt is returned without projection")
        expected_paths = bridge.expected_physical_paths(candidate, directory, Path(profile["source_manifest"]), manifest)
        C.need(sorted(inputs.records) == expected_paths and len(expected_paths) == 146,
               "every one of the original146 physical source/object/link/producer roles was read")
        inputs.recheck()
        for path, record in inputs.records.items():
            row = dict(record, identity=list(inputs.identities[Path(path)]))
            C.need(path not in union or union[path] == row, "shared physical input identities agree")
            union[path] = row
        results.append(dict(name=name, directory=str(directory), original_receipt=C.pin(raw_receipt),
            original_receipt_returned_unchanged=True, actual_physical_paths=expected_paths,
            complete_inputs=dict(inputs.records),
            complete_physical_identities={str(path):list(value) for path,value in inputs.identities.items()},
            compiler_link_processes=len(built["processes"]), elapsed_seconds=elapsed,
            every_original_source_object_link_stack_EOF_predicate_executed=True))
        write_new(output / (name + "-original-build.readback.json"), raw_receipt)
        readers.append(inputs)
    C.need(len(union) == 250 and sum(r["compiler_link_processes"] for r in results) == 66,
           "both complete readers retain the original250 distinct file roles and66 recorded processes")
    for inputs in readers:
        inputs.recheck()
    sources.recheck()
    for relative, entry in original_copies.items():
        C.need(physical_identity(Path(entry["path"]).lstat()) == entry["identity"],
               "no historical original physical source identity changed")
    for relative, raw in staged.items():
        C.need(C.read(candidate / relative) == raw, "all five complete candidate source files unchanged")
    final_files, final_policy, _, _ = C.verify(args.expected_lock_sha256)
    C.need(final_files == files and final_policy == policy, "whole source capsule and policy unchanged")
    report = dict(schema="heptatorch.original35.current3700.original-qualification-admission.v1",
        status="PASS_ORIGINAL_QUALIFICATION_READER_CURRENT3700_FILES_ONLY",
        source=old_outer["current_source"], native=old_outer["current_native"],
        actual_profile=C.pin(old_profile_raw), actual_complete_profile_admission=C.pin(old_admission_raw),
        complete_profile_replay=C.pin(replay_admission), complete_profile_replay_bytes_equal=True,
        complete_profile_replay_elapsed_seconds=profile_elapsed,
        complete_profile_replay_stdout=C.pin(captured.getvalue().encode()),
        whole_qualification_inverse=source_report["complete_qualification_inverse"],
        whole_builder_inverse=source_report["complete_builder_inverse"],
        candidate_repository=str(candidate), candidate_sources={p:C.pin(r) for p,r in staged.items()},
        complete_original_reader_results=results, complete_physical_inputs=union,
        source_and_original_input_records=sources.records,
        source_and_original_physical_identities={str(p):list(v) for p,v in sources.identities.items()},
        original_physical_copy_sources=original_copies,
        per_build_original_physical_roles=[146,146], total_distinct_physical_roles=250,
        all_original_build_receipts_returned_unchanged=True, original_build_json_created=False,
        all_original_source_capacity_resource_stack_and_process_predicates_preserved=True,
        all_complete_inputs_reread_unchanged=True,
        source_capsule=source_report["source_lock"],
        compiler_executed=False, native_executed=False, Torch_executed=False,
        process_memory_accessed=False, original_fourteen_field_qualification=False,
        original35_numerically_qualified=False, same_image_F64_prerequisite_still_required=True,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    write_new(output / "report.json", C.enc(report))
    print(json.dumps({k:report[k] for k in ("status", "source", "native",
        "per_build_original_physical_roles", "total_distinct_physical_roles",
        "original35_numerically_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
