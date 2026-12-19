#!/usr/bin/env python3
"""Recover all original native3908 reports in three fixed bounded windows."""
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
        raise ValueError("Native3908 original report window receiver: " + why)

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
    need(lock["schema"] == "heptatorch.main3908.original-native-report-window.source-lock.v1", "fixed source-lock schema")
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

def fixed_window(R, D, contract, plan, index):
    raw, _ = R.stable(HERE / "fixed-window-plan.json", contract["fixed_window_plan"], 1048576)
    fixed = D.parse_json(raw)
    need(fixed["schema"] == "heptatorch.main3908.original-native-report-windows.v1"
         and fixed["original_export_plan"] == contract["original_export_plan"]
         and fixed["original_archive_manifest"] == contract["original_archive_manifest"]
         and fixed["window_count"] == len(fixed["complete_windows"]) == 3 and index in (0, 1, 2),
         "source-owned three-window plan and both complete original metadata identities")
    all_names, next_ordinal, totals = [], 0, dict(files=0, parts=0, raw_bytes=0, encoded_characters=0)
    for number, window in enumerate(fixed["complete_windows"]):
        names = window["complete_report_names"]
        need(window["window"] == number and window["first_ordinal"] == next_ordinal
             and window["last_ordinal"] == next_ordinal + len(names) - 1
             and window["files"] == len(names), "exact contiguous whole-file window")
        observed = dict(files=len(names), parts=0, raw_bytes=0, encoded_characters=0)
        for name, row in zip(names, plan["complete_files"][next_ordinal:next_ordinal + len(names)]):
            need(name == row["path"], "all original file names retain their exact complete plan order")
            observed["parts"] += len(row["complete_parts"])
            observed["raw_bytes"] += row["complete_identity"]["bytes"]
            observed["encoded_characters"] += sum(p["encoded_characters"] for p in row["complete_parts"])
        need(observed == dict(files=window["files"], parts=window["parts"],
             raw_bytes=window["raw_bytes"], encoded_characters=window["original_encoded_characters"])
             and observed["encoded_characters"] <= contract["limits"]["maximum_original_report_encoded_characters_per_window"],
             "all fixed original per-window populations and original encoded counts")
        next_ordinal += len(names)
        all_names.extend(names)
        for key, value in observed.items():
            totals[key] += value
    need(all_names == [row["path"] for row in plan["complete_files"]]
         and len(all_names) == len(set(all_names)) == next_ordinal == 85
         and totals == dict(files=85, parts=114, raw_bytes=33665062, encoded_characters=6714624),
         "all eighty-five original reports covered once without omission or overlap")
    return fixed["complete_windows"][index]


def receive(R, D, Z, A, contract, window, output, cache):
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
    frozen_archive, _ = R.stable(HERE / "original-complete-archive.json", contract["original_archive_manifest"])
    frozen_plan, _ = R.stable(HERE / "original-complete-export-plan.json", contract["original_export_plan"])
    need(archive_raw == frozen_archive and plan_raw == frozen_plan,
         "both whole original metadata members equal already received immutable source inputs")
    archived, plan = D.parse_json(archive_raw), D.parse_json(plan_raw)
    need(archived["schema"] == "heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"
         and archived["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
         and archived["independent_every_payload_readback"] is True
         and archived["earlier_failure_conclusions_changed"] is False
         and archived["runtime_qualified"] is False, "entire original archive receipt and qualification boundary")
    known = {"complete-archive.json": identity(archive_raw), "complete-export-plan.json": identity(plan_raw),
             "complete-evidence.tar.gz": archived["archive"]}
    need(archived["archive"] == contract["gzip"], "fixed complete original gzip identity")
    whole = Z.whole_zip(raw, contract["ZIP_members"], known,
                       contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    need(whole["ZIP"] == contract["zip"] and whole["geometry"] == geometry,
         "whole original ZIP, all three complete members, CRC and deflate EOF")
    del raw
    R.save(output / "complete-ZIP-readback.json", whole)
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
         and parts == plan["complete_part_streams"]
         and (len(names), parts, raw_total, encoded_total) == (85, 114, 33665062, 6714624),
         "entire proposed original report population and original failed encoded total")
    need(fixed_window(R, D, contract, plan, window["window"]) == window,
         "window revalidated against the complete actual original export plan")
    need(len(original) == contract["complete_original_archive_files"] == 3480
         and sum(row["identity"]["bytes"] for row in original.values())
             == contract["complete_original_payload_bytes"] == 586145026,
         "whole original archive population and all payload bytes")
    _, _, payload_end, exact_tar_bytes = A.rows_and_extent(archived, 3480)
    need(exact_tar_bytes == contract["exact_complete_TAR_bytes"] == 590919680,
         "exact original PAX/header/alignment-derived TAR extent")
    gzip_path = cache / "complete-evidence.tar.gz"
    digest, written = hashlib.sha256(), 0
    with zipfile.ZipFile(path, "r") as archive:
        with archive.open("complete-evidence.tar.gz", "r") as source, gzip_path.open("xb") as target:
            while True:
                block = source.read(1048576)
                if not block:
                    break
                written += len(block)
                need(written <= contract["gzip"]["bytes"], "bounded complete gzip extraction")
                digest.update(block)
                need(target.write(block) == len(block), "complete gzip cache write")
            target.flush()
            os.fsync(target.fileno())
    need(dict(bytes=written, sha256=digest.hexdigest()) == contract["gzip"],
         "entire original gzip through ZIP CRC and EOF")
    proof = A.materialize_and_receive(Z, archived, gzip_path, contract["gzip"], 3480,
                                     window["complete_report_names"], cache, output / "selected")
    need(proof["whole_payloads_read"] == 3480 and proof["all_headers_and_PAX_bytes_equal"] is True
         and proof["all_payload_SHA256_equal"] is True and proof["complete_TAR_EOF"] is True
         and proof["complete_selected_independent_readbacks"] is True
         and proof["exact_uncompressed_tar_bytes"] == 590919680,
         "every selected and unselected original header, payload, mode, padding and complete EOF")
    R.save(output / "complete-TAR-readback.json", proof)
    received = {}
    for name in window["complete_report_names"]:
        raw, current = R.stable(output / "selected" / name, original[name]["identity"],
                                contract["limits"]["maximum_selected_member_bytes"])
        raw.decode("utf-8", errors="strict")
        received[name] = dict(original_manifest_row=original[name],
                              current_extracted_physical=current, identity=identity(raw))
    need(sum(row["identity"]["bytes"] for row in received.values()) == window["raw_bytes"]
         and len(received) == window["files"], "entire original selected window independently read back")
    R.save(output / "complete-selection.json", dict(window=window, complete_selected_originals=received,
        extracted_physical_records_are_new_not_historical=True,
        original_archive_manifest=identity(archive_raw), original_export_plan=identity(plan_raw),
        both_original_metadata_wholebytes_equal_pinned_inputs=True))
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = official(R, D, contract, token, output, "after")
    need(before == after, "all complete official provenance unchanged after whole reception")
    result = dict(schema="heptatorch.main3908.original-native-report-window.receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_WINDOW_BYTES_ONLY", window=window["window"],
        original_run=contract["original"], complete_ZIP=contract["zip"],
        complete_original_archive_manifest=identity(archive_raw), complete_original_export_plan=identity(plan_raw),
        complete_original_archive=archived["archive"], archive_roster_files=len(original),
        complete_original_payload_bytes=586145026, complete_materialized_TAR=proof["complete_materialized_TAR_identity"],
        complete_selected_file_count=len(received), complete_selected_bytes=window["raw_bytes"],
        complete_original_window=window, complete_TAR_readback=identity(R.stable(output / "complete-TAR-readback.json")[0]),
        complete_original_ZIP_final_readback=final_zip, original_failure_reclassified=False,
        actual_original_report_bytes_received=True, actual_ELF_stack_or_behavior_recomputed=False,
        archived_code_executed=False, native_reexecuted=False, Torch_reexecuted=False,
        full_original_qualification=False, runtime_qualified=False)
    R.save(output / "result.json", result)
    return result

def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 3)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "CPython3.12.3 -I -S -B without optimization")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receive", "export"), required=True)
    parser.add_argument("--window", type=int, choices=(0, 1, 2), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    lock_raw, lock, raw = inputs(args.source_lock_sha256)
    R = load_module("original_controller.py", raw["original_controller.py"])
    D = load_module("original_download.py", raw["original_download.py"])
    Z = load_module("original_zip.py", raw["original_zip.py"])
    A = load_module("archive_reader.py", raw["archive_reader.py"])
    T = load_module("transport.py", raw["transport.py"])
    contract = D.parse_json(raw["contract.json"])
    need(contract["schema"] == "heptatorch.main3908.original-native-report-window.contract.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and HERE == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
             / "tools/main3908_original_native_reports_receive_v1",
         "exact repository, source branch, namespace and fixed original failed run")
    need(identity(raw["original-complete-archive.json"]) == contract["original_archive_manifest"]
         and identity(raw["original-complete-export-plan.json"]) == contract["original_export_plan"],
         "both complete fixed original metadata inputs")
    plan = D.parse_json(raw["original-complete-export-plan.json"])
    window = fixed_window(R, D, contract, plan, args.window)
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / ("hia-main3908-original-reports-window-" + str(args.window))
         and cache == temp / ("hia-main3908-original-reports-cache-" + str(args.window)),
         "fixed isolated per-window output and cache outside all producer sources")
    if args.phase == "export":
        output.mkdir(parents=True, exist_ok=True)
        try:
            return T.export_window(R, D, contract, plan, window, output)
        except BaseException as error:
            try:
                R.save(output / "export-failure.json", dict(status="FAIL_COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT",
                    window=args.window, exception_type=type(error).__name__, exception=str(error),
                    complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
                    all_attempted_output_bytes_preserved=True, native_reexecuted=False, runtime_qualified=False))
            except BaseException as saving:
                error.add_note("Preserving the export failure also failed: " + repr(saving))
            raise
    need(not output.exists() and not cache.exists(), "fresh original window receipt directories")
    output.mkdir()
    cache.mkdir()
    try:
        source = {}
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value, "whole receiver source before actual receipt")
            source[name] = dict(identity=identity(value), physical=state)
        R.save(output / "source-before.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), original_download_ZIP_controller_unchanged=True,
            gzip_TAR_algorithms_unchanged=True, exact_archive_schema_derivation=True))
        R.save(output / "workflow-context.json", dict(window=args.window, complete_context={
            key: os.environ.get(key) for key in
            ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")}))
        result = receive(R, D, Z, A, contract, window, output, cache)
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value and state == source[name]["physical"],
                 "whole receiver source and physical custody unchanged")
        R.save(output / "source-after.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), complete_source_bytes_unchanged=True))
        print(json.dumps(dict(status=result["status"], window=args.window,
            files=result["complete_selected_file_count"], bytes=result["complete_selected_bytes"],
            original_failure_reclassified=False, native_reexecuted=False,
            runtime_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException as error:
        try:
            R.save(output / "failure.json", dict(status="FAIL_ORIGINAL_MAIN3908_REPORT_WINDOW_RECEIPT",
                window=args.window, exception_type=type(error).__name__, exception=str(error),
                complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
                native_reexecuted=False, runtime_qualified=False))
        except BaseException as saving:
            error.add_note("Preserving the receipt failure also failed: " + repr(saving))
        raise

if __name__ == "__main__":
    main()
