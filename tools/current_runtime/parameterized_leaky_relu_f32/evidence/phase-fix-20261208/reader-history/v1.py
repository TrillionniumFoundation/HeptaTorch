#!/usr/bin/env python3
"""Read back the compact phase-fix record set; this does not run or qualify native code."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def run(directory, raw_root=None, repository=None):
    directory = Path(directory).resolve(strict=True)
    raw_manifest = (directory / "manifest.json").read_bytes()
    manifest = json.loads(raw_manifest)
    need(manifest["schema"] == "heptatorch.leaky-phase-fix-compact-records.v1"
         and manifest["complete_raw_native_run_archives_included"] is False
         and manifest["native_qualification_complete"] is False,
         "compact records must not claim a complete raw archive or full qualification")
    payload_paths = set()
    def payload(relative, size, digest):
        path = directory / relative
        need(path.resolve(strict=True).is_relative_to(directory) and not path.is_symlink()
             and path.is_file(), "regular contained payload: " + relative)
        raw = path.read_bytes()
        need(len(raw) == size and sha(raw) == digest, "payload identity: " + relative)
        need(relative not in payload_paths, "unique payload path: " + relative)
        payload_paths.add(relative)
        return raw
    sources = {}
    for row in manifest["source_files"]:
        raw = payload(row["snapshot_path"], row["bytes"], row["sha256"])
        sources[row["repository_path"].split("parameterized_leaky_relu_f32/", 1)[1]] = raw
        if repository:
            need((Path(repository) / row["repository_path"]).read_bytes() == raw,
                 "source snapshot equals physical component: " + row["repository_path"])
    need(len(sources) == 13, "all thirteen current component inputs")
    records, record_rows = {}, {}
    for row in manifest["records"]:
        need(row["name"] not in records, "unique complete record name")
        parts = [payload(part["path"], part["bytes"], part["sha256"]) for part in row["parts"]]
        raw = b"".join(parts)
        if row["encoding"] == "gzip+base64":
            packed = base64.b64decode(raw, validate=True)
            need(len(packed) == row["compressed_bytes"] and sha(packed) == row["compressed_sha256"],
                 "complete compressed record identity: " + row["name"])
            raw = gzip.decompress(packed)
        else:
            need(row["encoding"] == "utf-8" and len(parts) == 1, "one complete UTF-8 record")
            raw.decode("utf-8")
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             "complete decoded original record identity: " + row["name"])
        if raw_root and row["origin"] != "authoritative-process-status-public-summary":
            need((Path(raw_root) / row["origin"]).read_bytes() == raw,
                 "decoded record equals original durable bytes: " + row["name"])
        records[row["name"]], record_rows[row["name"]] = raw, row
    need(len(records) == 32, "all thirty-two listed original reports and public terminal receipts")
    def document(name):
        return json.loads(records[name])
    def terminal(name, state, code):
        row = document(name)
        need(row["state"] == state and row["exit_code"] == code
             and row["timed_out"] is False and row["output_complete"] is True
             and row["output_durable"] is True
             and row["terminal_publication_confirmed"] is True
             and row["transport_fields_omitted"] == ["launch_nonce"]
             and "launch_nonce" not in row, "authoritative public terminal receipt: " + name)
    for name in ("first-build", "smoke", "broadcast-probe", "phase-build-v2", "phase-regression-v2"):
        terminal("terminal-" + name + ".json", "succeeded", 0)
    for name in ("full-ci-v1", "broadcast-native-v1"):
        terminal("terminal-" + name + ".json", "failed", 1)
    source, image = manifest["source_sha256"], manifest["native_sha256"]
    control = document("source-controls-v2.json")
    need(control["status"] == "PASS_SOURCE_CONTROLS_ONLY"
         and control["native_execution_performed"] is False
         and control["controls"] == len(control["negative_controls"]) == 101
         and all(x["refused"] is True for x in control["negative_controls"])
         and control["source"]["source_sha256"] == source
         and control["source"]["functions"] == 933
         and control["source"]["whole_source_inverse_verified"] is True,
         "101 source-only controls with exact source inverse report")
    build = document("build-v2.json")
    need(build["source_sha256"] == source and build["native_sha256"] == image
         and build["functions"] == build["complete_core_bodies_matched"] == 933
         and build["units_planned"] == len(build["units"]) == 17
         and len(build["processes"]) == 18
         and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["objects_reused"] is False and build["runtime_qualified"] is False
         and all(x["exit_code"] == 0 for x in build["processes"])
         and all(x["compiler_exit"] == 0 for x in build["units"]),
         "cold-build receipt is complete but is not runtime qualification")
    result = document("build-result-v2.json")
    need(result["source_sha256"] == source and result["native_sha256"] == image
         and result["full_qualification_passed"] is False, "build result identity and scope")
    transition = document("source-transition-v2.json")
    need(transition["changed_functions"] == ["native_parameterized_leaky_phase"]
         and transition["source_sha256"] == source
         and transition["whole_source_inverse_to927"] is True
         and transition["whole_source_inverse_to_previous_candidate"] is True,
         "single HIA phase function delta has both recorded complete inverses")
    for field, raw in (("phase_sha256", sources["phase.hepta"]),
                       ("old_phase_sha256", records["original-phase.hepta"]),
                       ("ci_sha256", sources["ci.py"]),
                       ("old_ci_sha256", records["original-ci.py"]),
                       ("qualifier_9672_sha256", sources["qualify.py"]),
                       ("qualifier_216_sha256", sources["broadcast_phase/qualify.py"])):
        need(transition[field] == sha(raw), "transition input identity: " + field)
    before = b"  prefix_value: u64 = select(inside, vector_phase, zero_f)\n"
    after = (b"  right_broadcast: bool = compare.eq(rf, zero_f)\n"
             b"  vector_nan_phase: u64 = select(right_broadcast, two_f, vector_phase)\n"
             b"  prefix_value: u64 = select(inside, vector_nan_phase, zero_f)\n")
    old_phase, new_phase = records["original-phase.hepta"], sources["phase.hepta"]
    need(old_phase.count(before) == new_phase.count(after) == 1
         and old_phase.replace(before, after, 1) == new_phase,
         "every phase source byte restored except the explicit broadcast-seed phase correction")
    regression = document("phase-regression-v2-report.json")
    cases = document("phase-regression-v2-cases.json")
    need(regression["status"] == "PASS_TARGETED_REGRESSION_ONLY"
         and regression["cases"] == regression["fixed_backward_calls"]
         == regression["fixed_gradient_matches"] == len(cases) == 54
         and regression["old_expected_numerical_mismatches"] == 24
         and regression["full_component_qualified"] is False
         and regression["canonical_credit"] is False
         and regression["native_executed"] is True and regression["pytorch_executed"] is True
         and regression["single_function_change_verified"] is True
         and regression["cases_sha256"] == sha(records["phase-regression-v2-cases.json"])
         and regression["script_sha256"] == sha(records["phase-regression-v2.py"])
         and regression["case_script_sha256"] == sha(sources["broadcast_phase/qualify.py"])
         and len(regression["oracle_checks"]) == 11
         and all(x is True for x in regression["oracle_checks"].values()),
         "54 actual native/Torch comparisons retain narrow qualification scope and original scripts")
    need(regression["builds"]["fixed"] == dict(source_sha256=source, native_sha256=image)
         and regression["builds"]["old"]["source_sha256"] == transition["old_source_sha256"],
         "old and repaired native identity linkage")
    old_mismatches = 0
    for row in cases:
        need(len(bytes.fromhex(row["expected_gradient_hex"])) == row["n"] * 4,
             "complete expected F32 gradient extent")
        for name in ("old", "fixed"):
            actual = row["observations"][name]
            match = actual["gradient_hex"] == row["expected_gradient_hex"]
            need(actual["gradient_matches"] is match, "reported gradient match equals actual bytes")
            terminal_counts = actual["terminal_counts"]
            need(terminal_counts["valid_descriptors"] == 0
                 and terminal_counts["live_objects"][2] == 0
                 and terminal_counts["live_objects"][3] == 0,
                 "both original and repaired sessions release public tensor owners")
            if name == "fixed":
                need(match, "every repaired gradient is bit-exact")
            elif not match:
                old_mismatches += 1
    need(old_mismatches == 24, "all twenty-four old numerical failures remain visible")
    full_failure = document("original-full9672-failure.json")
    broadcast_failure = document("original-broadcast216-failure.json")
    need(full_failure["status"] == broadcast_failure["status"] == "FAIL"
         and full_failure["runtime_qualified"] is False
         and broadcast_failure["runtime_qualified"] is False,
         "both incomplete and failed full qualification records remain FAIL")
    processes = document("original-full9672-processes.json")
    process = processes[-1]
    need(process["stage"] == "qualify" and process["timed_out"] is True
         and process["exit_code"] == -15 and 1800 <= process["seconds"] < 1810,
         "original 1800-second child timeout is preserved")
    need("root-gradient" in broadcast_failure["traceback"]
         and "'ef00c0ff', '6df5c67f'" in broadcast_failure["traceback"],
         "original root gradient mismatch remains unmodified")
    for name, count in (("torch-slope3792-report.json", 3792), ("torch-broadcast216-report.json", 216)):
        report = document(name)
        need(report["status"] == "OBSERVED_NOT_NATIVE_QUALIFICATION"
             and report["cases"] == len(report["rows"]) == count
             and report["native_executed"] is False and report["pytorch_executed"] is True
             and len(report["oracle_checks"]) == 11
             and all(x is True for x in report["oracle_checks"].values()),
             "Torch-only characterization is not native qualification")
    smoke = document("initial-smoke336-report.json")
    need(smoke["status"] == "PASS_NATIVE_SMOKE_ONLY" and smoke["cases"] == 336
         and smoke["backward_cases"] == 294 and smoke["forward_refusals"] == 42
         and smoke["full_qualification"] is False,
         "bounded smoke keeps its original partial scope")
    return dict(schema="heptatorch.leaky-phase-fix-compact-readback.v1",
                status="PASS_OFFLINE_REPORT_CONSISTENCY_ONLY",
                manifest_sha256=sha(raw_manifest), sources=len(sources), records=len(records),
                verified_payload_files=len(payload_paths), targeted_cases=54,
                preserved_old_numerical_mismatches=24, source_controls=101,
                original_timeout_preserved=True, original_broadcast_failure_preserved=True,
                source_sha256=source, native_sha256=image,
                decoded_records_equal_durable_originals=raw_root is not None,
                source_snapshots_equal_component=repository is not None,
                native_code_reexecuted_by_reader=False, pytorch_reexecuted_by_reader=False,
                full_runtime_qualification_complete=False, complete_raw_archives_included=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--raw-root", type=Path)
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = run(args.directory, args.raw_root, args.repository)
    raw = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(raw)
    print(raw, end="")
