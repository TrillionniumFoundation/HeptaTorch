#!/usr/bin/env python3
"""Archive a completed original Module v2 execution; never launch native code."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def file_pin(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1048576), b""):
            size += len(raw)
            digest.update(raw)
    return {"bytes": size, "sha256": digest.hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "qualification", "execution", "candidate", "source-index",
                 "build-report", "native", "terminal", "prior-archive", "immediate-prior-archive", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh archive output")
    report = read(args.qualification / "REPORT.json")
    need(file_pin(args.qualification / "REPORT.json") == {
        "bytes": 4986, "sha256": "f02aec076cb40aa1bfdf679c189c62bb07c00b9a49a31a4d59b7cbfd805372a0"},
        "complete original qualification report pin")
    need(report["schema"] == "heptatorch.module-gradient.qualification.r54.v2"
         and report["status"] == "PASS" and report["passed"] == 374 and report["total"] == 374,
         "preserve the actual successful full qualification")
    need(report["native"] == file_pin(args.native) == {
        "bytes": 16773120, "sha256": "a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},
        "same new unified native image")
    need(report["source_index"] == file_pin(args.source_index) == {
        "bytes": 22939, "sha256": "c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"},
        "same complete unified source110")
    need(report["bound_build"] == file_pin(args.build_report), "same complete original 64+1 cold build")
    preflight = read(args.qualification / "PREFLIGHT.json")
    need(preflight["complete_cold_build_bound"] is True and len(preflight["files"]) == 110,
         "complete source110 and cold build bound by the original runner")
    for path, identity in (preflight["bound_inputs"] | preflight["build_artifacts"]).items():
        need(file_pin(Path(path)) == identity, "frozen source/build input changed: " + path)
    for name, identity in preflight["files"].items():
        need(file_pin(args.candidate / name) == identity, "complete source file changed: " + name)
    need(report["limits"] == preflight["limits"] and report["all_inputs_unchanged"] is True
         and report["changed_inputs"] == [], "original limits and source immutability")
    frozen_path = args.repository / "tests/integrated_module_gradient_r54_v2/FROZEN_INPUTS.json"
    need(file_pin(frozen_path) == {
        "bytes": 5031, "sha256": "39f4399805f2e93e84e76f58cd5011a01dd8c0f8d02d91ed1195cd24b08cfa3b"},
        "original test population and assertion pins")
    frozen = read(frozen_path)
    for name, identity in frozen["files"].items():
        need(file_pin(args.repository / name) == identity, "original test input changed: " + name)
    plan_path = args.repository / "tests/integrated_module_gradient_r54_v2/FIXED_PLAN.json"
    plan = read(plan_path)
    need(len(plan) == 187 and file_pin(plan_path)["sha256"] ==
         "35a00fce492e1eea8978568918cee16b6f2d88b58682472683d93857cc793e33", "all original 187 cases")
    need(read(args.qualification / "PLAN.json") == {
        "roles": ["client14", "canonical-client14"], "cases": plan}, "complete original two-client plan")
    terminal = read(args.terminal)
    status = terminal["process_status"]
    need(status["job_id"] == "1a2c2de0bbd-49c7-187d0" and status["exit_code"] == 0
         and status["state"] == "succeeded" and not status["timed_out"]
         and status["output_complete"] and status["output_durable"]
         and status["terminal_publication_confirmed"], "actual durable original outer success")
    log = terminal["process_read"]
    need(log["stdout"]["eof"] and log["stderr"]["eof"] and log["stderr"]["text"] == "",
         "complete outer stdout and empty stderr")
    for label in ("stdout", "stderr"):
        need(bytes.fromhex(log[label]["bytes_hex"]) == log[label]["text"].encode()
             and log[label]["offset"] == 0 and log[label]["next_offset"] == log[label]["size"],
             "exact full outer process bytes: " + label)
    need(file_pin(args.prior_archive) == {
        "bytes": 661976, "sha256": "2bc69ab273776f21e28d29065413a47240ba50bdb614cb682e4905eba2633963"},
        "unchanged published historical capture archive")
    need(file_pin(args.immediate_prior_archive) == {
        "bytes": 408900, "sha256": "ab7dd60a087c1118c610f628aa8eab4051cf278d1dfd5b00622aab506d1f8912"},
        "unchanged complete immediately preceding2c09/61272971 capture archive")
    page_path = args.repository / "tests/page_cursor_native_r53_v1/run.py"
    spec = importlib.util.spec_from_file_location("frozen_module_archive_frames", page_path)
    page = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(page)
    results, transports, comparison = [], [], []
    frames_total = 0
    with tarfile.open(args.prior_archive, "r:xz") as prior, \
            tarfile.open(args.immediate_prior_archive, "r:xz") as immediate_prior:
        for role, outer_row in zip(("client14", "canonical-client14"), report["rows"], strict=True):
            need(outer_row["role"] == role, "original role order")
            directory = args.qualification / role
            detail = read(directory / "REPORT.json")
            need(file_pin(directory / "REPORT.json") == outer_row["report"], "full child report pin")
            need(detail["schema"] == "heptatorch.module-gradient.native.r54.v2"
                 and [row["case"] for row in detail["cases"]] == plan
                 and detail["passed"] == 187 and detail["total"] == 187
                 and detail["status"] == "PASS" and detail["native"] == report["native"]
                 and detail["all_inputs_unchanged"] is True, "full unchanged child population and success")
            process = outer_row["process"]
            need(process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
                 and not process["timed_out"] and process["stderr"]["bytes"] == 0,
                 "complete original child process success")
            previous_reports = {}
            for stage in ("baseline-v2", "client-qualification-v1"):
                member = stage + "/" + role + "/REPORT.json"
                raw = prior.extractfile(member).read()
                previous = json.loads(raw)
                need([row["case"] for row in previous["cases"]] == plan, "identical historical full plan")
                previous_reports[stage] = (previous, pin(raw))
            immediate_member = "qualification/" + role + "/REPORT.json"
            immediate_raw = immediate_prior.extractfile(immediate_member).read()
            immediate = json.loads(immediate_raw)
            need(immediate["schema"] == "heptatorch.module-gradient.native.r54.v2"
                 and immediate["passed"] == 147 and immediate["total"] == 187
                 and immediate["status"] == "FAIL"
                 and immediate["native"] == {
                     "bytes": 16777216, "sha256": "61272971de830762f424adc92c2577bbdff4dd46ee1946c980ba29eab15b5744"}
                 and [row["case"] for row in immediate["cases"]] == plan,
                 "complete exact immediately preceding original187 result")
            previous_reports["immediate-2c09-61272971"] = (immediate, pin(immediate_raw))
            role_frames = 0
            for row in detail["cases"]:
                name = row["case"]["name"]
                need(read(directory / (name + ".json")) == row, "exact per-case report: " + name)
                path = directory / name
                need(read(path / "transport.json") == row["transport"]
                     and file_pin(path / "transport.json") == row["transport_pin"], "exact terminal: " + name)
                capture = page.frames(path, report["native"])
                need(capture["frame_count"] == row["frame_count"], "complete case frame count: " + name)
                need(row["complete_frame_readback"] == {
                    "frame_count": capture["frame_count"], "requests": capture["request"]["pin"],
                    "responses": capture["response"]["pin"],
                    "all_envelopes_events_and_statuses_checked": True}, "full frame pins: " + name)
                role_frames += capture["frame_count"]
                transports.append({"role": role, "case": name, "transport": row["transport_pin"],
                                   "frames": capture["frame_count"], "status": row["status"]})
                results.append({"role": role, "case": row["case"], "status": row["status"],
                                "error": row.get("error"), "cleanup_errors": row.get("cleanup_errors"),
                                "process_or_trace_error": row.get("process_or_trace_error"),
                                "observation": row["observation"]})
            need(detail["complete_frame_pairs"] == detail["observed_completed_frames"] == role_frames
                 and detail["native_processes_started"] == detail["clean_native_processes"] == 187
                 and detail["partial_or_aborted_captures"] == 0 and detail["native_replay_performed"] is False,
                 "all actual native captures, no replay or aborted process")
            frames_total += role_frames
            for stage, (previous, previous_pin) in previous_reports.items():
                gains, regressions, unchanged_pass, remaining = [], [], [], []
                for before, after in zip(previous["cases"], detail["cases"], strict=True):
                    name = after["case"]["name"]
                    if before["status"] != "PASS" and after["status"] == "PASS":
                        gains.append(after["case"])
                    elif before["status"] == "PASS" and after["status"] != "PASS":
                        regressions.append(after["case"])
                    elif after["status"] == "PASS":
                        unchanged_pass.append(name)
                    else:
                        remaining.append(after["case"])
                comparison.append({"role": role, "prior_stage": stage, "prior_report": previous_pin,
                                   "before_passed": previous["passed"], "after_passed": detail["passed"],
                                   "gains": gains, "regressions": regressions,
                                   "unchanged_pass": unchanged_pass, "remaining_failures": remaining})
                if stage == "immediate-2c09-61272971":
                    comparison[-1]["complete_original_case_pairs"] = [
                        {"before": before, "after": after}
                        for before, after in zip(previous["cases"], detail["cases"], strict=True)]
    need(len(transports) == report["native_processes_started"] == report["clean_native_processes"] == 374
         and frames_total == report["complete_frame_pairs"] == 30520, "complete actual execution counts")
    observed_paths = {path.resolve() for path in args.qualification.rglob("transport.json")}
    expected_paths = {(args.qualification / role / case["name"] / "transport.json").resolve()
                      for role in ("client14", "canonical-client14") for case in plan}
    need(observed_paths == expected_paths, "all actual transport terminals, including failures")
    members = {}
    for prefix, directory in (("qualification", args.qualification), ("execution", args.execution),
                              ("frozen-inputs", args.repository)):
        for path in sorted(directory.rglob("*")):
            need(not path.is_symlink(), "no archive symlink")
            if path.is_file():
                members[prefix + "/" + path.relative_to(directory).as_posix()] = path
    for name, path in (("selected/SOURCE_INDEX.json", args.source_index),
                       ("selected/build.json", args.build_report),
                       ("execution/NATIVE_EXECUTION.json", args.terminal),
                       ("collection/collect.py", Path(__file__))):
        need(name not in members, "unique archive member")
        members[name] = path
    for role in ("client14", "canonical-client14"):
        for path in sorted((args.candidate / role).rglob("*.py")):
            members["selected/" + path.relative_to(args.candidate).as_posix()] = path
    inventory = {name: file_pin(path) for name, path in sorted(members.items())}
    args.output.mkdir(parents=True, exist_ok=False)
    archive_path = args.output / "COMPLETE_CAPTURES.tar.xz"
    with tarfile.open(archive_path, "w:xz", format=tarfile.USTAR_FORMAT, preset=6) as archive:
        for name, path in sorted(members.items()):
            raw = path.read_bytes()
            need(pin(raw) == inventory[name], "unchanged member before writing: " + name)
            item = tarfile.TarInfo(name)
            item.size = len(raw)
            item.mode = 0o644
            item.mtime = 0
            archive.addfile(item, io.BytesIO(raw))
    recovered = {}
    with tarfile.open(archive_path, "r:xz") as archive:
        for item in archive:
            need(item.isfile() and item.name not in recovered, "unique regular archive member")
            recovered[item.name] = pin(archive.extractfile(item).read())
    need(recovered == inventory, "every complete archive member independently read back")
    need(all(file_pin(members[name]) == identity for name, identity in inventory.items()),
         "all source captures unchanged through archiving")
    for name, value in (("INVENTORY.json.gz", inventory), ("RESULTS.json.gz", results),
                        ("COMPARISON.json.gz", comparison), ("TRANSPORTS.json.gz", transports)):
        (args.output / name).write_bytes(gzip.compress(encode(value), compresslevel=9, mtime=0))
    summary = {"schema": "heptatorch.module-gradient.native-archive.r54.v1",
               "collection_status": "PASS_READ_ONLY_CAPTURE_CUSTODY",
               "original_qualification_status": "PASS", "original_outer_exit_code": 0,
               "passed": 374, "total": 374, "failed": 0, "actual_native_transports": 374,
               "clean_native_transports": 374, "complete_frame_pairs": frames_total,
               "native_execution_performed_by_collector": False, "native_replay_performed": False,
               "native": report["native"], "source_index": report["source_index"],
               "build_report": report["bound_build"], "limits": report["limits"],
               "original_frozen_inputs": file_pin(frozen_path), "original_fixed_plan": file_pin(plan_path),
               "prior_archive": file_pin(args.prior_archive),
               "immediate_prior_archive": file_pin(args.immediate_prior_archive),
               "outer_terminal": file_pin(args.terminal),
               "archive": file_pin(archive_path), "archive_members": len(inventory),
               "archive_uncompressed_bytes": sum(value["bytes"] for value in inventory.values()),
               "all_archive_members_read_back": True, "all_original_inputs_unchanged": True,
               "role_counts": [{"role": row["role"], "passed": row["passed"], "total": row["total"],
                                "complete_frame_pairs": row["complete_frame_pairs"]} for row in report["rows"]],
               "comparisons": [{key: value for key, value in row.items() if key not in
                                ("gains", "regressions", "unchanged_pass", "remaining_failures", "complete_original_case_pairs")} |
                               {"gains": len(row["gains"]), "regressions": len(row["regressions"]),
                                "remaining_failures": len(row["remaining_failures"])} for row in comparison],
               "remaining_failure_groups": dict(collections.Counter(
                   item["case"]["kind"] + ":" + item["case"].get("dtype", "") + ":rank" +
                   str(item["case"].get("rank", "")) for item in results if item["status"] != "PASS")),
               "source110_full_acceptance_qualified": False, "full_module_contract_qualified": False,
               "full_pytorch_rewrite_complete": False,
               "comparison_is_not_single_component_causality": True,
               "collection_files": {path.name: file_pin(path) for path in sorted(args.output.iterdir())}}
    (args.output / "SUMMARY.json").write_bytes(encode(summary))
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
