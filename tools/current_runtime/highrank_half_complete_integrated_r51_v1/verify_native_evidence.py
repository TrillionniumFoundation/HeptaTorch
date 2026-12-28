#!/usr/bin/env python3
"""Verify complete cold/native records without rerunning the executable."""
import base64
import hashlib
import json
import sys
import zlib
from pathlib import Path


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize, "use python3 -I -S -B")
    here = Path(__file__).absolute().parent
    manifest_raw = (here / "NATIVE_EVIDENCE.json").read_bytes()
    manifest = json.loads(manifest_raw)
    encoded = (here / "NATIVE_EVIDENCE.zlib.b64").read_bytes()
    need(pin(encoded) == manifest["encoded"], "complete transport identity")
    reader = zlib.decompressobj()
    raw = reader.decompress(base64.b64decode(b"".join(encoded.split()), validate=True)) + reader.flush()
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail and pin(raw) == manifest["decoded"], "one exact complete decoded archive")
    records = json.loads(raw)
    need(set(records) == set(manifest["files"]), "complete archive member census")
    files = {}
    for name, value in records.items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "relative record member")
        data = base64.b64decode(value, validate=True)
        need(pin(data) == manifest["files"][name], "whole record identity: " + name)
        files[name] = data

    def read(name):
        return json.loads(files[name])

    source = read("full35-v1/REPORT.json")
    index = read("full35-v1/STATIC_SOURCE_INDEX.json")
    cold = read("cold-full35-v1/build.json")
    native = manifest["native_image"]
    need(source["status"] == "PASS_HIGHRANK_HALF_COMPLETE_INTEGRATED_SOURCE_ONLY" and source["counts"] == {"functions": 4456, "blocks": 44297, "instructions": 211418}, "actual complete source result")
    need(all(source[key] for key in ("all110_exact_inverse", "all64_original14_passed", "all_declarations_unique", "all_native_ssa_passed")), "actual complete source gates")
    need(source["changed_client_files"] == 3 and len(source["changed_functions"]) == 35 and len(source["added_functions"]) == 1, "actual integrated scope")
    need(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["link_exit"] == 0 and cold["units_planned"] == len(cold["units"]) == 64 and not cold["objects_reused"] and cold["all_inputs_unchanged"], "fresh original64 cold build")
    need(len(cold["processes"]) == 65 and all(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"] for row in cold["processes"]), "all64 compilers plus link completed")
    need(all(row["compiler_exit"] == 0 for row in cold["units"]), "every compiler succeeded")
    need(cold["limits"] == index["limits"] == source["limits"] and len(cold["limits"]) == 14, "unchanged original limits")
    need({"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]} == native and native["bytes"] <= cold["limits"]["image_bytes"], "complete actual image identity and capacity")
    need(cold["source_sha256"] == index["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"], "actual image/source binding")
    for role in ("matching", "canonical"):
        prefix = "full35-v1-stress-" + role
        probe = read(prefix + "/REPORT.json")
        need(probe["status"] == "PASS_NATIVE_HIGHRANK_HALF_LEAF_GRADIENT" and probe["counts"] == {"cases": 12, "passed": 12} and probe["native"] == native, "actual twelve-case native result")
        need(probe["unchanged_native"] and probe["unchanged_probe"] and probe["unchanged_complete_client_tree"] and not probe["original196_qualification"], "unchanged probe inputs and population boundary")
        combinations = {(row["dtype"], row["rank"], row["empty"]) for row in probe["cases"]}
        need(combinations == {(dtype, rank, empty) for dtype in ("float16", "bfloat16") for rank in (5, 6, 64) for empty in (False, True)}, "complete independent pressure population")
        for row in probe["cases"]:
            need(row["status"] == "PASS" and not row["cleanup_errors"] and len(row["backward"]) == 3, "complete three-step leaf lifecycle")
            for step, backward in enumerate(row["backward"], 1):
                need(backward["result"] is None and backward["gradient_version"] == step and backward["audit_passed"] and backward["repeated_query_release"] and backward["private_gradient_republished"], "exact version, publication and live audit result")
            label = row["dtype"] + "-r" + str(row["rank"]) + ("-empty" if row["empty"] else "-dense")
            terminal = read(prefix + "/" + label + "/transport.json")
            need(terminal["exit_code"] == 0 and terminal["clean_eof"] and not terminal["cleanup_errors"] and terminal["binary_before"] == terminal["binary_after"] == native, "clean unchanged native lifecycle")
    original = read("full35-v1-first12-matching/REPORT.json")
    need(original["status"] == "FAIL_CURRENT_HOST_ORIGINAL_CASE_EXECUTION" and original["counts"]["observed"] == original["counts"]["matched"] == 1, "preserved failed original representative run")
    need(len(read("full35-v1-first12-matching/OBSERVATIONS.json")) == 2 and read("full35-v1-first12-matching/DIFFERENCES.json") == [], "two observations precede failing second-case release")
    diagnosis = read("full35-v1-release-diagnostic/REPORT.json")
    need(diagnosis["exact_response_prefix"] and diagnosis["prefix_frames"] == 3246 and diagnosis["native_sha256"] == native["sha256"], "actual exact original prefix replay")
    queries = diagnosis["diagnostic_queries"]
    need(all(queries[i]["status"] == 0 for i in (0, 1, 2, 3, 5)) and "status 9" in queries[4]["error"]["message"], "healthy metadata/graph/audit with atomic release rejection")
    need(not manifest["original196_qualified"] and not manifest["full_PyTorch_qualified"], "bounded qualification with open release blocker")
    for name in ("SOURCE.py", "PATCH_SPEC.json", "HELPERS.hepta", "DEPENDENCIES.json", "COMPOSITION.json"):
        need((here / name).read_bytes() == files["recipe/" + name], "current recipe equals executed archived recipe")
    need((here / "NATIVE_EVIDENCE.json").read_bytes() == manifest_raw and (here / "NATIVE_EVIDENCE.zlib.b64").read_bytes() == encoded, "unchanged complete record inputs")
    print(json.dumps({"status": "PASS_NATIVE_RECORDS_WITH_OPEN_VIEW_RELEASE", "files": len(files), "fresh_compilers": 64, "link": 1, "leaf_pressure_passed": 24, "live_gradient_audits": 72, "original196_qualified": False, "native_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
