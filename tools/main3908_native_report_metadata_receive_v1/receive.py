#!/usr/bin/env python3
"""Receive one fixed native3908 ZIP and its complete report metadata only."""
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
        raise ValueError("Native3908 original metadata receiver: " + why)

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
    need(lock["schema"] == "heptatorch.main3908.metadata-receiver-source-lock.v1", "fixed source-lock schema")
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
         fixed["path"], "push", "completed", "failure"), "exact original failed run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "whole original job population")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["head_sha"] == fixed["head"]
         and job["run_id"] == fixed["run_id"] and job["run_attempt"] == 1
         and job["status"] == "completed" and job["conclusion"] == "failure", "exact original failed job")
    need([s["number"] for s in job["steps"] if s["conclusion"] == "failure"] == [13]
         and all(next(s for s in job["steps"] if s["number"] == n)["conclusion"] == "success"
                 for n in range(5, 13)), "native phases passed; inline export failure preserved")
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
    need(table["complete-archive.json"]["expanded"] <= contract["limits"]["maximum_manifest_bytes"]
         and table["complete-export-plan.json"]["expanded"] <= 1048576,
         "whole original manifest and originally bounded export inventory")
    with zipfile.ZipFile(path, "r") as archive:
        archive_raw = archive.read("complete-archive.json")
        plan_raw = archive.read("complete-export-plan.json")
    archived, plan = D.parse_json(archive_raw), D.parse_json(plan_raw)
    need(archived["schema"] == "heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"
         and archived["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
         and archived["independent_every_payload_readback"] is True
         and archived["earlier_failure_conclusions_changed"] is False
         and archived["runtime_qualified"] is False, "entire original archive receipt and qualification boundary")
    known = {"complete-archive.json": identity(archive_raw), "complete-export-plan.json": identity(plan_raw),
             "complete-evidence.tar.gz": archived["archive"]}
    whole = Z.whole_zip(raw, contract["ZIP_members"], known,
                       contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    need(whole["ZIP"] == contract["zip"] and whole["geometry"] == geometry,
         "whole original ZIP, all three complete members, CRC and deflate EOF")
    del raw
    R.save(output / "complete-ZIP-readback.json", whole)
    R.write_raw(output / "original-complete-archive.json", archive_raw)
    R.write_raw(output / "original-complete-export-plan.json", plan_raw)
    original = {}
    for row in archived["complete_files"]:
        name = row["path"]
        need(type(name) is str and name and not name.startswith("/")
             and all(p not in ("", ".", "..") for p in name.split("/"))
             and name not in original, "unique normalized entire archive roster")
        original[name] = row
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
    result = dict(schema="heptatorch.main3908.complete-native-report-metadata-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_ZIP_AND_REPORT_METADATA_ONLY",
        original_run=contract["original"], complete_ZIP=contract["zip"],
        complete_original_archive_manifest=identity(archive_raw), complete_original_export_plan=identity(plan_raw),
        complete_original_archive=archived["archive"], archive_roster_files=len(original),
        proposed_report_files=len(names), proposed_report_parts=parts, proposed_report_raw_bytes=raw_total,
        proposed_report_encoded_characters_without_plan=encoded_total,
        complete_original_ZIP_final_readback=final_zip, original_failure_reclassified=False,
        actual_TAR_payload_reports_received=False, actual_ELF_stack_or_behavior_recomputed=False,
        archived_code_executed=False, native_reexecuted=False, Torch_reexecuted=False,
        full_original_qualification=False, complete_selected_file_count=2,
        complete_selected_bytes=len(archive_raw) + len(plan_raw), runtime_qualified=False)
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
    need(contract["schema"] == "heptatorch.main3908.complete-native-report-metadata-receive.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "exact repository, source branch and fixed original failed run")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / "hia-main3908-original-metadata-receipt"
         and cache == temp / "hia-main3908-original-metadata-cache",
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
        R.save(output / "failure.json", dict(status="FAIL_ORIGINAL_MAIN3908_METADATA_RECEIPT",
            exception_type=type(error).__name__, exception=str(error),
            complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
            native_reexecuted=False, runtime_qualified=False))
        raise

if __name__ == "__main__":
    main()
