#!/usr/bin/env python3
"""Receive the fixed successful3908 dptr-inline original48 ZIP metadata, without opening its TAR."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("Native3908 dptr-inline original48 metadata receiver: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load_module(name, raw):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("native3908_" + name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def inputs(expected_lock):
    lock_path = HERE / "source-lock.json"
    lock_raw = lock_path.read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest() == expected_lock, "whole fixed source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.main3908.dptr-inline.original48.metadata-receiver-source-lock.v1", "fixed source-lock schema")
    actual = {p.name for p in HERE.iterdir() if p.is_file()}
    need(actual == set(lock["files"]) | {"source-lock.json"}, "exact complete source population")
    raw = {}
    for name, pin in lock["files"].items():
        path = HERE / name
        before = path.lstat()
        need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
             and before.st_nlink == 1, "ordinary canonical receiver input")
        value = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, k) == getattr(after, k) for k in fields)
             and identity(value) == pin, "every whole fixed source input")
        if name.endswith(".py"):
            compile(value, str(path), "exec", dont_inherit=True, optimize=0)
        raw[name] = value
    return lock_raw, lock, raw

def official(R, D, contract, token, output, label):
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/attempts/1/jobs?per_page=100", token, output / (label + "-jobs.json"))
    artifacts = D.api_json(contract, prefix + "/artifacts?per_page=100", token, output / (label + "-artifacts.json"))
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    need(tuple(run[k] for k in keys) == (fixed["run_id"], fixed["head"], 1, fixed["workflow_id"],
         fixed["path"], "push", "completed", "success"), "exact original successful run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "whole original job population")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["head_sha"] == fixed["head"]
         and job["run_id"] == fixed["run_id"] and job["run_attempt"] == 1
         and job["status"] == "completed" and job["conclusion"] == "success", "exact original successful job")
    need([s["number"] for s in job["steps"]] == fixed["complete_step_numbers"]
         and all(s["status"] == "completed" and s["conclusion"] ==
                 ("skipped" if s["number"] in fixed["skipped_steps"] else "success")
                 for s in job["steps"]), "all exact successful original steps; only upload retry skipped")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1, "entire original artifact population")
    artifact = artifacts["artifacts"][0]
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == fixed["run_id"]
         and artifact["workflow_run"]["head_sha"] == fixed["head"], "complete fixed artifact identity")
    frozen = [D.parse_json(R.stable(HERE / name)[0]) for name in
              ("original-run.json", "original-jobs.json", "original-artifacts.json")]
    need({k: run[k] for k in keys} == {k: frozen[0][k] for k in keys}
         and jobs == frozen[1] and artifacts == frozen[2], "all complete official job and artifact fields unchanged")
    value = dict(run={k: run[k] for k in keys}, complete_jobs=jobs, complete_artifacts=artifacts)
    R.save(output / (label + "-binding.json"), value)
    return value

def complete_window_metadata(R, D, contract, archive, archive_raw, plan_raw, table):
    """Bind only original small ZIP metadata; no gzip/TAR body is opened."""
    original = {"complete-archive.json": archive_raw, "complete-export-plan.json": plan_raw}
    caps = contract["metadata_members"]
    for name, maximum in caps.items():
        need(name in table and table[name]["expanded"] <= maximum,
             "every original small metadata member obeys its fixed whole bound")
        if name not in original:
            original[name] = archive.read(name)
        need(len(original[name]) == table[name]["expanded"],
             "complete original metadata member through EOF")
    need(set(original) == set(caps)
         and sum(len(raw) for raw in original.values()) <= contract["limits"]["maximum_selected_total_bytes"],
         "all eight original metadata files and unchanged total selected bound")
    values = {name: D.parse_json(raw) for name, raw in original.items() if name.endswith(".json")}
    archived = values["complete-archive.json"]
    plan = values["complete-export-plan.json"]
    collection = values["complete-window-collection.json"]
    attempt = values["original-inline-attempt.json"]
    need(identity(original["complete-window-collection.json"]) == contract["original_collection"]
         and archived["archive"] == contract["original_gzip"]
         and len(archived["complete_files"]) == contract["original_TAR_member_count"],
         "official whole collection/gzip identities and complete original4616 roster")
    need(collection["schema"] == "heptatorch.main3908.dptr-inline.original48.complete-window-collection.v1"
         and collection["status"] == "PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS"
         and collection["qualification"] == "TRANSPORT_ONLY"
         and collection["original_complete_plan"] == identity(plan_raw)
         and collection["complete_original_archive_report"] == identity(archive_raw)
         and collection["preserved_original_inline_attempt"] == identity(original["original-inline-attempt.json"])
         and collection["original_global_encoded_characters"] == 7376856
         and collection["original_global_encoded_cap"] == 4194304
         and collection["original_global_predicate_passed"] is False
         and collection["original_global_refusal_preserved"] is True
         and collection["original_failure_reclassified"] is False
         and collection["all_original_parts_covered_once"] is True
         and collection["all_window_metadata_counted"] is True
         and collection["all_application_bytes_in_complete_TAR"] is True
         and collection["host_received_complete_reports"] is False
         and collection["runtime_qualified"] is False
         and collection["native_execution_in_transport"] is False
         and collection["Torch_execution_in_transport"] is False,
         "whole original two-window collection and preserved global refusal")
    need(attempt["schema"] == "heptatorch.main3908.dptr-inline.original48.preserved-original-inline-attempt.v1"
         and attempt["outcome"] == "FAIL" and attempt["exception_type"] == "ValueError"
         and attempt["exception_message"] == "unchanged complete global inline encoded cap; full archive remains"
         and type(attempt["complete_traceback"]) is str and bool(attempt["complete_traceback"])
         and attempt["original_function_unchanged"] is True
         and attempt["original_failure_reclassified"] is False
         and attempt["original_global_encoded_cap"] == 4194304
         and attempt["runtime_qualified"] is False
         and original["original-inline.stdout"] == original["original-inline.stderr"] == b""
         and attempt["complete_stdout"] == identity(original["original-inline.stdout"])
         and attempt["complete_stderr"] == identity(original["original-inline.stderr"]),
         "complete original pre-chunk export failure with both full empty streams")
    native_files = [dict(path=row["path"], identity=row["complete_identity"],
                         physical=row["complete_original_physical"]) for row in plan["complete_files"]]
    need(collection["complete_original_files"] == native_files
         and collection["original_part_stream_count"] == plan["complete_part_streams"]
         and collection["original_whole_selected_bytes"] == plan["whole_selected_bytes"],
         "entire native report population and physical rows identical in both metadata")
    streams = []
    for file_index, row in enumerate(plan["complete_files"]):
        for part in row["complete_parts"]:
            streams.append(dict(ordinal=len(streams), file_index=file_index, complete_part=part))
    windows = collection["complete_windows"]
    need(collection["window_count"] == len(windows) == len(contract["original_window_logs"]) == 2,
         "exact two existing native report windows")
    known = {name: identity(raw) for name, raw in original.items()}
    known["complete-evidence.tar.gz"] = contract["original_gzip"]
    covered = []

    for ordinal, (row, fixed) in enumerate(zip(windows, contract["original_window_logs"])):
        need(row["window"] == fixed["window"] == ordinal and row["path"] == fixed["path"]
             and row["identity"] == fixed["identity"]
             and row["index_path"] == "windows/window-" + str(ordinal).zfill(4) + "-index.json",
             "each complete native window matches actual official whole-log identity")
        index_raw = original[row["index_path"]]
        index = values[row["index_path"]]
        need(identity(index_raw) == row["index_identity"]
             and index["schema"] == "heptatorch.main3908.dptr-inline.original48.complete-report-window.v1"
             and index["qualification"] == "TRANSPORT_ONLY"
             and index["window"] == ordinal and index["windows"] == 2
             and index["original_complete_plan"] == identity(plan_raw)
             and index["preserved_original_inline_attempt"] == collection["preserved_original_inline_attempt"]
             and index["complete_original_archive_report"] == identity(archive_raw)
             and index["original_selected_file_count"] == len(native_files)
             and index["original_part_stream_count"] == len(streams)
             and index["original_whole_selected_bytes"] == plan["whole_selected_bytes"]
             and index["original_global_encoded_characters"] == 7376856
             and index["original_global_encoded_cap"] == 4194304
             and index["original_global_encoded_predicate_passed"] is False
             and index["original_failure_reclassified"] is False
             and index["data_plus_whole_plan_plus_whole_index_required"] is True
             and index["application_bytes_remain_in_original_complete_TAR"] is True
             and index["host_received_complete_reports"] is False
             and index["runtime_qualified"] is False
             and index["unchanged_original_limits"] == contract["original_report_limits"]
             and index["explicit_window_limits"] == contract["original_window_limits"],
             "whole native window index without inferring application payload receipt")
        ordinals = index["data_stream_ordinals"]
        need(type(ordinals) is list and ordinals
             and all(type(n) is int and 0 <= n < len(streams) for n in ordinals)
             and ordinals == row["data_stream_ordinals"]
             and index["complete_streams"] == [streams[n] for n in ordinals],
             "every entire declared original stream in its exact window")
        eof = row["complete_EOF"]
        need(eof["status"] == "COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF"
             and eof["schema"] == index["schema"] and eof["window"] == ordinal and eof["windows"] == 2
             and eof["complete_window_index"] == identity(index_raw)
             and eof["original_complete_plan"] == identity(plan_raw)
             and eof["data_stream_ordinals"] == ordinals and eof["streams"] == len(ordinals) + 2
             and type(eof["encoded_characters"]) is int and 0 < eof["encoded_characters"] <= 4194304
             and eof["encoded_cap"] == 4194304 and eof["all_indices_counted"] is True
             and eof["original_global_predicate_passed"] is False
             and eof["original_failure_reclassified"] is False
             and eof["qualification"] == "TRANSPORT_ONLY",
             "all original window EOF metadata and original four-MiB limits")
        known[row["path"]] = fixed["identity"]
        covered.extend(ordinals)

    need(covered == list(range(len(streams))) and set(known) == set(contract["ZIP_members"]),
         "all original native streams once in order and every complete ZIP member bound")
    summary = dict(
        complete_collection=identity(original["complete-window-collection.json"]),
        complete_preserved_inline_attempt=identity(original["original-inline-attempt.json"]),
        complete_original_metadata=[dict(name=name, identity=identity(raw)) for name, raw in original.items()],
        complete_original_native_files=native_files,
        complete_original_native_window_count=len(windows),
        complete_original_native_stream_count=len(streams),
        original_global_encoded_characters=7376856,
        original_global_encoded_cap=4194304,
        original_global_predicate_passed=False,
        original_global_refusal_preserved=True,
        original_failure_reclassified=False,
        actual_application_payload_bytes_received=False,
        actual_TAR_payload_bytes_received=False,
        qualification="METADATA_ONLY")
    return original, known, summary

def receive(R, D, Z, contract, output, cache):
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only Actions token")
    before = official(R, D, contract, token, output, "before")
    path = cache / "original.zip"
    downloaded = D.download(contract, token, path)
    R.save(output / "download.json", dict(complete_original_ZIP=downloaded,
           original_artifact=contract["artifact_id"], native_reexecuted=False))
    raw, physical = R.stable(path, contract["zip"], contract["limits"]["whole_ZIP_bytes"])
    rows, geometry = Z.zip_directory(raw, contract["ZIP_members"],
                                    contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    table = {row["name"]: row for row in rows}
    need(sum(row["expanded"] for row in rows) <= contract["limits"]["maximum_expanded_ZIP_total_bytes"],
         "all original ZIP members together obey unchanged expanded ZIP bound")
    need(table["complete-archive.json"]["expanded"] <= contract["limits"]["maximum_manifest_bytes"]
         and table["complete-export-plan.json"]["expanded"] <= 1048576,
         "whole original manifest and originally bounded export inventory")
    with zipfile.ZipFile(path, "r") as archive:
        archive_raw = archive.read("complete-archive.json")
        plan_raw = archive.read("complete-export-plan.json")
        metadata_raw, known, window_summary = complete_window_metadata(
            R, D, contract, archive, archive_raw, plan_raw, table)
    archived, plan = D.parse_json(archive_raw), D.parse_json(plan_raw)
    need(archived["schema"] == "heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"
         and archived["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
         and archived["independent_every_payload_readback"] is True
         and archived["all_original_payloads_unchanged"] is True
         and archived["qualification"] == "HOLD"
         and archived["earlier_failure_conclusions_changed"] is False
         and archived["runtime_qualified"] is False, "entire original archive receipt and qualification boundary")
    need(set(known) == set(contract["ZIP_members"]), "all eleven original ZIP identities explicitly bound")
    whole = Z.whole_zip(raw, contract["ZIP_members"], known,
                       contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    need(whole["ZIP"] == contract["zip"] and whole["geometry"] == geometry,
         "whole original ZIP, all eleven complete members, CRC and deflate EOF")
    del raw
    R.save(output / "complete-ZIP-readback.json", whole)
    R.write_raw(output / "original-complete-archive.json", archive_raw)
    R.write_raw(output / "original-complete-export-plan.json", plan_raw)
    for name, value in metadata_raw.items():
        if name not in ("complete-archive.json", "complete-export-plan.json"):
            R.write_raw(output / ("original-" + name.replace("/", "__")), value)
    original = {}
    for row in archived["complete_files"]:
        name = row["path"]
        need(type(name) is str and name and not name.startswith("/")
             and all(p not in ("", ".", "..") for p in name.split("/"))
             and name not in original, "unique normalized entire archive roster")
        original[name] = row
    need(len(original) == contract["original_TAR_member_count"]
         and list(original) == sorted(original), "whole original manifest population and canonical original order")
    app_prefix = "applications/step16x2/"
    app_groups = {}
    for name, row in original.items():
        if name.startswith(app_prefix):
            group = name[len(app_prefix):].split("/", 1)[0]
            fact = app_groups.setdefault(group, dict(files=0, declared_bytes=0))
            fact["files"] += 1
            fact["declared_bytes"] += row["identity"]["bytes"]
    need(app_groups, "original application subtree appears in the complete manifest")
    need(plan["schema"] == "heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"
         and plan["qualification"] == "TRANSPORT_ONLY"
         and plan["original_global_encoded_character_cap"] == 4194304
         and plan["original_raw_stream_cap"] == 1048576
         and plan["raw_part_bytes"] == 900000 and plan["original_chunk_characters"] == 16384
         and plan["all_whole_file_bytes_retained"] is True
         and plan["no_qualification_promoted"] is True, "entire original export contract")
    names, raw_total, parts, encoded_total = set(), 0, 0, 0
    for row in plan["complete_files"]:
        name, pin = row["path"], row["complete_identity"]
        need(name not in names and name in original and pin == original[name]["identity"]
             and row["complete_original_physical"] == original[name]["physical"]
             and pin["bytes"] <= 16777216, "all complete report identities match original full archive")
        names.add(name)
        at = 0
        for index, part in enumerate(row["complete_parts"]):
            need(part["part_index"] == index and part["start"] == at
                 and part["end_exclusive"] == at + part["complete_identity"]["bytes"]
                 and part["complete_identity"]["bytes"] <= 900000
                 and part["member"] == "reports/" + name + ".part-" + str(index).zfill(4) + ".utf8",
                 "all ordered whole original report ranges")
            at = part["end_exclusive"]
            encoded_total += part["encoded_characters"]
            parts += 1
        need(row["complete_parts"] and at == pin["bytes"], "whole report EOF coverage")
        raw_total += pin["bytes"]
    need(raw_total == plan["whole_selected_bytes"] <= 67108864
         and parts == plan["complete_part_streams"], "entire proposed original report population")
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = official(R, D, contract, token, output, "after")
    need(before == after, "all complete official provenance unchanged after whole reception")
    result = dict(schema="heptatorch.main3908.dptr-inline.original48.complete-report-metadata-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_ZIP_AND_REPORT_METADATA_ONLY",
        original_run=contract["original"], complete_ZIP=contract["zip"],
        complete_original_window_metadata=window_summary,
        original_application_prefix=app_prefix,
        application_manifest_groups=app_groups,
        original_TAR_payload_bytes_declared=sum(row["identity"]["bytes"] for row in original.values()),
        application_manifest_count=sum(row["files"] for row in app_groups.values()),
        actual_application_case_files_received=False,
        complete_original_archive_manifest=identity(archive_raw), complete_original_export_plan=identity(plan_raw),
        complete_original_archive=archived["archive"], archive_roster_files=len(original),
        proposed_report_files=len(names), proposed_report_parts=parts, proposed_report_raw_bytes=raw_total,
        proposed_report_encoded_characters_without_plan=encoded_total,
        complete_original_ZIP_final_readback=final_zip, original_failure_reclassified=False,
        actual_TAR_payload_reports_received=False, actual_ELF_stack_or_behavior_recomputed=False,
        archived_code_executed=False, native_reexecuted=False, Torch_reexecuted=False,
        full_original_qualification=False, complete_selected_file_count=len(metadata_raw),
        complete_selected_bytes=sum(len(value) for value in metadata_raw.values()), runtime_qualified=False)
    R.save(output / "result.json", result)
    return result

def main():
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "CPython3.12 -I -S -B without optimization")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receive", "export"), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    lock_raw, lock, raw = inputs(args.source_lock_sha256)
    R = load_module("original_controller.py", raw["original_controller.py"])
    D = load_module("original_download.py", raw["original_download.py"])
    Z = load_module("original_zip.py", raw["original_zip.py"])
    contract = D.parse_json(raw["contract.json"])
    need(contract["schema"] == "heptatorch.main3908.dptr-inline.original48.complete-report-metadata-receive.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "exact repository, source branch and fixed successful original run")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / "hia-main3908-dptr-inline-original48-metadata-receipt"
         and cache == temp / "hia-main3908-dptr-inline-original48-metadata-cache",
         "fixed isolated output and cache outside all producer sources")
    if args.phase == "export":
        output.mkdir(parents=True, exist_ok=True)
        return R.export_complete(D, contract, output)
    need(not output.exists() and not cache.exists(), "fresh original receipt directories")
    output.mkdir()
    cache.mkdir()
    try:
        source = {}
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value, "whole receiver source before actual receipt")
            source[name] = dict(identity=identity(value), physical=state)
        R.save(output / "source-before.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), original_helpers_unchanged=True))
        R.save(output / "workflow-context.json", {key: os.environ.get(key) for key in
            ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")})
        result = receive(R, D, Z, contract, output, cache)
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value and state == source[name]["physical"],
                 "whole receiver source and physical custody unchanged")
        R.save(output / "source-after.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), complete_source_bytes_unchanged=True))
        print(json.dumps(dict(status=result["status"], files=result["complete_selected_file_count"],
            bytes=result["complete_selected_bytes"], original_failure_reclassified=False,
            native_reexecuted=False, runtime_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException as error:
        R.save(output / "failure.json", dict(status="FAIL_ORIGINAL_MAIN3908_DPTR_INLINE_ORIGINAL48_METADATA_RECEIPT",
            exception_type=type(error).__name__, exception=str(error),
            complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
            native_reexecuted=False, runtime_qualified=False))
        raise

if __name__ == "__main__":
    main()
