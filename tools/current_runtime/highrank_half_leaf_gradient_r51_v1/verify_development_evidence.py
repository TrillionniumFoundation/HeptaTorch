#!/usr/bin/env python3
"""Verify complete development records, including recorded native failures."""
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
    manifest_raw = (here / "DEVELOPMENT_EVIDENCE.json").read_bytes()
    manifest = json.loads(manifest_raw)
    encoded = (here / "DEVELOPMENT_EVIDENCE.zlib.b64").read_bytes()
    need(pin(encoded) == manifest["encoded"], "complete encoded archive identity")
    compressed = base64.b64decode(b"".join(encoded.split()), validate=True)
    reader = zlib.decompressobj()
    raw = reader.decompress(compressed) + reader.flush()
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail, "one complete zlib stream")
    need(pin(raw) == manifest["decoded"], "complete decoded archive identity")
    records = json.loads(raw)
    need(set(records) == set(manifest["files"]), "complete member census")
    files = {}
    for name, text in records.items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "regular relative archive member")
        value = base64.b64decode(text, validate=True)
        need(pin(value) == manifest["files"][name], "complete member identity: " + name)
        files[name] = value

    def read(name):
        return json.loads(files[name])

    original_ids = [2226, 2228, 2229, 2231, 2244, 2246, 2247, 2249]
    for revision in (4, 5, 6):
        native = manifest["v" + str(revision) + "_image"]
        for role in ("matching", "canonical"):
            prefix = "leaf-gradient-v" + str(revision)
            probe = read(prefix + "-after-" + role + "/REPORT.json")
            need(probe["status"] == "FAIL_NATIVE_HIGHRANK_HALF_LEAF_GRADIENT" and probe["counts"] == {"cases": 12, "passed": 0}, "recorded failed live-gradient audit")
            need(probe["native"]["sha256"] == native, "recorded probe native identity")
            need(all(row["stage"] == "gradient_1" and row["error"]["type"] == "NativeError" and "status 9" in row["error"]["message"] and not row["cleanup_errors"] for row in probe["cases"]), "twelve real audit rejections with clean terminal cleanup")
            original = read(prefix + "-original8-" + role + "/REPORT.json")
            need(original["selected_case_ids"] == original_ids, "unchanged original eight case IDs")
            need(original["status"] == "PASS_CURRENT_HOST_ORIGINAL_CASE_COMPARISON" and original["counts"] == {"cases": 8, "errors": 0, "fields": 0, "matched": 8, "mismatched": 0, "observed": 8, "values": 8}, "actual original identity8 comparison")
            need(not original["Torch_executed"] and not original["Python_numerical_fallback"] and not original["full_physical_Owner_gate"] and not original["complete_selected_population"], "subset qualification boundary")
            for batch in original["batches"]:
                need(batch["audit_after_release"] and batch["replay"]["whole_requests_responses_equal"], "exact replay and audit after release")
                for terminal in (batch["native_terminal"], batch["replay"]["terminal"]):
                    need(terminal["clean_eof"] and terminal["exit_code"] == 0 and not terminal["cleanup_errors"] and terminal["binary_before"] == terminal["binary_after"] and terminal["binary_before"]["sha256"] == native, "clean unchanged native process")
    need(manifest["qualified"] is False, "development evidence is not full qualification")
    need((here / "DEVELOPMENT_EVIDENCE.json").read_bytes() == manifest_raw and (here / "DEVELOPMENT_EVIDENCE.zlib.b64").read_bytes() == encoded, "unchanged record inputs")
    cold = read("cold-r51-leaf-gradient-v6-retry/build.json")
    need(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["units_planned"] == 64 and cold["link_exit"] == 0 and not cold["objects_reused"] and cold["all_inputs_unchanged"] and cold["native_sha256"] == manifest["v6_image"], "actual fresh v6 cold build")
    need(len(cold["limits"]) == 14 and cold["native_bytes"] <= cold["limits"]["image_bytes"], "original cold build limits")
    print(json.dumps({"status": "PASS_COMPLETE_DEVELOPMENT_RECORDS_ONLY", "files": len(files), "original_identity8_per_client": 8, "v4_live_audit_failures": 24, "v5_live_audit_failures": 24, "v6_live_audit_failures": 24, "native_executed": False, "qualified": False}, sort_keys=True))


if __name__ == "__main__":
    main()
