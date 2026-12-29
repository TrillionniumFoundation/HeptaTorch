#!/usr/bin/env python3
"""Read original frames and all terminals, including aborted captures; execute no native code."""
import argparse
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C


def frames(directory, terminal):
    raw_events = (directory / "frames.jsonl").read_bytes()
    C.need(C.pin(raw_events) == terminal["frames.jsonl"], "complete original events")
    events = [json.loads(line) for line in raw_events.splitlines()]
    C.need(len(events) == terminal["completed_frames"], "complete event count")
    for side, magic in (("request", b"HTOWNR01"), ("response", b"HTOWNS01")):
        name = side + "s.frames.bin"
        raw = (directory / name).read_bytes()
        C.need(C.pin(raw) == terminal[name], "whole original stream identity")
        offset = 0
        for number, event in enumerate(events, 1):
            C.need(offset + 16 <= len(raw), "complete envelope")
            tag, size = struct.unpack_from("<8sQ", raw, offset)
            end = offset + 16 + size
            C.need(tag == magic and 32 <= size <= 1 << 20 and end <= len(raw)
                   and event["frame"] == number and C.pin(raw[offset:end]) == event[side], "full original frame")
            if side == "response":
                C.need(event["status"] == struct.unpack_from("<Q", raw, offset + 40)[0], "preserved refusal status")
            offset = end
        C.need(offset == len(raw), "no discarded trailing bytes")
    for name, key in (("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")):
        C.need(C.file_pin(directory / name) == terminal[key], "original terminal stream")
    return len(events)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--baseline-client14", type=Path, required=True)
    p.add_argument("--baseline-canonical-client14", type=Path, required=True)
    args = p.parse_args()
    C.need(not args.output.exists(), "fresh readback output")
    source = args.input.resolve(strict=True)
    original = C.read(source / "REPORT.json")
    C.need(original["status"] in ("PASS_FINITE_INTEGRATED_QUALIFICATION", "FAIL"), "completed aggregate")
    frozen, plans = C.frozen_inputs()
    page = C.page_module(frozen)
    terminals = []
    for path in sorted(source.rglob("transport.json")):
        terminal = C.read(path)
        C.need(terminal["binary_before"] == original["native"], "exact image before every observed process")
        if terminal["binary_after"] is not None:
            C.need(terminal["binary_after"] == original["native"], "unchanged recorded after-image")
        count = frames(path.parent, terminal)
        terminals.append({"path": path.relative_to(source).as_posix(), "identity": C.file_pin(path),
                          "terminal": terminal, "all_recorded_frame_bytes_checked": True,
                          "frames_checked": count})
    comparisons = compare(args, source, page, plans)
    clean = [r for r in terminals if r["terminal"]["clean_eof"] and r["terminal"]["exit_code"] == 0]
    null_after = sum(r["terminal"]["binary_after"] is None for r in terminals)
    result = {
        "schema": "heptatorch.integrated-compat.observed-readback.r53.v1",
        "status": "PASS_ORIGINAL_EVIDENCE_READBACK_ONLY", "native_executed_by_readback": False,
        "original_qualification_status": original["status"], "original_report": C.file_pin(source / "REPORT.json"),
        "original_passed": original["passed"], "original_total": original["total_planned"],
        "native_terminals_observed": len(terminals), "clean_exit_zero_terminals": len(clean),
        "failed_or_aborted_terminals": len(terminals) - len(clean), "binary_after_null_preserved": null_after,
        "all_observed_frames_including_aborted_captures": sum(r["frames_checked"] for r in terminals),
        "terminals": terminals, "historical_comparisons": comparisons,
        "original_optional_comparator_errors_retained": True,
        "optional_comparator_error_cause": "Failed candidate cases have no replay files; original baseline traces remain intact.",
        "native_outcomes_reclassified": False, "scope": dict(C.SCOPE), "controller": C.file_pin(__file__),
    }
    C.write(args.output, result)
    print(json.dumps({k: result[k] for k in ("status", "original_qualification_status", "original_passed",
        "original_total", "native_terminals_observed", "clean_exit_zero_terminals", "failed_or_aborted_terminals",
        "binary_after_null_preserved", "all_observed_frames_including_aborted_captures")}, sort_keys=True))
    return 0


def compare(args, source, page, plans):
    comparisons = []
    for role, baseline, historical in (
            ("client14", args.baseline_client14, "baseline-matching-v3.REPORT.json"),
            ("canonical-client14", args.baseline_canonical_client14, "baseline-canonical-v3.REPORT.json")):
        baseline = baseline.resolve(strict=True)
        candidate = source / (role + "-page12")
        reference = C.REPOSITORY / "tests/page_cursor_native_r53_v1/evidence" / historical
        C.need((baseline / "REPORT.json").read_bytes() == reference.read_bytes(), "frozen original baseline report")
        before, after = C.read(baseline / "REPORT.json"), C.read(candidate / "REPORT.json")
        C.need(before["status"] == "PASS" and before["passed"] == before["total"] == 12,
               "complete successful original baseline")
        C.need([r["case"] for r in before["cases"]] == [r["case"] for r in after["cases"]]
               == plans["page12"]["cases"], "complete identical ordered populations")
        rows = []
        for left, right in zip(before["cases"], after["cases"]):
            name, checks = left["case"], {}
            for mode in ("capture", "replay"):
                original = page.frames(baseline / name / mode, before["native"])
                C.need(original["frame_count"] == left["frame_count"]
                       and original["request"]["pin"] == left["request"]
                       and original["response"]["pin"] == left["response"], "whole original baseline capture/replay")
                for filename in ("requests.frames.bin", "responses.frames.bin"):
                    old = (baseline / name / mode / filename).read_bytes()
                    path = candidate / name / mode / filename
                    new = path.read_bytes() if path.exists() else None
                    checks[mode + "/" + filename] = {
                        "baseline": C.pin(old), "candidate": C.pin(new) if new is not None else None,
                        "candidate_missing": new is None, "bytes_equal": old == new}
            old = (baseline / name / "observations.json").read_bytes()
            C.need(C.pin(old) == left["observations"], "whole original baseline observations")
            path = candidate / name / "observations.json"
            new = path.read_bytes() if path.exists() else None
            checks["observations.json"] = {"baseline": C.pin(old), "candidate": C.pin(new) if new is not None else None,
                                           "candidate_missing": new is None, "bytes_equal": old == new}
            rows.append({"case": name, "candidate_status": right["status"], "candidate_error": right.get("error"),
                         "comparisons": checks, "all_bytes_equal": all(r["bytes_equal"] for r in checks.values()),
                         "candidate_replay_directory_absent": not (candidate / name / "replay").exists()})
        comparisons.append({"role": role, "baseline_all12_original_traces_verified": True,
                            "baseline_report": C.file_pin(baseline / "REPORT.json"),
                            "candidate_report": C.file_pin(candidate / "REPORT.json"),
                            "client_sources_identical": before["client_files"] == after["client_files"],
                            "baseline_client_files": before["client_files"], "candidate_client_files": after["client_files"],
                            "same_client_causal_claim": False, "cases": rows})
    return comparisons


if __name__ == "__main__":
    raise SystemExit(main())
