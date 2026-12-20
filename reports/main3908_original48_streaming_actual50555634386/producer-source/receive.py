#!/usr/bin/env python3
"""Recover all fixed1071 originals in bounded arbitrary-byte windows without executing payloads."""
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
import resource
import signal

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("Main3908 fixed1071 streaming receiver: " + why)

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
    need(lock["schema"] == "heptatorch.main3908.original48.fixed1071-streaming-source-lock.v1", "fixed source-lock schema")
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


def source_snapshot(R, lock, raw):
    result = {}
    for name, value in raw.items():
        current, state = R.stable(HERE / name, lock["files"][name])
        need(current == value, "every complete receiver source and fixed metadata")
        result[name] = dict(identity=identity(current), physical=state)
    return result

def original_selection(D, S, T, contract, raw):
    manifest = D.parse_json(raw["original-complete-archive.json"])
    native = D.parse_json(raw["original-complete-export-plan.json"])
    selection = D.parse_json(raw["fixed-selection.json"])
    need(identity(raw["original-complete-archive.json"]) == contract["original_archive_manifest"]
         and identity(raw["original-complete-export-plan.json"]) == contract["original_native_export_plan"]
         and identity(raw["fixed-selection.json"]) == contract["fixed_selection"],
         "three complete independently fixed original selection inputs")
    rows = manifest["complete_files"]
    table = {r["path"]: r for r in rows}
    names = [r["path"] for r in selection["complete_ordered_originals"]]
    expected = {r["path"] for r in native["complete_files"]} | {
        r["path"] for r in rows if r["path"].startswith("applications/step16x2/")}
    need(len(rows) == len(table) == 4467 and len(native["complete_files"]) == 85
         and len(names) == len(set(names)) == len(expected) == 1071 and set(names) == expected
         and sum(r["identity"]["bytes"] for r in rows) == 784003268
         and sum(table[n]["identity"]["bytes"] for n in names) == 231463063,
         "whole4467 archive, all85 native originals and entire986 application subtree")
    need(selection["complete_fixed_oversized_originals"] == contract["complete_fixed_oversized_originals"]
         and selection["priority_case_files"] == 672 and selection["case_directories"] == 96
         and selection["complete_part_count"] == 1301
         and selection["original16MiB_global_file_predicate_passed"] is False
         and selection["original64MiB_global_selected_predicate_passed"] is False,
         "fixed case priority and original global refusals remain explicit")
    for frozen in selection["complete_ordered_originals"]:
        row = table[frozen["path"]]
        need(frozen["identity"] == row["identity"] and frozen["mode"] == row["mode"],
             "all fixed original complete identities and modes")
        T.original_allowed(S, selection, contract["original_archive_manifest"], row)
    return manifest, selection

def prepare(R, D, Z, A, S, T, contract, lock_raw, lock, raw, output, cache, handoff):
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only official Actions token")
    need(not output.exists() and not cache.exists() and not handoff.exists(), "fresh independent recovery directories")
    output.mkdir(parents=True)
    cache.mkdir()
    proof = output / "proof"
    proof.mkdir()
    context = {key: os.environ.get(key) for key in (
        "GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
        "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")}
    S.write_json(proof / "workflow-context.json", context)
    source_before = source_snapshot(R, lock, raw)
    S.write_json(proof / "source-before.json", dict(complete_source_lock=identity(lock_raw),
                                                  complete_sources=source_before))
    manifest, selection = original_selection(D, S, T, contract, raw)
    before = official(R, D, contract, token, proof, "before")
    zip_path = cache / "original.zip"
    downloaded = D.download(contract, token, zip_path)
    S.write_json(proof / "download.json", dict(complete_original_ZIP=downloaded,
        original_artifact=contract["artifact_id"], native_reexecuted=False))
    members = cache / "complete-ZIP-members"
    whole_zip = S.complete_zip(Z, zip_path, contract["zip"], contract["ZIP_members"],
        contract["complete_fixed_ZIP_members"], contract["limits"]["maximum_expanded_ZIP_total_bytes"], members)
    S.write_json(proof / "complete-ZIP-readback.json", whole_zip)
    for name in contract["metadata_members"]:
        fixed_name = "original-" + name.replace("/", "__")
        value, _ = S.read_small(members / name, contract["complete_fixed_ZIP_members"][name],
                                contract["metadata_members"][name])
        need(value == raw[fixed_name], "every entire original metadata member equals previously received immutable source")
    need(manifest["archive"] == contract["original_gzip"], "original manifest gzip identity")
    selected = cache / "selected-originals"
    tar = S.complete_tar(A, manifest, 4467, members / "complete-evidence.tar.gz",
        contract["original_gzip"], sorted(r["path"] for r in selection["complete_ordered_originals"]),
        cache, selected)
    need(tar["whole_payloads_read"] == 4467 and tar["all_headers_and_PAX_bytes_equal"] is True
         and tar["all_payload_SHA256_equal"] is True and tar["complete_TAR_EOF"] is True
         and len(tar["selected_complete_originals"]) == 1071
         and sum(p["bytes"] for p in tar["selected_complete_originals"].values()) == 231463063,
         "all original TAR headers/modes/payloads/EOF and all1071 selected complete originals")
    S.write_json(proof / "complete-TAR-readback.json", tar, contract["limits"]["maximum_generated_proof_bytes"])
    del tar
    after = official(R, D, contract, token, proof, "after")
    need(before == after, "all original official metadata unchanged after complete byte recovery")
    source_after = source_snapshot(R, lock, raw)
    need(source_after == source_before, "all complete source identities and seven physical fields unchanged")
    S.write_json(proof / "source-after.json", dict(complete_source_lock=identity(lock_raw),
        complete_sources=source_after, complete_source_bytes_and_physical_unchanged=True))
    S.write_json(proof / "complete-original-byte-reception.json", dict(
        schema="heptatorch.main3908.original48.fixed1071-streaming-prepared-bytes.v1",
        status="PASS_ALL_FIXED1071_ORIGINAL_BYTES_REHASHED_ONLY",
        original=contract["original"], original_artifact=contract["artifact_id"],
        original_ZIP=contract["zip"], original_gzip=contract["original_gzip"],
        complete_manifest=contract["original_archive_manifest"], full_manifest_files=4467,
        full_original_payload_bytes=784003268, selected_complete_files=1071,
        selected_complete_original_bytes=231463063, case_files=672, case_bytes=58477200,
        complete_fixed_oversized_originals=contract["complete_fixed_oversized_originals"],
        original16MiB_global_predicate_passed=False, original64MiB_global_selected_predicate_passed=False,
        original_inline_global_failure_reclassified=False, archived_code_executed=False,
        native_reexecuted=False, Torch_reexecuted=False, source_or_image_qualification_transferred=False,
        full_native_or_application_qualification=False))
    plan, plan_pin, collection, collection_pin = T.prepare_windows(S, D, contract, selection,
                                                                  manifest, selected, proof, handoff)
    final_zip, _ = S.digest_file(zip_path, contract["zip"], contract["zip"]["bytes"],
                                whole_zip["complete_ZIP_physical"])
    need(source_snapshot(R, lock, raw) == source_before, "complete source custody after all window construction")
    result = dict(schema="heptatorch.main3908.original48.fixed1071-streaming-prepare-result.v1",
        status="PASS_COMPLETE_FIXED1071_ORIGINAL_BYTE_WINDOWS_PREPARED",
        complete_source_lock=identity(lock_raw), source_context=context,
        original=contract["original"], original_artifact_id=contract["artifact_id"],
        original_ZIP=final_zip, original_manifest=contract["original_archive_manifest"],
        fixed_selection=contract["fixed_selection"], complete_data_plan=plan_pin,
        complete_window_collection=collection_pin, windows=collection["window_count"],
        original_files=1071, original_bytes=231463063, original_parts=1301,
        all96_case_files=672, all96_case_bytes=58477200,
        encoded_characters_before_delivery=sum(w["complete_EOF"]["complete_encoded_characters"]
                                               for w in collection["complete_windows"]),
        memory_profile=contract["limits"], actual_peak_memory_measured=False,
        no231MB_selected_memory_aggregate=True, original16MiB_predicate_passed=False,
        original_inline_failure_reclassified=False, native_or_Torch_executed=False,
        archived_code_executed=False, full_native_or_application_qualification=False)
    result_pin, _ = S.write_json(output / "prepare-result.json", result)
    S.write_json(handoff / "prepare-result.json", result)
    handoff_rows = []
    total = 0
    for path in sorted((p for p in handoff.rglob("*") if p.is_file()), key=lambda p: p.relative_to(handoff).as_posix()):
        pin, _ = S.digest_file(path, maximum=contract["limits"]["maximum_plan_bytes"])
        total += pin["bytes"]
        handoff_rows.append(dict(path=path.relative_to(handoff).as_posix(), identity=pin))
    need(not any(p.is_symlink() for p in handoff.rglob("*"))
         and len(handoff_rows) <= contract["limits"]["maximum_handoff_files"]
         and total <= contract["limits"]["maximum_handoff_bytes"], "complete bounded immutable handoff population")
    handoff_manifest = dict(schema="heptatorch.main3908.original48.complete-streaming-handoff.v1",
        source_context=context, complete_source_lock=identity(lock_raw), fixed_selection=contract["fixed_selection"],
        whole_data_plan=plan_pin, whole_collection=collection_pin, complete_prepare_result=result_pin,
        complete_files=handoff_rows, complete_file_count=len(handoff_rows), complete_file_bytes=total,
        original_artifact_id=contract["artifact_id"], original_ZIP=contract["zip"],
        native_or_application_qualification=False)
    handoff_pin, _ = S.write_json(handoff / "complete-handoff-manifest.json", handoff_manifest,
                                 contract["limits"]["maximum_plan_bytes"])
    need(total + handoff_pin["bytes"] <= contract["limits"]["maximum_handoff_bytes"]
         and len(handoff_rows) + 1 <= contract["limits"]["maximum_handoff_files"],
         "whole handoff budget includes its complete final manifest")
    values = dict(matrix=json.dumps(dict(include=[dict(window=n) for n in range(collection["window_count"])]),
                                   sort_keys=True, separators=(",", ":")),
                  plan_sha=plan_pin["sha256"], collection_sha=collection_pin["sha256"],
                  handoff_sha=handoff_pin["sha256"], window_count=str(collection["window_count"]))
    need(all("\n" not in v and "\r" not in v for v in values.values()), "single-line exact Actions outputs")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8", newline="\n") as sink:
        for key, value in values.items():
            sink.write(key + "=" + value + "\n")
        sink.flush()
        os.fsync(sink.fileno())
    print(json.dumps(dict(status=result["status"], files=1071, bytes=231463063,
                          windows=result["windows"], actual_native_or_application_qualification=False),
                     sort_keys=True), flush=True)
    return result

def signal_stop(number, frame):
    raise InterruptedError("receiver cancelled by signal " + str(number))

def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "CPython3.12 -I -S -B with all assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("prepare", "export-prepare", "deliver", "export-window-failure"), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--handoff", type=Path, required=True)
    parser.add_argument("--window", type=int)
    parser.add_argument("--plan-sha256")
    parser.add_argument("--collection-sha256")
    parser.add_argument("--handoff-sha256")
    parser.add_argument("--handoff-artifact-id", type=int)
    parser.add_argument("--handoff-artifact-digest")
    args = parser.parse_args()
    lock_raw, lock, raw = inputs(args.source_lock_sha256)
    D = load_module("original_download.py", raw["original_download.py"])
    R = load_module("original_controller.py", raw["original_controller.py"])
    S = load_module("stream_archive.py", raw["stream_archive.py"])
    T = load_module("transport.py", raw["transport.py"])
    contract = D.parse_json(raw["contract.json"])
    need(contract["schema"] == "heptatorch.main3908.original48.fixed1071-bounded-streaming-receive.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "exact repository, branch and separate fixed1071 streaming profile")
    memory = contract["limits"]["maximum_process_address_space_bytes"]
    need(memory == 536870912, "fixed explicit512MiB process address-space bound")
    resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    signal.signal(signal.SIGTERM, signal_stop)
    signal.signal(signal.SIGINT, signal_stop)
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache, handoff = args.output.absolute(), args.cache.absolute(), args.handoff.absolute()
    suffix = "window-" + str(args.window).zfill(4) if args.phase in ("deliver", "export-window-failure") else "prepare"
    need(output == temp / "hia-main3908-original48-streaming-receive" / suffix
         and cache == temp / "hia-main3908-original48-streaming-cache"
         and handoff == temp / "hia-main3908-original48-streaming-handoff",
         "fixed separated output, disk cache and handoff directories")
    try:
        if args.phase == "prepare":
            Z = load_module("zip_directory.py", raw["zip_directory.py"])
            A = load_module("archive_reader.py", raw["archive_reader.py"])
            return prepare(R, D, Z, A, S, T, contract, lock_raw, lock, raw, output, cache, handoff)
        if args.phase == "export-prepare":
            paths = []
            if (output / "failure.json").is_file():
                paths = [("failure.json", output / "failure.json")]
            else:
                for name in ("complete-data-plan.json", "complete-window-collection.json",
                             "complete-handoff-manifest.json", "prepare-result.json"):
                    paths.append((name, handoff / name))
            return T.export_small_metadata(S, D, paths, "recovery/prepare")
        if args.phase == "export-window-failure":
            need(args.window is not None and 0 <= args.window < 64
                 and (output / "failure.json").is_file(), "one actual failed window, never duplicate success bodies")
            paths = [(p.relative_to(output).as_posix(), p) for p in sorted(output.rglob("*")) if p.is_file()]
            return T.export_small_metadata(S, D, paths, "recovery/window-" + str(args.window).zfill(4) + "/failure")
        need(args.window is not None and 0 <= args.window < 64 and all((
            args.plan_sha256, args.collection_sha256, args.handoff_sha256,
            args.handoff_artifact_id, args.handoff_artifact_digest)), "all exact prepared delivery inputs")
        M = load_module("delivery.py", raw["delivery.py"])
        return M.deliver(R, D, S, T, contract, lock_raw, lock, raw, source_snapshot,
                         args, output, handoff)
    except BaseException as error:
        output.mkdir(parents=True, exist_ok=True)
        failure = dict(status="FAIL_FIXED1071_STREAMING_RECOVERY",
            phase=args.phase, window=args.window, exception_type=type(error).__name__,
            exception=str(error), complete_traceback=traceback.format_exc(),
            original_failure_reclassified=False, native_reexecuted=False,
            archived_code_executed=False, complete_original_artifact_unchanged=True,
            actual_full_original_byte_reception_qualified=False)
        try:
            if not (output / "failure.json").exists():
                S.write_json(output / "failure.json", failure, 1048576)
        except BaseException as cleanup:
            error.add_note("Failure preservation also failed: " + type(cleanup).__name__ + ": " + str(cleanup))
        raise

if __name__ == "__main__":
    main()
