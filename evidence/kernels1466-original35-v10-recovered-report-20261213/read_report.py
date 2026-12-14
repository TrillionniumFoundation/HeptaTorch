#!/usr/bin/env python3
"""Read the recovered historical outer report; do not qualify another image."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_SHA = "29c5eeaaab03bed3fbb5acf6dcef4c65d9b2d8df631ea6e72bce3524637f28f5"
PACKED_SHA = "69bdb2eba9ec0a45022179c1d600fae88f5c4b3de5cceef3f85c4b02eaaaa167"
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def document(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def read_report():
    packed = (HERE / "outer-report.json.xz").read_bytes()
    need(digest(packed) == PACKED_SHA, "complete recovered compressed report")
    reader = lzma.LZMADecompressor()
    raw = reader.decompress(packed)
    need(reader.eof and not reader.unused_data, "one complete XZ stream")
    need(len(raw) == 1095621 and digest(raw) == RAW_SHA, "entire historical report bytes")
    retrieval = document((HERE / "retrieval.json").read_bytes())
    need(retrieval["source"]["sha256"] == RAW_SHA
         and retrieval["source"]["size"] == len(raw), "original remote file identity")
    offset = 0
    for row in retrieval["chunks"]:
        need(row["offset"] == offset and row["version"] == retrieval["source"]["version"],
             "continuous chunks of one unchanged remote file version")
        end = row["next_offset"]
        need(offset < end <= len(raw) and end - offset <= 65536, "bounded original chunk")
        need(digest(raw[offset:end]) == row["chunk_sha256"], "every original chunk SHA-256")
        need(row["eof"] == (end == len(raw)), "original EOF observation")
        offset = end
    need(offset == len(raw) and len(retrieval["chunks"]) == 17, "all seventeen complete chunks")
    report = document(raw)
    need(report["status"] == "PASS_ACTUAL_1466_ORIGINAL35_AND_F64", "actual stored outer result")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE,
         "historical kernels1466 subject, without successor acceptance")
    need(report["groups"] == report["original_groups"] == 35
         and report["cases"] == report["original_cases"] == 16365
         and report["mandatory_F64_cases"] == 1124
         and report["mandatory_F64_sessions"] == 1175, "all reported original denominators")
    need(report["all_inputs_unchanged"] is True
         and report["historical_numerical_qualification_transferred"] is False
         and report["full_pytorch_rewrite_complete"] is False,
         "unchanged reported scope and completeness limits")
    names = ["strict-reference-custody", "all-original-source-gates",
             "F64-complete-native-and-physical", "all-original35-native-and-physical"]
    need([x["name"] for x in report["stages"]] == names, "all four reported execution phases")
    stages = []
    for stage in report["stages"]:
        receipt = stage["receipt"]
        need(receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
             and receipt["stderr_EOF"] is True and receipt["stderr_bytes"] == 0
             and receipt["forced_cleanup"] is False and receipt["cleanup_errors"] == [],
             "reported original successful exit and complete streams")
        stages.append({"name": stage["name"], "budget_seconds": stage["budget_seconds"],
                       **{key: receipt[key] for key in ("exit_code", "elapsed_seconds",
                          "stdout_EOF", "stderr_EOF", "stdout_bytes", "stderr_bytes",
                          "stdout_sha256", "stderr_sha256", "forced_cleanup")}})
    return dict(schema="heptatorch.kernels1466-v10.outer-report-recovery.v1",
        status="PASS_EXACT_HISTORICAL_OUTER_REPORT_RECOVERY",
        historical_report_status=report["status"], original_report_sha256=RAW_SHA,
        source_sha256=SOURCE, native_sha256=IMAGE, groups=35, cases=16365,
        mandatory_F64_cases=1124, mandatory_F64_sessions=1175, stages=stages,
        reported_input_records=len(report["inputs"]),
        reported_downstream_sha256={key: report[key] for key in
            ("source_gate_sha256", "f64_report_sha256", "original35_report_sha256")},
        original_remote_launch_outcome_no_longer_unobserved=True,
        historical_raw_native_trees_recovered_here=False,
        original_stage_streams_replayed_by_this_reader=False,
        full_downstream_numerical_evidence_revalidated_here=False,
        successor1888_qualification_inherited=False,
        native_executed=False, torch_executed=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = read_report()
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "historical_report_status", "groups", "cases", "mandatory_F64_cases")}))


if __name__ == "__main__":
    main()
