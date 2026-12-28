#!/usr/bin/env python3
"""Verify the complete recorded native flag/fill evidence, without replay."""
import base64
import hashlib
import json
import zlib
from pathlib import Path

HERE = Path(__file__).absolute().parent


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    index = json.loads((HERE / "PUBLIC_LEAF_EVIDENCE.json").read_bytes())
    encoded = (HERE / "PUBLIC_LEAF_EVIDENCE.zlib.b64").read_bytes()
    need(pin(encoded) == index["encoded"], "encoded evidence identity")
    decoded = zlib.decompress(base64.b64decode(encoded, validate=False))
    need(pin(decoded) == index["decoded"], "decoded evidence identity")
    packed = json.loads(decoded)
    need(set(packed) == set(index["files"]), "complete evidence membership")
    files = {name: base64.b64decode(value, validate=True) for name, value in packed.items()}
    for name, raw in files.items():
        need(pin(raw) == index["files"][name], "member identity: " + name)
    reports = {}
    for phase in ("r50-flags", "r50-fill", "r51-flags"):
        for client in ("matching", "canonical"):
            name = phase + "-" + client
            report = json.loads(files[name + "/REPORT.json"])
            reports[name] = report
            need(report["counts"]["cases"] == 12, "complete independent population")
            need(report["unchanged_inputs"], "native/client input stability")
            need(not report["original196_qualification"], "population scope")
            expected_passed = 0 if phase == "r50-flags" else 12
            need(report["counts"]["passed"] == expected_passed, "actual phase result")
            for row in report["cases"]:
                need(not row["cleanup_errors"], "clean native ownership")
                if phase == "r50-flags":
                    need(row["constructor"] and row["stage"] == "disable_requires_grad", "original failure stage")
                    need(row["error"]["type"] == "NativeError", "original native rejection")
                else:
                    need(row["status"] == "PASS" and row["stage"] == "complete", "complete native probe")
                    need(row["fill"]["version_delta"] == 1, "one native fill version increment")
                    if phase == "r51-flags":
                        need(row["disabled"] and row["enabled"], "both native flag transitions")
            expected_native = index["after_native_sha256"] if phase == "r51-flags" else index["before_native_sha256"]
            need(report["native_sha256"] == expected_native, "phase native identity")
    cold = json.loads(files["qualification/build.json"])
    need(cold["native_sha256"] == index["after_native_sha256"], "qualified native identity")
    need(len(cold["units"]) == cold["units_planned"] == 64, "original 64 compiler units")
    need(len(cold["processes"]) == 65 and all(unit["compiler_exit"] == 0 for unit in cold["units"]), "64 successful compiler invocations plus one link")
    need(cold["link_exit"] == 0 and not cold["objects_reused"] and cold["all_inputs_unchanged"], "fresh cold build")
    source = json.loads(files["qualification/source-report.json"])
    need(source["native_only"] and source["changed_client_files"] == 0, "source-only flag overlay")
    need(source["changed_functions"] == ["leaf_requires_grad"], "one changed HIA function")
    need(source["all110_exact_inverse"] and source["all64_original14_passed"], "complete source gate")
    need(cold["limits"] == source["limits"] and len(cold["limits"]) == 14, "unchanged original limits")
    print(json.dumps({"status": "PASS_RECORDED_PUBLIC_LEAF_EVIDENCE", "archived_files": len(files), "before_flag_failures": 24, "after_flag_and_fill_passed": 24, "preexisting_fill_passed": 24, "native_replayed": False, "original196_qualified": False}, sort_keys=True))


if __name__ == "__main__":
    main()
