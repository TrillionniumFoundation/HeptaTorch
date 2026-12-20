#!/usr/bin/env python3
"""Receive one fixed successful main native report ZIP in three bounded byte windows."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import stat
import sys
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")

def need(value, why):
    if not value:
        raise ValueError("fixed main native reports: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_raw(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def module(name, raw):
    value = types.ModuleType("main_native506609_" + name.replace(".", "_"))
    value.__file__ = str(HERE / name)
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def source_inputs(expected):
    path = HERE / "source-lock.json"
    state = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
         "ordinary complete source lock")
    lock_raw = path.read_bytes()
    need(identity(lock_raw)["sha256"] == expected
         and all(getattr(state, key) == getattr(path.lstat(), key) for key in PHYSICAL_FIELDS),
         "fixed complete source lock and physical identity")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.main-native506609.receiver-source-lock.v1"
         and {p.name for p in HERE.iterdir()} == set(lock["files"]) | {"source-lock.json"},
         "all and only fixed complete source files")
    raw = {}
    for name, pin in lock["files"].items():
        source = HERE / name
        before = source.lstat()
        need(source.resolve(strict=True) == source and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "ordinary independent source " + name)
        value = source.read_bytes()
        need(identity(value) == pin and all(getattr(before, key) == getattr(source.lstat(), key)
             for key in PHYSICAL_FIELDS), "whole exact source before loading " + name)
        if name.endswith(".py"):
            compile(value, str(source), "exec", dont_inherit=True, optimize=0)
        raw[name] = value
    R = module("original_controller.py", raw["original_controller.py"])
    D = module("original_download.py", raw["original_download.py"])
    Z = module("original_zip.py", raw["original_zip.py"])
    contract = D.parse_json(raw["contract.json"])
    need(contract["schema"] == "heptatorch.main-native506609.fixed-report-ZIP-windows.v1",
         "separate fixed main native report profile")
    need(contract["repository"] == "TrillionniumFoundation/HeptaTorch"
         and contract["original"]["run_id"] == 50660954073
         and contract["original"]["job_id"] == 156331749864
         and contract["original"]["head"] == "ad6b96d378ae9134e728368dee63638172500665"
         and contract["original"]["tree"] == "823c66335d96d989dc88d5ba03d24241d8889013"
         and contract["original"]["attempt"] == 1
         and contract["artifact_id"] == 17389352234
         and contract["artifact_name"] == "native-reports-50660954073-1-native"
         and contract["zip"] == dict(bytes=6309183,
             sha256="89e4d73aee5b55a6a29ddceca18766f3e6512e7274b693b895a4c22f62f5c8bd"),
         "one exact main run, head, tree, job and compact original report ZIP")
    need(contract["limits"] == D.parse_json(raw["original-limits.json"])
         and contract["limits"]["maximum_encoded_characters"] == 4194304
         and contract["limits"]["raw_part_bytes"] == 675000
         and contract["limits"]["maximum_stream_bytes"] == 1048576
         and contract["limits"]["maximum_selected_member_bytes"] == 16777216
         and contract["limits"]["maximum_selected_total_bytes"] == 67108864,
         "complete original transport limits unchanged")
    need(contract["window_part_ranges"] == [[0, 4], [4, 8], [8, 10]]
         and contract["whole_part_count"] == 10
         and contract["maximum_original_members"] == 256
         and contract["maximum_whole_expanded_bytes"] == 268435456,
         "three exact finite windows and separate bounded report population")
    for name, pin in contract["complete_original_source_bindings"].items():
        need(identity(raw[name]) == pin, "unchanged complete original input " + name)
    workflow = raw["original-native-workflow.yml"]
    required = sorted(set(x.decode("ascii").removeprefix("build/") for x in re.findall(
        rb"tools/emit_ci_report\.py (build/[A-Za-z0-9_.-]+\.json)(?:\s|$)", workflow)))
    need(required == contract["required_envelope_reports"] and len(required) == 53,
         "complete original collector's 53 literal envelope requirements")
    need(len(contract["additional_required_reports"]) == 9
         and len(set(contract["additional_required_reports"])) == 9
         and all(("build/" + name).encode("ascii") in workflow
                 for name in contract["additional_required_reports"]),
         "nine additional whole oracle reports are literal original workflow outputs")
    source = {name: dict(identity=identity(value),
        physical=R.stable(HERE / name, identity(value))[1]) for name, value in raw.items()}
    return R, D, Z, contract, raw, lock_raw, source

def layout(total, part_size):
    need(type(total) is int and total >= 0 and type(part_size) is int and part_size > 0,
         "exact nonnegative extent and positive part size")
    return [dict(index=index, start=start, end=min(start + part_size, total))
            for index, start in enumerate(range(0, total, part_size) if total else [0])]

def retain_failure(R, destination, error, primary_traceback):
    # Capture the complete primary value before fallible report storage; never replace it.
    record = dict(type=type(error).__name__, message=str(error),
        complete_traceback=primary_traceback, original_run_conclusion_unchanged=True,
        native_reexecuted=False, Torch_reexecuted=False,
        mathematical_or_Owner_qualification=False)
    try:
        R.save(destination, record)
    except BaseException as secondary:
        record["failure_report_storage_error"] = dict(type=type(secondary).__name__,
            message=str(secondary), complete_traceback=traceback.format_exc())
        try:
            print(json.dumps(record, sort_keys=True, allow_nan=False), file=sys.stderr, flush=True)
        except BaseException:
            pass
    return record

def official(R, D, contract, output, label, token):
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/attempts/" + str(fixed["attempt"]) +
        "/jobs?per_page=100", token, output / (label + "-jobs.json"))
    artifacts = D.api_json(contract, prefix + "/artifacts?per_page=100",
        token, output / (label + "-artifacts.json"))
    frozen_run = D.parse_json(R.stable(HERE / "original-run.json")[0])
    frozen_jobs = D.parse_json(R.stable(HERE / "original-jobs.json")[0])
    frozen_artifacts = D.parse_json(R.stable(HERE / "original-artifacts-http.json")[0])
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    need({key: run[key] for key in keys} == {key: frozen_run[key] for key in keys}
         and (run["id"], run["head_sha"], run["run_attempt"], run["workflow_id"],
              run["path"], run["event"], run["status"], run["conclusion"]) ==
             (fixed["run_id"], fixed["head"], fixed["attempt"], 419308369,
              ".github/workflows/native.yml", "push", "completed", "success"),
         "original main run tuple remains successful without inferring report semantics")
    need(jobs == frozen_jobs and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "complete original attempt and all original job metadata")
    job = jobs["jobs"][0]
    need((job["id"], job["run_id"], job["run_attempt"], job["head_sha"],
          job["status"], job["conclusion"]) ==
         (fixed["job_id"], fixed["run_id"], fixed["attempt"], fixed["head"], "completed", "success")
         and len(job["steps"]) == 115
         and all(row["status"] == "completed" and row["conclusion"] == "success" for row in job["steps"]),
         "all 115 official steps without replacing any complete report")
    need(artifacts == frozen_artifacts
         and artifacts["total_count"] == len(artifacts["artifacts"]) == 14
         and len({row["id"] for row in artifacts["artifacts"]}) == 14,
         "complete original fourteen-artifact HTTP population, including node_id")
    chosen = [row for row in artifacts["artifacts"] if row["id"] == contract["artifact_id"]]
    need(len(chosen) == 1, "only the exact compact native report artifact")
    artifact = chosen[0]
    need(artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == fixed["run_id"]
         and artifact["workflow_run"]["head_sha"] == fixed["head"]
         and artifact["workflow_run"]["head_branch"] == "main",
         "whole original artifact identity and original main provenance")
    binding = dict(complete_original_run=run, complete_original_job=job,
        complete_original_selected_artifact=artifact,
        complete_other_artifact_ids=[row["id"] for row in artifacts["artifacts"]
                                    if row["id"] != contract["artifact_id"]],
        other_artifacts_downloaded=False, original_job_log_requested=False)
    R.save(output / (label + "-binding.json"), binding)
    return binding

def report_names(raw, Z, contract):
    # Metadata enumeration is only a bootstrap for the independent strict reader.
    with zipfile.ZipFile(io.BytesIO(raw), "r") as reader:
        names = [row.filename for row in reader.infolist()]
    need(1 < len(names) <= contract["maximum_original_members"]
         and len(names) == len(set(names)) and "ci-report-manifest.json" in names,
         "one bounded complete original report census and manifest")
    need(all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\.json", name) is not None
             and PurePosixPath(name).name == name for name in names),
         "only original build/*.json basenames; no directory or executable payload")
    rows, geometry = Z.zip_directory(raw, names, contract["limits"]["maximum_selected_member_bytes"])
    need(sum(row["expanded"] for row in rows) <= contract["maximum_whole_expanded_bytes"],
         "bounded whole expanded archive, separately from per-window transport")
    manifest = next(row for row in rows if row["name"] == "ci-report-manifest.json")
    need(manifest["expanded"] <= contract["limits"]["maximum_stream_bytes"],
         "the complete original report manifest fits one bounded stream")
    need(set(contract["required_envelope_reports"] + contract["additional_required_reports"]) <= set(names),
         "all original required envelopes and both complete oracle pairs are present")
    return names, rows, geometry

def manifest_binding(D, contract, raw, members):
    m = D.parse_json(raw)
    need(set(m) == {"schema", "status", "job_status_before_export", "checkout_commit", "checkout_tree",
        "tracked_worktree_dirty", "github", "workflow_sha256", "collector_sha256",
        "required_envelope_reports", "missing_envelope_reports", "reports",
        "original_report_bytes_reserialized"}, "complete original thirteen-field manifest shape")
    need(m["schema"] == "heptatorch.ci-report-artifact.v1" and m["status"] == "COMPLETE"
         and m["job_status_before_export"] == "success"
         and m["checkout_commit"] == contract["original"]["head"]
         and m["checkout_tree"] == contract["original"]["tree"]
         and m["tracked_worktree_dirty"] is False
         and m["original_report_bytes_reserialized"] is False,
         "original producer success, checkout, unchanged tracked tree and raw-byte preservation")
    expected_github = dict(GITHUB_REPOSITORY=contract["repository"],
        GITHUB_RUN_ID=str(contract["original"]["run_id"]),
        GITHUB_RUN_ATTEMPT=str(contract["original"]["attempt"]),
        GITHUB_JOB="native", GITHUB_SHA=contract["original"]["head"],
        GITHUB_EVENT_NAME="push", GITHUB_REF="refs/heads/main",
        HEPTATORCH_SOURCE_HEAD_SHA=contract["original"]["head"])
    need(m["github"] == expected_github
         and m["workflow_sha256"] == contract["complete_original_source_bindings"]["original-native-workflow.yml"]["sha256"]
         and m["collector_sha256"] == contract["complete_original_source_bindings"]["original-collect-ci-reports.py"]["sha256"],
         "all original workflow, collector and eight GitHub custody fields")
    need(m["required_envelope_reports"] == contract["required_envelope_reports"]
         and m["missing_envelope_reports"] == [], "all original required-envelope predicates")
    rows = m["reports"]
    need(type(rows) is list and rows and len(rows) + 1 == len(members)
         and all(type(row) is dict and set(row) == {"path", "bytes", "sha256"} for row in rows),
         "every complete original three-field report row")
    names = [row["path"] for row in rows]
    need(names == sorted(names) and len(names) == len(set(names))
         and set(names) == set(members) - {"ci-report-manifest.json"},
         "all ZIP report members and original sorted manifest population coincide")
    for row in rows:
        need(type(row["bytes"]) is int and 0 <= row["bytes"] <= contract["limits"]["maximum_selected_member_bytes"]
             and type(row["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None
             and members[row["path"]]["identity"] == dict(bytes=row["bytes"], sha256=row["sha256"]),
             "entire original report byte count and SHA256: " + row["path"])
    need(set(contract["required_envelope_reports"] + contract["additional_required_reports"]) <= set(names),
         "all complete required reports remain bound to original bytes")
    return dict(schema="heptatorch.main-native506609.original-report-manifest-binding.v1",
        status="PASS_COMPLETE_ORIGINAL_MANIFEST_AND_REPORT_BYTES_ONLY",
        original_manifest=identity(raw), complete_original_report_rows=rows,
        complete_original_report_count=len(rows), complete_original_report_bytes=sum(row["bytes"] for row in rows),
        original_checkout_commit=m["checkout_commit"], original_checkout_tree=m["checkout_tree"],
        complete_original_github=m["github"], original_workflow_sha256=m["workflow_sha256"],
        original_collector_sha256=m["collector_sha256"], required_envelope_reports=m["required_envelope_reports"],
        additional_required_reports=contract["additional_required_reports"],
        source_report_statuses_reserialized=False, mathematical_or_Owner_qualification_inferred=False)

def receive(R, D, Z, contract, raw_sources, lock_raw, source, output, cache, window):
    token = os.environ.get("GH_TOKEN", "")
    need(token, "read-only artifact token")
    R.save(output / "source-before.json", dict(complete_sources=source, complete_source_lock=identity(lock_raw)))
    R.save(output / "workflow-context.json", {key: os.environ.get(key) for key in
        ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
         "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")})
    before = official(R, D, contract, output, "before", token)
    path = cache / "original-native-reports.zip"
    downloaded = D.download(contract, token, path)
    raw, physical = R.stable(path, contract["zip"], contract["zip"]["bytes"])
    names, directory, geometry = report_names(raw, Z, contract)
    admitted = cache / "admitted"
    admitted.mkdir()
    whole = Z.whole_zip(raw, names, {}, contract["limits"]["maximum_selected_member_bytes"], admitted)
    need(whole["ZIP"] == contract["zip"] and whole["geometry"] == geometry
         and whole["member_count"] == len(names), "complete strict ZIP, mode, CRC32, raw-deflate and physical EOF")
    R.save(output / "complete-ZIP-readback.json", whole)
    manifest_raw, _ = R.stable(admitted / "complete-members" / "ci-report-manifest.json",
        whole["complete_members"]["ci-report-manifest.json"]["identity"], contract["limits"]["maximum_stream_bytes"])
    bound = manifest_binding(D, contract, manifest_raw, whole["complete_members"])
    R.write_raw(output / "original-ci-report-manifest.json", manifest_raw)
    R.save(output / "original-report-bindings.json", bound)
    all_parts = []
    for part in layout(len(raw), contract["limits"]["raw_part_bytes"]):
        value = raw[part["start"]:part["end"]]
        all_parts.append(dict(**part, raw_identity=identity(value),
            stored_path="ZIP-parts/" + format(part["index"], "04d") + ".bin"))
    need(len(all_parts) == 10 and all_parts[0]["start"] == 0 and all_parts[-1]["end"] == 6309183,
         "all ten fixed raw ZIP parts through the exact whole extent")
    first, end = contract["window_part_ranges"][window]
    chosen = all_parts[first:end]
    need([row["index"] for row in chosen] == list(range(first, end)),
         "only this complete fixed part interval")
    for part in chosen:
        R.write_raw(output / part["stored_path"], raw[part["start"]:part["end"]])
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = official(R, D, contract, output, "after", token)
    need(before == after, "complete original run, job and artifact metadata unchanged")
    for name, row in source.items():
        now, state = R.stable(HERE / name, row["identity"])
        need(now == raw_sources[name] and state == row["physical"], "all complete source custody remains unchanged")
    need(R.stable(HERE / "source-lock.json", identity(lock_raw))[0] == lock_raw,
         "complete source lock remains unchanged")
    R.save(output / "source-after.json", dict(complete_sources=source, complete_source_lock=identity(lock_raw)))
    result = dict(schema="heptatorch.main-native506609.fixed-report-ZIP-window.v1",
        status="PASS_FIXED_MAIN_NATIVE_REPORT_ZIP_WINDOW_READY_FOR_ORIGINAL_BOUNDED_EXPORT",
        window=window, windows=3, original_run=contract["original"],
        original_artifact_id=contract["artifact_id"], whole_ZIP=downloaded,
        complete_ZIP_after_readback=final_zip, complete_ZIP_member_count=len(names),
        complete_ZIP_expanded_bytes=sum(row["expanded"] for row in directory),
        complete_original_report_manifest=identity(manifest_raw),
        complete_original_report_count=bound["complete_original_report_count"],
        complete_original_report_bytes=bound["complete_original_report_bytes"],
        complete_all_ZIP_byte_parts=all_parts, complete_this_window_parts=chosen,
        source_contract=identity(raw_sources["contract.json"]), original_run_conclusion="success",
        metadata_success_is_not_a_replacement_for_complete_original_reports=True,
        all_three_windows_required_for_whole_ZIP=True, host_original_reports_received=False,
        native_reexecuted=False, Torch_reexecuted=False, archived_code_executed=False,
        original_job_log_requested=False, mathematical_or_Owner_qualification=False)
    R.save(output / "window.json", result)
    return result

def export_window(R, D, contract, raw, output, window):
    need(output.is_dir() and not output.is_symlink(), "complete prepared window exists")
    report = D.parse_json(R.stable(output / "window.json")[0])
    need(report["schema"] == "heptatorch.main-native506609.fixed-report-ZIP-window.v1"
         and report["status"] == "PASS_FIXED_MAIN_NATIVE_REPORT_ZIP_WINDOW_READY_FOR_ORIGINAL_BOUNDED_EXPORT"
         and report["window"] == window and report["windows"] == 3
         and report["whole_ZIP"] == contract["zip"] and report["source_contract"] == identity(raw["contract.json"])
         and report["original_run"] == contract["original"]
         and report["original_artifact_id"] == contract["artifact_id"],
         "only the exact completed source-owned window may export")
    first, end = contract["window_part_ranges"][window]
    all_parts = report["complete_all_ZIP_byte_parts"]
    need(len(all_parts) == contract["whole_part_count"]
         and report["complete_this_window_parts"] == all_parts[first:end]
         and [row["index"] for row in all_parts] == list(range(10)),
         "exact whole and per-window part arrays")
    for row, expected in zip(all_parts, layout(contract["zip"]["bytes"], contract["limits"]["raw_part_bytes"])):
        need(set(row) == {"index", "start", "end", "raw_identity", "stored_path"}
             and {key: row[key] for key in expected} == expected
             and row["stored_path"] == "ZIP-parts/" + format(row["index"], "04d") + ".bin"
             and row["raw_identity"]["bytes"] == row["end"] - row["start"]
             and re.fullmatch(r"[0-9a-f]{64}", row["raw_identity"]["sha256"]) is not None,
             "canonical fixed extent, filename and complete part identity")
    need({p.relative_to(output).as_posix() for p in (output / "ZIP-parts").iterdir()} ==
         {row["stored_path"] for row in all_parts[first:end]}, "all and only this window's byte files")
    for part in all_parts[first:end]:
        R.stable(output / part["stored_path"], part["raw_identity"], contract["limits"]["raw_part_bytes"])
    return R.export_complete(D, contract, output)

def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "exact CPython3.12 -I -S -B read-only receiver")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receive", "export"), required=True)
    parser.add_argument("--window", type=int, choices=(0, 1, 2), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    R, D, Z, contract, raw, lock_raw, source = source_inputs(args.source_lock_sha256)
    need(os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "fixed receiver repository and source branch")
    limit = 512 << 20
    need(all(v == resource.RLIM_INFINITY or v >= limit for v in resource.getrlimit(resource.RLIMIT_AS)),
         "never raise an existing address-space restriction")
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / ("hia-main-native506609-window-" + str(args.window))
         and cache == temp / ("hia-main-native506609-cache-" + str(args.window)),
         "separate exact finite window output and cache")
    if args.phase == "export":
        try:
            return export_window(R, D, contract, raw, output, args.window)
        except BaseException as error:
            try:
                retain_failure(R, output / "window-export-failure.json", error, traceback.format_exc())
            except BaseException:
                pass
            raise
    need(not output.exists() and not cache.exists(), "one fresh fixed-window reception")
    output.mkdir()
    cache.mkdir()
    try:
        return receive(R, D, Z, contract, raw, lock_raw, source, output, cache, args.window)
    except BaseException as error:
        try:
            retain_failure(R, output / "window-receive-failure.json", error, traceback.format_exc())
        except BaseException:
            pass
        raise

if __name__ == "__main__":
    main()
