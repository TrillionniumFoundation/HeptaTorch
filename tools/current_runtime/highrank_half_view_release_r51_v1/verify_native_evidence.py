#!/usr/bin/env python3
"""Verify complete source, cold-build, native and frozen-comparison records."""
import base64
import hashlib
import importlib.util
import json
import struct
import sys
import zlib
from pathlib import Path


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frames(raw):
    out, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), "complete wire header")
        magic, count = struct.unpack_from("<8sQ", raw, at)
        need(magic == b"HTOWNS01" and count <= len(raw) - at - 16, "complete framed payload")
        out.append(raw[at + 16:at + 16 + count])
        at += 16 + count
    need(at == len(raw), "no trailing wire bytes")
    return out


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize, "use python3 -I -S -B")
    here = Path(__file__).absolute().parent
    manifest_raw = (here / "NATIVE_EVIDENCE.json").read_bytes()
    manifest = json.loads(manifest_raw)
    encoded = (here / "NATIVE_EVIDENCE.zlib.b64").read_bytes()
    need(pin(encoded) == manifest["encoded"], "complete encoded archive identity")
    reader = zlib.decompressobj()
    raw = reader.decompress(base64.b64decode(b"".join(encoded.split()), validate=True)) + reader.flush()
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail and pin(raw) == manifest["decoded"], "complete single decoded archive identity")
    records = json.loads(raw)
    need(set(records) == set(manifest["files"]), "complete archive census")
    files = {}
    for name, value in records.items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "relative archive member")
        data = base64.b64decode(value, validate=True)
        need(pin(data) == manifest["files"][name], "complete member identity: " + name)
        files[name] = data

    def read(name):
        return json.loads(files[name])

    source, index, cold = (read(name) for name in ("source/REPORT.json", "source/STATIC_SOURCE_INDEX.json", "cold/build.json"))
    native = manifest["native_image"]
    need(source["status"] == "PASS_HIGHRANK_HALF_VIEW_RELEASE_SOURCE_ONLY" and source["counts"] == {"functions": 4456, "blocks": 44299, "instructions": 211425}, "actual complete source result")
    need(source["changed_functions"] == ["unifiedhalf2876_previous_tensor_row_release"] and not source["added_functions"] and source["changed_client_files"] == 0, "single existing function scope")
    need(all(source[name] for name in ("all110_exact_inverse", "all64_original14_passed", "all_native_ssa_passed", "all_declarations_unique")), "complete source gates")
    need(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["link_exit"] == 0 and cold["units_planned"] == len(cold["units"]) == 64 and not cold["objects_reused"] and cold["all_inputs_unchanged"], "actual original64 fresh cold build")
    need(len(cold["processes"]) == 65 and all(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"] for row in cold["processes"]), "64 compiler and one linker completion")
    need(all(row["compiler_exit"] == 0 for row in cold["units"]), "all compiler exit codes")
    need(cold["limits"] == source["limits"] == index["limits"] and len(cold["limits"]) == 14, "unchanged original14 limits")
    need({"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]} == native and native["bytes"] <= cold["limits"]["image_bytes"], "actual image identity and capacity")
    need(cold["source_sha256"] == index["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"], "native/source binding")

    original_dir = here.parent / "original_cast_local_native_r49_v1"
    for name in ("run.py", "records.py"):
        need((original_dir / name).read_bytes() == files["original-runner/" + name], "unchanged original observation driver")
    spec = importlib.util.spec_from_file_location("frozen_view_release_records", original_dir / "records.py")
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    original_package = here.parent / "unified_public_interfaces_original3043_records_r47_v1"
    plan, expected = original.load_population(original_package)
    observer, custody = original.load_observer(original_package)
    selected = [408, 409, 410, 411, 412, 413, 606, 607, 608, 609, 610, 611]
    for label, role, ids in (("original409-matching", "matching", [409]), ("original12-matching", "matching", selected), ("original12-canonical", "canonical", selected)):
        prefix = "view-release-v1-" + label
        report = read(prefix + "/REPORT.json")
        need(report["status"] == "PASS_CURRENT_HOST_ORIGINAL_CASE_COMPARISON" and report["counts"] == {"cases": len(ids), "observed": len(ids), "matched": len(ids), "mismatched": 0, "fields": 0, "errors": 0, "values": len(ids)}, "actual complete original representative result")
        need(report["selected_case_ids"] == ids and not report["complete_selected_population"], "honest original subset identity")
        need({key: report["native"][key] for key in ("bytes", "sha256")} == native and report["client_role"] == role, "actual native/client binding")
        need(report["source_index"]["sha256"] == pin(files["source/STATIC_SOURCE_INDEX.json"])["sha256"], "actual source index binding")
        client_key = "client14" if role == "matching" else "canonical_client14"
        need(report["client14"] == {name: {key: value[key] for key in ("bytes", "sha256")} for name, value in index[client_key].items()}, "whole original client tree binding")
        need(read(prefix + "/ORIGINAL_FUNCTION_CUSTODY.json") == custody and read(prefix + "/SELECTED_CASES.json") == [plan["cases"][case_id] for case_id in ids], "complete frozen functions and selected inputs")
        observations = read(prefix + "/OBSERVATIONS.json")
        need([row["case_id"] for row in observations] == ids and read(prefix + "/DIFFERENCES.json") == [], "complete ordered original observations")
        for observation in observations:
            differences = observer["diff"](expected[observation["case_id"]], observation)
            need(not differences, "independently recomputed strict frozen comparison")
        for batch in report["batches"]:
            need(batch["status"] == "PASS_CURRENT_HOST_RELEASE_AUDIT_AND_WHOLE_WIRE_REPLAY" and batch["audit_after_release"] and batch["replay"]["whole_requests_responses_equal"], "complete release/audit/replay")
            for terminal in (batch["native_terminal"], batch["replay"]["terminal"]):
                need(terminal["exit_code"] == 0 and terminal["clean_eof"] and not terminal["cleanup_errors"] and terminal["attempted_frames"] == terminal["completed_frames"] and terminal["binary_before"] == terminal["binary_after"] == native, "complete clean native lifecycle")
            base = prefix + "/batches/" + f'{batch["index"]:04d}'
            for name in ("requests.frames.bin", "responses.frames.bin"):
                need(files[base + "/native/" + name] == files[base + "/replay/" + name], "whole exact wire replay")
        for name, identity in report["artifacts"].items():
            need(pin(files[prefix + "/" + name]) == identity, "report/complete artifact binding")

    for role in ("matching", "canonical"):
        prefix = "view-release-v1-stress-" + role
        report = read(prefix + "/REPORT.json")
        need(report["status"] == "PASS_NATIVE_HIGHRANK_HALF_LEAF_GRADIENT" and report["counts"] == {"cases": 12, "passed": 12} and report["native"] == native, "actual independent pressure result")
        need(report["probe"] == pin(files["probe_native.py"]) and report["unchanged_native"] and report["unchanged_probe"] and report["unchanged_complete_client_tree"], "unchanged native pressure inputs")
        need({(row["dtype"], row["rank"], row["empty"]) for row in report["cases"]} == {(dtype, rank, empty) for dtype in ("float16", "bfloat16") for rank in (5, 6, 64) for empty in (False, True)}, "complete pressure population")
        for row in report["cases"]:
            need(row["status"] == "PASS" and not row["cleanup_errors"] and len(row["backward"]) == 3, "complete pressure lifecycle")
            for step, backward in enumerate(row["backward"], 1):
                need(backward["result"] is None and backward["gradient_version"] == step and backward["audit_passed"] and backward["repeated_query_release"] and backward["private_gradient_republished"], "native gradient version, publication and audit")
            label = row["dtype"] + "-r" + str(row["rank"]) + ("-empty" if row["empty"] else "-dense")
            terminal = read(prefix + "/" + label + "/transport.json")
            need(terminal["exit_code"] == 0 and terminal["clean_eof"] and not terminal["cleanup_errors"] and terminal["binary_before"] == terminal["binary_after"] == native, "pressure process completion")

    old, new = read("baseline/diagnostic-REPORT.json"), read("view-release-v1-exact-prefix/REPORT.json")
    need(old["exact_response_prefix"] and new["exact_response_prefix"] and old["prefix_frames"] == new["prefix_frames"] == 3246, "exact original failing-state prefix")
    need(old["failed_original_command"] == new["failed_original_command"] and "status 9" in old["diagnostic_queries"][4]["error"]["message"], "preserved actual original release failure")
    need(all(row["status"] == 0 for row in new["diagnostic_queries"]) and new["native_sha256"] == native["sha256"], "actual same release and post-release audit now succeed")
    before = frames(files["baseline/diagnostic/responses.frames.bin"])
    after = frames(files["view-release-v1-exact-prefix/native/responses.frames.bin"])
    need(len(before) == len(after) == 3252 and [i for i, pair in enumerate(zip(before, after)) if pair[0] != pair[1]] == [3250], "only previously rejected release response changes")
    need(files["baseline/diagnostic/requests.frames.bin"] == files["view-release-v1-exact-prefix/native/requests.frames.bin"], "identical complete diagnostic requests")
    original_prefix = frames(files["baseline/original-prefix/responses.frames.bin"])
    need(before[:3246] == after[:3246] == original_prefix[:3246], "complete original response prefix equality")
    need(not manifest["original196_qualified"] and not manifest["full_PyTorch_qualified"], "honest population boundary")
    for name in ("SOURCE.py", "PATCH_SPEC.json", "HELPERS.hepta", "DEPENDENCIES.json"):
        need((here / name).read_bytes() == files["recipe/" + name], "current complete recipe equals executed recipe")
    need((here / "NATIVE_EVIDENCE.json").read_bytes() == manifest_raw and (here / "NATIVE_EVIDENCE.zlib.b64").read_bytes() == encoded, "unchanged complete evidence inputs")
    print(json.dumps({"status": "PASS_VIEW_RELEASE_NATIVE_RECORDS", "files": len(files), "fresh_compilers": 64, "link": 1, "original_representatives_per_client": 12, "independent_strict_comparison": True, "leaf_pressure_passed": 24, "live_gradient_audits": 72, "exact_original_prefix_frames": 3246, "original196_qualified": False, "native_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
