#!/usr/bin/env python3
"""Re-read all original roll native captures without rerunning numerical work."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[4]


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    need(path.is_file() and not path.is_symlink(), "ordinary original evidence file")
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=sha(raw))


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def framed(path, magic):
    raw, at, result = path.read_bytes(), 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "whole outer capture header")
        actual, length = struct.unpack_from("<8sQ", raw, at)
        need(actual == magic and 32 <= length <= 1 << 20 and at + 16 + length <= len(raw),
             "original transport frame extent")
        result.append(raw[at + 16:at + 16 + length])
        at += 16 + length
    need(at == len(raw), "no partial or trailing capture bytes")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    path = args.native.resolve(strict=True)
    report = json.loads((path / "report.json").read_text())
    module_path = ROOT / "tests/rankn_roll_v1/native.py"
    spec = importlib.util.spec_from_file_location("roll_capture_native_binding", module_path)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    need(report["build"] == native.bind(args.binary.resolve(strict=True), args.build_report.resolve(strict=True)),
         "exact executed ELF, full source and all fresh build inputs")
    need(report["status"] in ("PASS_NATIVE_ROLL_ANALYTIC_CASES", "PASS_NATIVE_ROLL_ACTUAL_DIFFERENTIAL")
         and report["native_executed"] and not report["smoke"] and report["cases"] == report["planned_cases"] == 4602,
         "original full native population receipt")
    recipes, outcomes = rows(path / "input-recipes.jsonl"), rows(path / "cases.jsonl")
    need(recipes == native.cases.cases() and len(outcomes) == len(recipes)
         and report["population_sha256"] == native.cases.digest(recipes)
         and all(result["id"] == row["id"] and result["status"] == "PASS" for row, result in zip(recipes, outcomes)),
         "all exact frozen inputs and native outcomes in order")
    producer_files = {str(p.relative_to(path / "producer")) for p in (path / "producer").rglob("*") if p.is_file()}
    need(producer_files == set(report["sources"]), "whole exact original producer file inventory")
    for name, digest in report["sources"].items():
        need(sha((ROOT / name).read_bytes()) == sha((path / "producer" / name).read_bytes()) == digest,
             "entire captured and current producer source: " + name)
    totals = dict(sessions=0, frames=0, owner_observations=0, rollback_frames=0, distinct_owner_files=0)
    for session in report["sessions"]:
        directory = path / session["name"]
        frames = rows(directory / "frames.jsonl")
        owners = rows(directory / "owner-witnesses.jsonl")
        transport = json.loads((directory / "transport/transport.json").read_text())
        requests = framed(directory / "transport/requests.frames.bin", b"HTOWNR01")
        responses = framed(directory / "transport/responses.frames.bin", b"HTOWNS01")
        need(len(frames) == len(requests) == len(responses) == len(transport["rows"])
             == session["frames"] == transport["frames"]
             and len(owners) == session["owners"] and transport["exit_code"] == session["exit_code"] == 0
             and session["stdout_EOF"] and session["stderr_EOF"] and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"] == report["build"]["native_sha256"],
             "complete original process/transport receipt")
        owner_files, by_label = {}, {}
        for witness in owners:
            need(witness["pid"] == transport["pid"] and witness["label"] not in by_label,
                 "one bound original Owner observation per label")
            by_label[witness["label"]] = witness
            name = witness["sha256"] + ".bin.gz"
            if name not in owner_files:
                raw = gzip.decompress((directory / "owner-bytes" / name).read_bytes())
                owner_files[name] = dict(sha256=sha(raw), length=len(raw))
            need(owner_files[name] == {key: witness[key] for key in ("sha256", "length")},
                 "complete original uncompressed Owner bytes")
        need(set(owner_files) == {p.name for p in (directory / "owner-bytes").iterdir()},
             "every Owner byte capture is present and bound")
        failed = 0
        for index, (frame, request, response, observed) in enumerate(zip(frames, requests, responses, transport["rows"]), 1):
            status, _ = native.s.wire.parse(response)
            need(frame["frame"] == observed["frame"] == index and observed["pid"] == transport["pid"]
                 and observed["response_bytes"] == len(response) and observed["stdin_open"]
                 and frame["request_sha256"] == sha(request) and frame["response_sha256"] == sha(response)
                 and frame["actual_status"] == frame["expected_status"] == status,
                 "every whole original request and response binds its ordered frame")
            if status:
                before, after = by_label[frame["label"] + ":before"], by_label[frame["label"] + ":after"]
                need(before["frame"] == index - 1 and after["frame"] == index
                     and frame["owner_unchanged"]
                     and all(before[key] == after[key] for key in ("sha256", "length", "pointer", "pid")),
                     "whole committed Owner and pointer roll back on every failed frame")
                failed += 1
        need(failed == session["rollbacks"], "original rollback frame census")
        totals["sessions"] += 1
        totals["frames"] += len(frames)
        totals["owner_observations"] += len(owners)
        totals["rollback_frames"] += failed
        totals["distinct_owner_files"] += len(owner_files)
    need(all(totals[key] == report[key] for key in ("frames", "owner_observations", "rollback_frames")),
         "original full native counters recomputed from all captures")
    need(report["successes"] == sum(r["outcome"] == "success" for r in outcomes)
         and report["argument_refusals"] == sum(r["outcome"] == "error" and
             r["expectation_kind"] != "native_representation" for r in outcomes)
         and report["population_representation_refusals"] == sum(
             r["expectation_kind"] == "native_representation" for r in outcomes),
         "whole original ordinary outcome and native domain census")
    need(report["controls"] == dict(protocol_and_handle_refusals=150, late_error_rollbacks=12,
         explicit_ad_refusals=32, separate_profile_refusals=3, exact_flatten_dimension_successes=1),
         "complete declared protocol/AD/profile/boundary control population")
    need(len(report["resources"]) == 6 and {r["dtype"] for r in report["resources"]} == {0, 1, 2, 4, 5, 6}
         and report["native_oom_recovery_executed"], "complete six-dtype allocation recovery group")
    for resource in report["resources"]:
        directory = path / ("resources-d" + str(resource["dtype"]))
        limits = (directory / "child-limits.txt").read_bytes()
        observed = json.loads((directory / "transport/transport.json").read_text())
        line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
        need(sha(limits) == resource["limits_sha256"] and resource["pid"] == observed["pid"]
             and line.split()[-3:-1] == [str(20 << 20)] * 2
             and resource["real_allocation_failures"] == resource["same_child_recoveries"] == 1
             and resource["complete_owner_rollback"] and resource["all_owners_reclaimed"],
             "actual same-child address limit, allocation failure and recovery")
    need(totals["sessions"] == len(report["sessions"]) == 151,
         "144 population children, one control child and six resource children")
    inventory = {str(p.relative_to(path)): identity(p) for p in sorted(path.rglob("*")) if p.is_file()}
    need(not args.output.resolve().is_relative_to(path), "audit output is separate from original captures")
    args.output.mkdir(parents=True, exist_ok=False)
    index = args.output / "inventory.json"
    index.write_text(json.dumps(inventory, sort_keys=True, separators=(",", ":")) + "\n")
    result = dict(schema="heptatorch.rankn-roll.capture-audit.v1", status="PASS_COMPLETE_ORIGINAL_NATIVE_CAPTURES",
        native_report=identity(path / "report.json"), build=report["build"], counts=totals,
        original_files=len(inventory), original_bytes=sum(row["bytes"] for row in inventory.values()),
        inventory=identity(index), all_original_captures_retained=True,
        all_original_producer_bytes_unchanged=True, all_owner_payloads_decompressed_and_hashed=True,
        every_raw_frame_bound=True, whole_failed_frame_owner_and_pointer_rollback=True,
        actual_original_reference_checked=False, numerical_rerun=False, native_rerun=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False,
        verifier=identity(Path(__file__).resolve()))
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
