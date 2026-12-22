#!/usr/bin/env python3
"""SOURCE-only regression for strict native-result classification and full raw file transport."""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py"
common_raw = COMMON.read_bytes()
if len(common_raw) != 5155 or hashlib.sha256(common_raw).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("whole original common")
C = types.ModuleType("allocation_controls_custody")
C.__file__ = str(COMMON)
exec(compile(common_raw, str(COMMON), "exec", dont_inherit=True, optimize=0), C.__dict__)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "actual isolated CPython3.12 SOURCE-only execution")
    out = args.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh complete SOURCE regression output")
    out.mkdir(parents=True)
    inputs = C.Inputs()
    report = dict(schema="heptatorch.nested-allocation.SOURCE-controls.v1",
        status="FAIL_SOURCE_CONTROLS", actual_CPython=True,
        actual_native=False, actual_HIA=False, actual_Torch=False,
        synthetic_response_classification_only=True, real_file_IO_and_full_transport=True,
        cases=[], error=None)
    primary = None
    try:
        raw = inputs.bind(HERE / "allocation-input.json", args.input_sha256)
        I = C.decode(raw)
        pin = I["program"]
        path = C.relative(ROOT, pin["path"])
        body = inputs.bind(path, pin)
        D = inputs.module(path, pin, "allocation_source_regression_target")
        C.need(D.whole(body) == {k:pin[k] for k in ("blob_sha", "bytes", "sha256")},
               "entire actual target driver compiled, no extracted substitute")
        original, success, changed = b"original-real-byte-domain", b"successful-real-byte-domain", b"different-owner"
        base = dict(started=True, exit_code=0, stdout_EOF=True, stderr_EOF=True,
            limit_applied_before_exec=True, timed_out=False, forced_cleanup=False,
            protocol_valid=True, error=None, stderr=dict(bytes=0, sha256=hashlib.sha256(b"").hexdigest()),
            returned_bytes=64, actual_status=0,
            complete_records=[dict(opcode=57, value=1, payload_hex="")])
        accepted = {"BACKWARD_SUCCESS_EXACT_OWNER", "EMPTY_READ_SUCCESS_EXACT_OWNER",
                    "ALLOCATION3_EXACT_OWNER_ROLLBACK"}
        def one(name, row, after, expected):
            value = D.classify(row, after, original, success)
            full = dict(name=name, input=copy.deepcopy(row), returned_owner=(
                None if after is None else D.whole(after)),
                expected_classification=expected, actual_classification=value,
                synthetic_only=True, status="PASS" if value == expected else "FAIL")
            report["cases"].append(full)
            C.need(value == expected, "actual complete driver classification: " + name)

        one("valid-backward-whole-owner", copy.deepcopy(base), success, "BACKWARD_SUCCESS_EXACT_OWNER")
        empty = copy.deepcopy(base)
        empty["complete_records"] = [dict(opcode=98, value=0, payload_hex="")]
        one("valid-empty98-whole-owner", empty, original, "EMPTY_READ_SUCCESS_EXACT_OWNER")
        refused = copy.deepcopy(base)
        refused.update(returned_bytes=32, actual_status=3, complete_records=[])
        one("valid-allocation3-whole-rollback", refused, original, "ALLOCATION3_EXACT_OWNER_ROLLBACK")

        process_mutations = [
            ("exit-one", "exit_code", 1), ("signal-minus-nine", "exit_code", -9),
            ("boolean-exit", "exit_code", False), ("not-started", "started", False),
            ("stdout-not-EOF", "stdout_EOF", False), ("stderr-not-EOF", "stderr_EOF", False),
            ("limit-not-applied", "limit_applied_before_exec", False),
            ("timeout", "timed_out", True), ("forced-cleanup", "forced_cleanup", True),
            ("protocol-incomplete", "protocol_valid", False),
            ("recorded-error", "error", "actual process error"),
            ("nonempty-stderr", "stderr", dict(bytes=1, sha256=hashlib.sha256(b"x").hexdigest())),
        ]
        for name, key, value in process_mutations:
            row = copy.deepcopy(refused)
            row[key] = value
            one(name, row, original, "NONQUALIFYING_PROCESS_OR_PROTOCOL")
        wrong = copy.deepcopy(refused)
        wrong["actual_status"] = 7
        one("unrelated-native-status", wrong, original, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        wrong = copy.deepcopy(base)
        wrong["actual_status"] = False
        one("boolean-native-status", wrong, success, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        one("allocation3-changes-whole-owner", copy.deepcopy(refused), changed, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        one("backward-wrong-whole-owner", copy.deepcopy(base), changed, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        one("empty98-changes-whole-owner", copy.deepcopy(empty), changed, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        one("missing-returned-owner", copy.deepcopy(base), None, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        for name, field, value in [
            ("wrong-opcode", "opcode", 98), ("wrong-value", "value", 2),
            ("boolean-value", "value", True), ("nonempty-payload", "payload_hex", "00"),
            ("nonstring-payload", "payload_hex", b"")]:
            wrong = copy.deepcopy(base)
            wrong["complete_records"][0][field] = value
            if type(value) is bytes:
                # Retain the non-JSON Python type explicitly; the tested object remains unchanged.
                actual = D.classify(wrong, success, original, success)
                report["cases"].append(dict(name=name, synthetic_only=True, input_payload_type="bytes",
                    expected_classification="UNEXPECTED_CLEAN_NATIVE_RESPONSE",
                    actual_classification=actual, status="PASS" if actual == "UNEXPECTED_CLEAN_NATIVE_RESPONSE" else "FAIL"))
                C.need(actual == "UNEXPECTED_CLEAN_NATIVE_RESPONSE", "nonstring record payload refused")
            else:
                one(name, wrong, success, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        wrong = copy.deepcopy(base)
        wrong["complete_records"] = []
        one("missing-success-record", wrong, success, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        wrong = copy.deepcopy(refused)
        wrong["complete_records"] = [dict(opcode=57, value=1, payload_hex="")]
        one("error-with-partial-record", wrong, original, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        wrong = copy.deepcopy(base)
        wrong["returned_bytes"] = 96
        one("wrong-complete-response-length", wrong, success, "UNEXPECTED_CLEAN_NATIVE_RESPONSE")
        wrong = copy.deepcopy(base)
        wrong.pop("stdout_EOF")
        one("missing-EOF-field", wrong, success, "NONQUALIFYING_PROCESS_OR_PROTOCOL")
        wrong = copy.deepcopy(base)
        wrong.pop("stderr")
        one("missing-complete-stderr", wrong, success, "NONQUALIFYING_PROCESS_OR_PROTOCOL")
        C.need(len(report["cases"]) == 31
               and all(x["status"] == "PASS" for x in report["cases"])
               and sum(x["actual_classification"] in accepted for x in report["cases"]) == 3,
               "three explicit synthetic positives and twenty-eight strict rejections")

        evidence = D.RawEvidence(out / "actual-file-IO")
        data = bytes(range(256)) * 300
        large = evidence.capture("original-large", data)
        duplicate = evidence.capture("duplicate-large", data)
        blank = evidence.capture("empty", b"")
        C.need(large == duplicate and len(evidence.rows) == 2,
               "real complete deduplicated large and empty files")
        stream = io.StringIO()
        evidence.transport(stream)
        wire = stream.getvalue().encode("utf-8")
        C.write_bytes(out / "complete-source-console-transport.txt", wire)
        import base64
        reconstructed, current, seen = {}, None, set()
        for line in wire.decode("utf-8").splitlines():
            C.need(line.startswith(D.RAW_MARKER), "exact complete transport marker")
            row = C.decode(line[len(D.RAW_MARKER):].encode("utf-8"))
            name = row["path"]
            if row["kind"] == "begin":
                C.need(current is None and name not in seen, "unique ordered begin")
                current = dict(path=name, parts=[], identity=row["complete_identity"],
                               count=row["part_count"], labels=row["labels"])
            elif row["kind"] == "part":
                C.need(current is not None and current["path"] == name
                       and row["ordinal"] == len(current["parts"])
                       and row["offset_bytes"] == sum(len(p) for p in current["parts"]),
                       "ordered complete part offset and path")
                part = base64.b64decode(row["base64"], validate=True)
                C.need(len(part) == row["bytes"] <= D.RAW_PART
                       and hashlib.sha256(part).hexdigest() == row["sha256"],
                       "actual whole binary part readback")
                current["parts"].append(part)
            else:
                C.need(row["kind"] == "end" and current is not None and current["path"] == name,
                       "complete terminal marker")
                restored = b"".join(current["parts"])
                C.need(len(current["parts"]) == row["part_count"] == current["count"]
                       and len(restored) == row["complete_bytes"]
                       and D.whole(restored) == row["complete_identity"] == current["identity"],
                       "whole raw transport reconstruction and all three identities")
                reconstructed[name] = restored
                seen.add(name)
                current = None
        C.need(current is None and reconstructed == {large["path"]:data, blank["path"]:b""},
               "complete original bytes including every binary value and empty file")
        report.update(status="PASS_ALLOCATION_CLASSIFICATION_AND_RAW_TRANSPORT_SOURCE_ONLY",
            classification_cases=len(report["cases"]), positive_cases=3, rejection_cases=28,
            actual_transport=dict(complete_bytes=len(wire), identity=D.whole(wire),
                reconstructed_files=[dict(path=p, identity=D.whole(v)) for p,v in sorted(reconstructed.items())],
                full_large_bytes=76800, large_parts=3, empty_parts=0),
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
