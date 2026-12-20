#!/usr/bin/env python3
"""Relay the one completed Tensor3908 receipt ZIP in two original-limit byte windows."""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import resource
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("fixed Tensor3908 receipt ZIP window: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def json_raw(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def load_module(name, raw):
    module = types.ModuleType("tensor3908_receipt_window_" + name.replace(".", "_"))
    module.__file__ = str(HERE / name)
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def source_inputs(expected):
    lock_path = HERE / "source-lock.json"
    before = lock_path.lstat()
    need(lock_path.resolve(strict=True) == lock_path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical complete source lock")
    lock_raw = lock_path.read_bytes()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(lock_path.lstat(), key) for key in fields)
         and identity(lock_raw)["sha256"] == expected, "whole immutable source lock and physical readback")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.public.tensor3908.receipt-zip-window-source-lock.v1"
         and {p.name for p in HERE.iterdir() if p.is_file()} == set(lock["files"]) | {"source-lock.json"},
         "all complete source files, without another target or mutable profile")
    raw = {}
    for name, pin in lock["files"].items():
        path = HERE / name
        state = path.lstat()
        need(path.resolve(strict=True) == path and stat.S_ISREG(state.st_mode)
             and state.st_nlink == 1, "ordinary frozen source " + name)
        value = path.read_bytes()
        need(identity(value) == pin and all(getattr(state, key) == getattr(path.lstat(), key)
             for key in fields), "every complete source before loading " + name)
        if name.endswith(".py"):
            compile(value, str(path), "exec", dont_inherit=True, optimize=0)
        raw[name] = value
    R = load_module("original_controller.py", raw["original_controller.py"])
    D = load_module("original_download.py", raw["original_download.py"])
    Z = load_module("original_zip.py", raw["original_zip.py"])
    contract = D.parse_json(raw["contract.json"])
    parent = D.parse_json(raw["original-contract.json"])
    need(contract["schema"] == "heptatorch.public.tensor3908.fixed-receipt-ZIP-windows.v1"
         and contract["limits"] == parent["limits"], "all original numeric export limits remain exact")
    need(contract["zip"] == dict(bytes=4757234,
        sha256="4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7")
         and contract["artifact_id"] == 17347049206
         and contract["original"]["run_id"] == 50570877795
         and contract["original"]["job_id"] == 156042288008,
         "this one original failed receipt and no generalized download target")
    need(contract["raw_part_bytes"] == parent["limits"]["raw_part_bytes"] == 675000
         and contract["window_part_ranges"] == [[0, 4], [4, 8]]
         and contract["whole_part_count"] == 8 and contract["whole_member_count"] == 188,
         "two complete original-ZIP byte windows")
    for name, pin in contract["complete_parent_sources"].items():
        need(identity(raw[name]) == pin, "entire unchanged original source " + name)
    names = expected_names(parent, contract)
    need(names == contract["complete_expected_ZIP_names"] and len(names) == 188,
         "all original receipt and original control member names from the complete writers")
    source = {name: dict(identity=identity(value),
        physical=R.stable(HERE / name, identity(value))[1]) for name, value in raw.items()}
    return R, D, Z, contract, parent, raw, lock_raw, source

def layout(total, part_size):
    need(type(total) is int and total >= 0 and type(part_size) is int and part_size > 0,
         "ordinary exact integer ZIP extent and part size")
    return [dict(index=index, start=start, end=min(start + part_size, total))
            for index, start in enumerate(range(0, total, part_size) if total else [0])]

def expected_names(parent, contract):
    selected = parent["original_public_cli_copy"]["complete_selected_identities"]
    need(len(selected) == 158 and sum(row["bytes"] for row in selected) == 33880354,
         "all158 complete original selected identities and bytes")
    meta = contract["complete_receipt_metadata_names"]
    controls = contract["complete_control_member_names"]
    need(len(meta) == len(set(meta)) == 18 and len(controls) == len(set(controls)) == 12,
         "all eighteen original receipt metadata and twelve original control files")
    return sorted([contract["receipt_prefix"] + name for name in meta] +
                  [contract["receipt_prefix"] + "selected/" + format(i, "04d") + ".bin"
                   for i in range(158)] +
                  [contract["controls_prefix"] + name for name in controls])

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
    frozen_artifacts = D.parse_json(R.stable(HERE / "original-artifacts.json")[0])
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    need({key: run[key] for key in keys} == {key: frozen_run[key] for key in keys}
         and (run["id"], run["head_sha"], run["run_attempt"], run["status"], run["conclusion"]) ==
             (fixed["run_id"], fixed["head"], fixed["attempt"], "completed", "failure"),
         "the exact failed original run, never a reclassified success")
    need(jobs == frozen_jobs and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "the whole original attempt and every original job field")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["run_id"] == fixed["run_id"]
         and job["run_attempt"] == fixed["attempt"] and job["head_sha"] == fixed["head"]
         and job["status"] == "completed" and job["conclusion"] == "failure",
         "the original completed failed job")
    need([row["number"] for row in job["steps"] if row["conclusion"] == "failure"] == [5]
         and next(row for row in job["steps"] if row["number"] == 4)["conclusion"] == "success",
         "original complete reception success and separate original export failure")
    need(artifacts == frozen_artifacts and artifacts["total_count"] ==
         len(artifacts["artifacts"]) == 1, "the complete original single artifact list")
    artifact = artifacts["artifacts"][0]
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == fixed["run_id"]
         and artifact["workflow_run"]["head_sha"] == fixed["head"], "whole fixed original artifact identity")
    binding = dict(complete_original_job=job, complete_original_artifacts=artifacts,
                   original_run={key: run[key] for key in keys})
    R.save(output / (label + "-binding.json"), binding)
    return binding

def validate_original(R, D, contract, parent, admitted, complete, output):
    prefix = contract["receipt_prefix"]
    def original(name, maximum=None):
        raw, state = R.stable(admitted / "complete-members" / (prefix + name),
            complete[prefix + name]["identity"], maximum)
        return raw
    inventory_raw = original("transport-inventory.json", contract["limits"]["maximum_stream_bytes"])
    inventory = D.parse_json(inventory_raw)
    result = D.parse_json(original("result.json"))
    need(result["status"] == "PASS_COMPLETE_ORIGINAL_TENSOR3908_REPORT_BYTES_ONLY"
         and result["complete_selected_file_count"] == 158
         and result["complete_selected_bytes"] == 33880354
         and result["original_run"] == parent["original"]
         and result["complete_ZIP"] == parent["zip"]
         and result["complete_actual_source_manifest_bindings"] == parent["source_pins"]
         and result["original_failure_reclassified"] is False
         and result["archived_application_code_executed"] is False
         and result["native_reexecuted"] is False and result["Torch_reexecuted"] is False
         and result["public_tensor_qualified"] is False, "whole original receipt retains its exact byte-only scope")
    expected = parent["original_public_cli_copy"]["complete_selected_identities"]
    rows = result["complete_selected_files"]
    need(len(rows) == 158, "every complete original selected receipt row")
    for index, (row, fixed) in enumerate(zip(rows, expected)):
        stored = "selected/" + format(index, "04d") + ".bin"
        pin = dict(bytes=fixed["bytes"], sha256=fixed["sha256"])
        need(row["original_path"] == fixed["path"] and row["stored_path"] == stored
             and row["identity"] == pin and complete[prefix + stored]["identity"] == pin
             and row["every_original_payload_byte_received"] is True,
             "original file mapping and whole payload identity " + str(index))
    need(complete[prefix + "original-manifest.json"]["identity"] ==
         parent["original_public_cli_copy"]["original_manifest"], "whole original44,386-row manifest bytes")
    source_before = D.parse_json(original("source-before.json"))
    source_after = D.parse_json(original("source-after.json"))
    old_lock = D.parse_json(R.stable(HERE / "original-source-lock.json")[0])
    need(source_before["complete_sources"] == source_after["complete_sources"]
         and source_before["complete_source_lock"] == source_after["complete_source_lock"] ==
             identity(R.stable(HERE / "original-source-lock.json")[0])
         and set(source_before["complete_sources"]) == set(old_lock["files"])
         and all(source_before["complete_sources"][name]["identity"] == pin
                 for name, pin in old_lock["files"].items()),
         "all original source content and unchanged historical physical records")
    need(source_after["complete_source_bytes_unchanged"] is True, "the original source-after complete readback")
    context = D.parse_json(original("workflow-context.json"))
    need(context["GITHUB_REPOSITORY"] == contract["repository"]
         and context["GITHUB_SHA"] == contract["original"]["head"]
         and context["GITHUB_RUN_ID"] == str(contract["original"]["run_id"])
         and context["GITHUB_RUN_ATTEMPT"] == str(contract["original"]["attempt"]),
         "original receipt workflow context belongs to the fixed failed run")
    files = inventory["files"]
    names = [row["path"] for row in files]
    expected_names_local = [name[len(prefix):] for name in contract["complete_expected_ZIP_names"]
                            if name.startswith(prefix) and name != prefix + "transport-inventory.json"]
    need(len(files) == inventory["file_count"] == 175
         and len(names) == len(set(names)) and set(names) == set(expected_names_local)
         and names == sorted(names, key=lambda name: PurePosixPath(name).parts)
         and inventory["original_run"] == parent["original"]
         and inventory["original_artifact"] == dict(id=parent["artifact_id"],
             name=parent["artifact_name"], **parent["zip"])
         and inventory["all_selected_and_metadata_files_complete"] is True
         and inventory["original_failure_reclassified"] is False,
         "complete original proposed export inventory in original Path component order")
    raw_total, encoded_total, parts = 0, 0, 0
    for ordinal, row in enumerate(files):
        value = original(row["path"])
        need(row["ordinal"] == ordinal and identity(value) == row["complete_identity"],
             "each complete original inventory file bytes")
        raw_total += len(value)
        intervals = layout(len(value), contract["raw_part_bytes"])
        need(len(row["complete_parts"]) == len(intervals), "every original part including an empty stream")
        for old, interval in zip(row["complete_parts"], intervals):
            payload = value[interval["start"]:interval["end"]]
            chunks = D.binary_chunks(old["member"], payload, old["role"])
            encoded = sum(len(chunk["encoded"]) for chunk in chunks)
            need(old["index"] == interval["index"] and old["start"] == interval["start"]
                 and old["end"] == interval["end"] and old["raw_identity"] == identity(payload)
                 and old["encoded_characters"] == encoded and old["chunk_count"] == len(chunks)
                 and old["member"] == "tensor-baseline/" + row["path"] + ".part-" + str(old["index"])
                 and old["role"] == "complete-public-tensor-baseline-original-and-receiver-bytes",
                 "all original proposed part identities and exact original encoding counts")
            encoded_total += encoded
            parts += 1
    inv_chunks = D.binary_chunks("tensor-baseline/complete-inventory.json", inventory_raw,
                                "complete-public-tensor-baseline-inventory")
    encoded_total += sum(len(chunk["encoded"]) for chunk in inv_chunks)
    total_raw = raw_total + len(inventory_raw)
    need(inventory["complete_raw_file_bytes"] == raw_total
         and inventory["raw_part_bytes"] == contract["raw_part_bytes"], "original full raw census")
    predicates = dict(encoded=encoded_total <= contract["limits"]["maximum_encoded_characters"],
                      raw=total_raw <= contract["limits"]["maximum_export_raw_bytes"])
    need(not all(predicates.values()), "the original global export refusal is preserved and explained")
    R.write_raw(output / "original-transport-inventory.json", inventory_raw)
    report = dict(schema="heptatorch.public.tensor3908.receipt-original-bindings.v1",
        status="PASS_COMPLETE_ORIGINAL_RECEIPT_BYTES_ONLY",
        original_complete_receipt=identity(original("result.json")), original_inventory=identity(inventory_raw),
        complete_original_selected_rows=rows, complete_original_selected_files=158,
        complete_original_selected_bytes=33880354, original_proposed_file_count=175,
        original_proposed_part_count=parts, original_complete_raw_including_inventory=total_raw,
        original_complete_encoded_including_inventory=encoded_total,
        original_global_limit_predicates=predicates, original_global_export_passed=False,
        original_failure_reclassified=False, original_physical_records_are_historical_data=True,
        selected_bodies_are_inside_whole_ZIP_byte_parts=True,
        current_native_or_Torch_execution=False, public_tensor_qualified=False)
    R.save(output / "original-bindings.json", report)
    return report

def receive(R, D, Z, contract, parent, raw_sources, lock_raw, source, output, cache, window):
    token = os.environ.get("GH_TOKEN", "")
    need(token, "read-only artifact token")
    R.save(output / "source-before.json", dict(complete_sources=source,
        complete_source_lock=identity(lock_raw)))
    R.save(output / "workflow-context.json", {key: os.environ.get(key) for key in
        ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
         "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")})
    before = official(R, D, contract, output, "before", token)
    path = cache / "original.zip"
    downloaded = D.download(contract, token, path)
    raw, physical = R.stable(path, contract["zip"], contract["zip"]["bytes"])
    names = contract["complete_expected_ZIP_names"]
    known = {contract["receipt_prefix"] + "selected/" + format(index, "04d") + ".bin":
             dict(bytes=row["bytes"], sha256=row["sha256"])
             for index, row in enumerate(parent["original_public_cli_copy"]["complete_selected_identities"])}
    known[contract["receipt_prefix"] + "original-manifest.json"] = parent["original_public_cli_copy"]["original_manifest"]
    directory, geometry = Z.zip_directory(raw, names, contract["limits"]["maximum_export_raw_bytes"])
    expanded = sum(row["expanded"] for row in directory)
    need(expanded <= contract["limits"]["maximum_export_raw_bytes"]
         and len(directory) == 188, "all188 original members and the unchanged raw total bound")
    for row in directory:
        maximum = (contract["limits"]["maximum_manifest_bytes"]
                   if row["name"] == contract["receipt_prefix"] + "original-manifest.json"
                   else contract["limits"]["maximum_selected_member_bytes"])
        need(row["expanded"] <= maximum, "all original single-member bounds")
    admitted = cache / "admitted"
    admitted.mkdir()
    report = Z.whole_zip(raw, names, known, contract["limits"]["maximum_export_raw_bytes"], admitted)
    need(report["ZIP"] == contract["zip"] and report["geometry"] == geometry
         and report["member_count"] == 188, "whole original ZIP CRC/deflate/EOF and independent member reader")
    R.save(output / "complete-ZIP-readback.json", report)
    bindings = validate_original(R, D, contract, parent, admitted, report["complete_members"], output)
    all_parts = []
    for part in layout(len(raw), contract["raw_part_bytes"]):
        payload = raw[part["start"]:part["end"]]
        all_parts.append(dict(**part, raw_identity=identity(payload),
                              stored_path="ZIP-parts/" + format(part["index"], "04d") + ".bin"))
    need(len(all_parts) == 8 and all_parts[0]["start"] == 0 and all_parts[-1]["end"] == len(raw),
         "all eight original ZIP parts span the complete fixed bytes")
    first, end = contract["window_part_ranges"][window]
    chosen = all_parts[first:end]
    need(len(chosen) == 4 and [p["index"] for p in chosen] == list(range(first, end)),
         "this exact independent four-part window")
    for part in chosen:
        R.write_raw(output / part["stored_path"], raw[part["start"]:part["end"]])
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = official(R, D, contract, output, "after", token)
    need(before == after, "complete original official before/after remains unchanged")
    for name, item in source.items():
        actual, state = R.stable(HERE / name, item["identity"])
        need(actual == raw_sources[name] and state == item["physical"], "complete source physical custody unchanged")
    R.save(output / "source-after.json", dict(complete_sources=source, complete_source_lock=identity(lock_raw)))
    window_result = dict(schema="heptatorch.public.tensor3908.fixed-receipt-ZIP-window.v1",
        status="PASS_FIXED_ORIGINAL_ZIP_WINDOW_READY_FOR_ORIGINAL_BOUNDED_EXPORT",
        window=window, windows=2, original_run=contract["original"], original_artifact_id=contract["artifact_id"],
        whole_ZIP=downloaded, complete_ZIP_after_readback=final_zip,
        complete_ZIP_member_count=188, complete_ZIP_expanded_bytes=expanded,
        complete_all_ZIP_byte_parts=all_parts, complete_this_window_parts=chosen,
        source_contract=identity(raw_sources["contract.json"]),
        complete_original_inventory=bindings["original_inventory"],
        complete_original_selected_files=158, complete_original_selected_bytes=33880354,
        original_global_export_passed=False, original_failure_reclassified=False,
        entire_two_window_collection_required=True, both_windows_host_received=False,
        native_reexecuted=False, Torch_reexecuted=False, public_tensor_qualified=False)
    R.save(output / "window.json", window_result)
    return window_result

def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "the exact CPython3.12 -I -S -B source-owned receiver")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receive", "export"), required=True)
    parser.add_argument("--window", type=int, choices=(0, 1), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    R, D, Z, contract, parent, raw, lock_raw, source = source_inputs(args.source_lock_sha256)
    need(os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "fixed repository and source branch")
    limit = 512 << 20
    need(all(v == resource.RLIM_INFINITY or v >= limit for v in resource.getrlimit(resource.RLIMIT_AS)),
         "never raise an existing memory restriction")
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / ("hia-tensor3908-receipt-zip-window-" + str(args.window))
         and cache == temp / ("hia-tensor3908-receipt-zip-cache-" + str(args.window)),
         "separate exact output and cache for this fixed window")
    if args.phase == "export":
        need(output.is_dir() and not output.is_symlink(), "a completed window preparation exists")
        report = D.parse_json(R.stable(output / "window.json")[0])
        need(report["status"] == "PASS_FIXED_ORIGINAL_ZIP_WINDOW_READY_FOR_ORIGINAL_BOUNDED_EXPORT"
             and report["window"] == args.window and report["whole_ZIP"] == contract["zip"]
             and report["source_contract"] == identity(raw["contract.json"])
             and report["original_run"] == contract["original"],
             "only the exact completed source-owned window may export")
        for part in report["complete_this_window_parts"]:
            R.stable(output / part["stored_path"], part["raw_identity"], contract["raw_part_bytes"])
        try:
            return R.export_complete(D, contract, output)
        except BaseException as error:
            R.save(output / "new-window-export-failure.json", dict(type=type(error).__name__,
                message=str(error), complete_traceback=traceback.format_exc(),
                original_failure_reclassified=False, original_global_limit_unchanged=True))
            raise
    need(not output.exists() and not cache.exists(), "one fresh original fixed-window reception")
    output.mkdir()
    cache.mkdir()
    try:
        return receive(R, D, Z, contract, parent, raw, lock_raw, source, output, cache, args.window)
    except BaseException as error:
        R.save(output / "new-window-receive-failure.json", dict(type=type(error).__name__,
            message=str(error), complete_traceback=traceback.format_exc(),
            original_failure_reclassified=False, native_reexecuted=False, public_tensor_qualified=False))
        raise

if __name__ == "__main__":
    main()
