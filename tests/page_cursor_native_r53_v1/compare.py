#!/usr/bin/env python3
"""Compare complete finite baseline/candidate page-cursor captures and replays."""
import argparse
import hashlib
import json
from pathlib import Path

BASELINE = "3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72"
CANDIDATE = "7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505"
BOUNDARIES = [254, 255, 256, 257, 510, 511, 512, 513, 1023, 1024, 1025]


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def terminal(directory, native):
    record = json.loads((directory / "transport.json").read_bytes())
    need(record["clean_eof"] and record["process_stopped"] and record["exit_code"] == 0
         and record["error"] is None and not record["cleanup_errors"]
         and record["automatic_request_retry"] is False, "complete native process termination")
    need(record["attempted_frames"] == record["completed_frames"], "no incomplete native frame")
    need(record["binary_before"] == record["binary_after"] == native, "unchanged exact native binary")
    for name in ("frames.jsonl", "requests.frames.bin", "responses.frames.bin"):
        need(pin((directory / name).read_bytes()) == record[name], "original stream custody: " + name)
    for name, key in (("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")):
        raw = (directory / name).read_bytes()
        need(raw == b"" and pin(raw) == record[key], "empty complete native output: " + name)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    baseline, candidate = args.baseline.resolve(strict=True), args.candidate.resolve(strict=True)
    output = args.output.resolve()
    need(not output.exists(), "fresh comparison directory required")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.page_cursor_native_r53_v1.comparison.2", "status": "FAIL",
              "scope": {"finite_declared_cases_only": True, "raw_page_addresses_observed": False,
                        "full_SOURCE_admission": False, "full_3043_qualification": False,
                        "full_pytorch_rewrite_complete": False}}
    try:
        reports = [json.loads((path / "REPORT.json").read_bytes()) for path in (baseline, candidate)]
        for path, original, expected in zip((baseline, candidate), reports, (BASELINE, CANDIDATE)):
            need(original["status"] == "PASS" and original["passed"] == original["total"] == 12
                 and original["inputs_unchanged"] is True, "complete successful 12-case input")
            need(pin((path / "CONTROLLER.py").read_bytes()) == original["runner"],
                 "complete preserved original controller")
            need(len(original["cases"]) == 12 and len({case["case"] for case in original["cases"]}) == 12,
                 "twelve distinct complete case records")
            need(original["native"]["sha256"] == expected and original["boundaries"] == BOUNDARIES,
                 "fixed native endpoint and unchanged finite boundaries")
            need(original["scope"]["full_SOURCE_admission"] is False
                 and original["scope"]["full_3043_qualification"] is False
                 and original["scope"]["full_pytorch_rewrite_complete"] is False,
                 "finite evidence must not assert broader qualification")
        need(reports[0]["client_files"] == reports[1]["client_files"]
             and reports[0]["runner"] == reports[1]["runner"], "same complete client and runner")
        for name, key in (("plan.json", "plan"), ("observations.json", "observations")):
            raw = [(path / name).read_bytes() for path in (baseline, candidate)]
            need(raw[0] == raw[1] and all(pin(value) == original[key]
                                       for value, original in zip(raw, reports)),
                 "full byte-identical " + name)
        need([case["case"] for case in reports[0]["cases"]] ==
             [case["case"] for case in reports[1]["cases"]], "same complete case ordering")
        comparisons = []
        for left, right in zip(reports[0]["cases"], reports[1]["cases"]):
            name = left["case"]
            need(left["status"] == right["status"] == "PASS"
                 and left["frame_count"] == right["frame_count"]
                 and left["all_original_request_response_frames_equal"]
                 and right["all_original_request_response_frames_equal"], "complete capture/replay case")
            raw_observations = [(path / name / "observations.json").read_bytes()
                                for path in (baseline, candidate)]
            need(raw_observations[0] == raw_observations[1]
                 and pin(raw_observations[0]) == left["observations"] == right["observations"],
                 "per-case observation bytes")
            for mode in ("capture", "replay"):
                directories = [path / name / mode for path in (baseline, candidate)]
                endings = [terminal(path, original["native"])
                           for path, original in zip(directories, reports)]
                need(all(ending["completed_frames"] == left["frame_count"] for ending in endings),
                     "all recorded comparison frames")
                for direction in ("request", "response"):
                    raw = [(path / (direction + "s.frames.bin")).read_bytes() for path in directories]
                    need(raw[0] == raw[1] and pin(raw[0]) == left[direction] == right[direction],
                         "all original baseline/candidate " + mode + " " + direction + " bytes")
            comparisons.append({"case": name, "frames_compared": left["frame_count"],
                                "request": left["request"], "response": left["response"],
                                "all_capture_and_replay_bytes_equal": True})
        report.update(status="PASS", cases_compared=12, descriptor_boundaries_compared=132,
                      all_original_frames_byte_equal=True, comparisons=comparisons,
                      baseline_report=pin((baseline / "REPORT.json").read_bytes()),
                      candidate_report=pin((candidate / "REPORT.json").read_bytes()),
                      observations=reports[0]["observations"], client_files=reports[0]["client_files"],
                      runner=reports[0]["runner"])
    except Exception as error:
        report["error"] = {"type": type(error).__name__, "message": str(error)}
    (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "report": str(output / "REPORT.json"),
                      "error": report.get("error")}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
