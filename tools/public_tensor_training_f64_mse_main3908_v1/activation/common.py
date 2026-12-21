#!/usr/bin/env python3
"""Exact run-bound SOURCE admission utilities; no compiler, native or Torch execution."""
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXPORTER = ROOT / "tools/public_tensor_training_f64_mse_main3908_v1/receipts/export.py"
_exporter_raw = EXPORTER.read_bytes()
if hashlib.sha256(_exporter_raw).hexdigest() != "b93030e0bdf01d437070d78e2f9b400c16ec911756dc50a211468a45e90b49ca":
    raise ValueError("complete exact SOURCE receipt v2 transport")
E = types.ModuleType("training3991_mse_exact_source_transport")
E.__file__ = str(EXPORTER)
exec(compile(_exporter_raw, str(EXPORTER), "exec", dont_inherit=True, optimize=0), E.__dict__)
need, encode, decode, identity = E.need, E.encode, E.decode, E.identity
API_BASE = E.API_BASE
MAX_HTTP_BYTES = E.MAX_HTTP_BYTES
ReceiptError = E.ReceiptError
KIND = "training3991msejoint"
WORKFLOW = ".github/workflows/hia-public-training3991-mse-native.yml"
RECEIPT_JOB = "Preserve complete SOURCE reports as immutable blobs"
ADMISSION_JOB = "Admit complete unified3991 MSE SOURCE from this run"
SOURCE_STEPS = [
    "Check out the complete unified3991 MSE SOURCE and exact inherited dependencies",
    "Execute full unified3991 MSE SOURCE and explicit NON_NATIVE interface controls",
    "Preserve all complete SOURCE reports including failures",
]
SOURCE = {"bytes":13219091,"sha256":"af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
ALTERNATE_FIELDS = ("device", "inode", "mode", "size", "mtime_ns", "ctime_ns", "links")


def equal(left, right):
    return encode(left) == encode(right)


def pair(pin):
    return {"bytes": pin["bytes"], "sha256": pin["sha256"]}


def pin(value, maximum=E.MAX_BLOB_BYTES):
    need(type(value) is dict and type(value.get("bytes")) is int
         and 0 <= value["bytes"] <= maximum
         and type(value.get("sha256")) is str and re.fullmatch(r"[0-9a-f]{64}", value["sha256"])
         and type(value.get("blob_sha")) is str and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]),
         "COMPLETE_BOUNDED_PIN")
    return {key: value[key] for key in ("bytes", "sha256", "blob_sha")}


def isolated():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "EXACT_ISOLATED_CPYTHON312")


def source_file(row, root=ROOT):
    E.canonical_relative(row["path"])
    raw, physical = E.read_regular(root, row["path"])
    need(identity(raw) == pin(row, E.MAX_FILE_BYTES), "COMPLETE_FIXED_SOURCE_BYTES")
    return raw


def module(row, name):
    raw = source_file(row)
    path = ROOT / row["path"]
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(source_file(row) == raw, "BOUND_MODULE_UNCHANGED")
    return result


def contract(expected):
    isolated()
    need(type(expected) is str and re.fullmatch(r"[0-9a-f]{64}", expected),
         "ACTIVATION_CONTRACT_ARGUMENT")
    raw, unused = E.read_regular(HERE, "contract.json")
    need(identity(raw)["sha256"] == expected, "EXACT_ACTIVATION_CONTRACT")
    spec = decode(raw)
    need(spec["schema"] == "heptatorch.training-unified.same-run-activation-contract.v1"
         and spec["repository"] == E.REPOSITORY and spec["ref"] == E.REF
         and spec["workflow"] == WORKFLOW and spec["source_kind"] == KIND
         and spec["source"] == SOURCE and spec["native_image"] is None
         and spec["native_qualification_granted"] is False
         and spec["activation_changes"] == ["native_execution_enabled", "actual_source_qualification", "status"]
         and spec["original_source_steps"] == 3 and spec["original_source_minutes"] == 15
         and spec["original_native_steps"] == 42 and spec["original_native_minutes"] == 360,
         "EXACT_SOURCE_ONLY_AUTOMATIC_ACTIVATION_SCOPE")
    need(spec["source_receipt_logical_file_policy"] == E.REPORT_FILE_POLICY
         and spec["immutable_limits"]["file_bytes"] == E.MAX_FILE_BYTES
         and spec["immutable_limits"]["source_report_file_bytes"] == E.MAX_REPORT_BYTES
         and spec["immutable_limits"]["source_tree_bytes"] == E.MAX_TREE_BYTES,
         "EXPLICIT_SOURCE_REPORT_BUDGET_WITH_ORIGINAL_TREE_LIMIT")
    need(spec.get("consume_source_input") == {
        "mode": "explicit-same-run-source-artifact",
        "required_argument": "--original-source", "complete_artifact_files": 75,
        "exact_same_run_artifact_download": True, "source_data_blob_reads": 0,
        "REST_failure_fallback": False, "full_manifest_comparison_required": True,
        "final_physical_recheck_required": True},
        "EXPLICIT_QUALIFIED_ORIGINAL_SOURCE_ARTIFACT_INPUT")
    for row in list(spec["local_inputs"].values()) + list(spec["dependencies"].values()):
        source_file(row)
    spec["self_identity"] = identity(raw)
    return spec


def context(environment, phase):
    ctx = E.context(KIND, environment)
    need(ctx["source_job_result"] == "success", "SOURCE_JOB_MUST_SUCCEED")
    need(phase in ("admit", "consume")
         and environment.get("GITHUB_JOB") == ("source_admission" if phase == "admit" else "native"),
         "EXACT_ACTIVATION_JOB")
    need(environment.get("HEPTA_RECEIPT_JOB_RESULT") == "success", "WHOLE_RECEIPT_JOB_MUST_SUCCEED")
    if phase == "consume":
        need(environment.get("HEPTA_ADMISSION_JOB_RESULT") == "success",
             "COMPLETE_ADMISSION_JOB_MUST_SUCCEED")
    return ctx


def context_pin(environment, prefix):
    value = {"blob_sha": environment.get(prefix + "_BLOB", ""),
             "sha256": environment.get(prefix + "_SHA256", "")}
    size = environment.get(prefix + "_BYTES", "")
    need(re.fullmatch(r"0|[1-9][0-9]{0,8}", size) is not None, "OUTPUT_PIN_SIZE")
    value["bytes"] = int(size)
    return pin(value)


class RunGit(E.Github):
    """The original bounded immutable IO, extended only to this exact run and attempt."""
    def __init__(self, token, record, ctx, *, read_only):
        super().__init__(token, record)
        self.read_only = read_only
        self.metadata_paths = {
            API_BASE + "/actions/artifacts/" + str(ctx["artifact_id"]),
            API_BASE + "/actions/runs/" + str(ctx["run_id"]),
            API_BASE + "/actions/runs/" + str(ctx["run_id"]) + "/attempts/"
                + str(ctx["run_attempt"]) + "/jobs?per_page=100",
        }
        self.last_complete_response = None

    def _exchange(self, method, path, body):
        status, raw = super()._exchange(method, path, body)
        self.last_complete_response = {"method": method, "path": path, "status": status, "raw": raw}
        return status, raw

    def request(self, method, path, value=None):
        need(not self.halted, "PRIOR_IO_FAILURE_NO_RETRY")
        blob_collection = API_BASE + "/git/blobs"
        allowed = ((method == "POST" and not self.read_only and path == blob_collection)
                   or (method == "GET" and value is None and (path in self.metadata_paths
                       or re.fullmatch(re.escape(blob_collection) + r"/[0-9a-f]{40}", path) is not None)))
        need(allowed, "FIXED_IMMUTABLE_API_ROUTE")
        body = None if value is None else encode(value)
        sequence = self.sequence
        self.sequence += 1
        intent = {"phase": "request", "request": sequence, "method": method,
                  "path": path, "body_identity": None if body is None else identity(body),
                  "authorization_captured": False, "automatic_retry": False,
                  "outcome": "PENDING_BEFORE_HTTP_DISPATCH"}
        self.last_outcome = intent
        try:
            self.record(intent)
        except BaseException as error:
            self.halted = True
            self.primary_failure = {"phase": "intent_capture_failure", "request": sequence,
                "actual_HTTP_called": False, "error_type": type(error).__name__,
                "original_message_exported": False, "automatic_retry": False}
            self.last_outcome = self.primary_failure
            raise ReceiptError("INTENT_CAPTURE_FAILED_NO_HTTP_CALL") from None
        self.last_transport = None
        try:
            status, raw = self._exchange(method, path, body)
            need(type(status) is int and 100 <= status <= 599
                 and type(raw) is bytes and len(raw) <= MAX_HTTP_BYTES,
                 "BOUNDED_HTTP_RESPONSE")
        except BaseException as error:
            self.halted = True
            wire_return = bool(self.last_transport and self.last_transport.get("whole_body_received"))
            original = {"phase": "throw", "request": sequence,
                        "outcome": "RETURN_RECEIVED_LOCAL_FAILURE" if wire_return else "UNKNOWN",
                        "transport": self.last_transport, "error_type": type(error).__name__,
                        "known_error_code": str(error) if isinstance(error, ReceiptError) else None,
                        "original_message_exported": isinstance(error, ReceiptError),
                        "automatic_retry": False}
            self.primary_failure = original
            self.last_outcome = original
            try:
                self.record(original)
            except BaseException as secondary:
                self.secondary_failures.append({"phase": "primary_failure_journal",
                    "error_type": type(secondary).__name__, "original_message_exported": False})
            raise ReceiptError("REMOTE_EXCHANGE_FAILED_STOP_NO_RETRY") from None
        original = {"phase": "return", "request": sequence, "status": status,
                    "complete_response_identity": identity(raw), "transport": self.last_transport,
                    "response_body_in_journal": False, "automatic_retry": False}
        self.last_outcome = original
        try:
            self.record(original)
        except BaseException as error:
            self.halted = True
            self.primary_failure = {"phase": "return_capture_failure", "request": sequence,
                "complete_sanitized_original_return": original, "error_type": type(error).__name__,
                "original_message_exported": False, "automatic_retry": False}
            raise ReceiptError("RETURN_CAPTURE_FAILED_STOP_NO_RETRY") from None
        return status, raw


def get_json(git, path, output, name):
    need(path in git.metadata_paths, "ONLY_FIXED_RUN_METADATA")
    status, raw = git.request("GET", path)
    need(status == 200, "OFFICIAL_METADATA_HTTP_STATUS")
    value = decode(raw)
    E.write_new(output / name, raw)
    return value, {"path": path, "complete_response": identity(raw),
                   "complete_response_utf8": raw.decode("utf-8", errors="strict"),
                   "complete_metadata": value, "local_complete_response": name}


def completed_job(job, required_names=()):
    need(type(job) is dict and type(job.get("id")) is int and job["id"] > 0
         and job.get("status") == "completed" and job.get("conclusion") == "success"
         and type(job.get("started_at")) is str and type(job.get("completed_at")) is str,
         "COMPLETE_SUCCESSFUL_JOB")
    steps = job.get("steps")
    need(type(steps) is list and steps and all(type(row) is dict
         and type(row.get("number")) is int and row["number"] > 0
         and type(row.get("name")) is str and row.get("status") == "completed"
         and row.get("conclusion") == "success" for row in steps),
         "ALL_OFFICIAL_STEPS_COMPLETED_SUCCESSFULLY")
    need([row["number"] for row in steps] == sorted({row["number"] for row in steps}),
         "UNIQUE_ORDERED_OFFICIAL_STEP_NUMBERS")
    positions = []
    for name in required_names:
        found = [i for i, row in enumerate(steps) if row["name"] == name]
        need(len(found) == 1, "EXACT_REQUIRED_SOURCE_STEP")
        positions.append(found[0])
    need(positions == sorted(positions), "ORIGINAL_SOURCE_STEP_ORDER")
    return {"id": job["id"], "name": job["name"], "complete_steps": steps,
            "status": job["status"], "conclusion": job["conclusion"]}


def validate_official(ctx, phase, run, jobs, artifact):
    need(type(run) is dict and type(run.get("id")) is int and run["id"] == ctx["run_id"]
         and type(run.get("run_attempt")) is int and run["run_attempt"] == ctx["run_attempt"]
         and run.get("head_sha") == ctx["commit"]
         and run.get("head_branch") == E.REF.removeprefix("refs/heads/")
         and run.get("path") == WORKFLOW
         and run.get("event") in ("push", "workflow_dispatch")
         and run.get("repository", {}).get("full_name") == E.REPOSITORY
         and run.get("head_repository", {}).get("full_name") == E.REPOSITORY
         and run.get("status") in ("in_progress", "completed"),
         "EXACT_OFFICIAL_RUN_ATTEMPT_HEAD_WORKFLOW")
    rows = jobs.get("jobs") if type(jobs) is dict else None
    need(type(rows) is list and type(jobs.get("total_count")) is int
         and jobs["total_count"] == len(rows) and 3 <= len(rows) <= 4,
         "COMPLETE_SINGLE_PAGE_FIXED_JOB_POPULATION")
    allowed = {"source", RECEIPT_JOB, ADMISSION_JOB, "native"}
    by_name = {}
    ids = set()
    for row in rows:
        need(type(row) is dict and row.get("name") in allowed
             and row["name"] not in by_name and type(row.get("id")) is int and row["id"] > 0
             and row["id"] not in ids and row.get("run_id") == ctx["run_id"]
             and row.get("run_attempt") == ctx["run_attempt"] and row.get("head_sha") == ctx["commit"],
             "EXACT_UNIQUE_SAME_ATTEMPT_JOBS")
        by_name[row["name"]] = row
        ids.add(row["id"])
    need("source" in by_name and RECEIPT_JOB in by_name and ADMISSION_JOB in by_name,
         "ALL_REQUIRED_DEPENDENCY_JOBS")
    checked = [completed_job(by_name["source"], SOURCE_STEPS),
               completed_job(by_name[RECEIPT_JOB])]
    if phase == "consume":
        checked.append(completed_job(by_name[ADMISSION_JOB]))
        need("native" in by_name and by_name["native"].get("status") == "in_progress",
             "THIS_NATIVE_JOB_IS_CURRENT")
    else:
        need(by_name[ADMISSION_JOB].get("status") == "in_progress",
             "THIS_ADMISSION_JOB_IS_CURRENT")
        if "native" in by_name:
            need(by_name["native"].get("status") in ("queued", "waiting", "pending"),
                 "NATIVE_HAS_NOT_RUN_BEFORE_ADMISSION")
    need(type(artifact) is dict and type(artifact.get("id")) is int
         and artifact["id"] == ctx["artifact_id"] and artifact.get("name") == ctx["artifact_name"]
         and artifact.get("expired") is False
         and artifact.get("digest") == "sha256:" + ctx["artifact_digest"],
         "EXACT_COMPLETE_SOURCE_ARTIFACT_METADATA")
    origin = artifact.get("workflow_run", {})
    need(origin.get("id") == ctx["run_id"] and origin.get("head_sha") == ctx["commit"]
         and origin.get("head_branch") == E.REF.removeprefix("refs/heads/"),
         "EXACT_ARTIFACT_ORIGIN")
    return {"complete_dependency_jobs": checked, "official_run": identity(encode(run)),
            "official_jobs": identity(encode(jobs)), "official_artifact": identity(encode(artifact)),
            "phase": phase, "native_qualification_granted": False}


def official(git, ctx, phase, output):
    run, run_receipt = get_json(git, API_BASE + "/actions/runs/" + str(ctx["run_id"]),
                                output, "official-run.json")
    jobs, job_receipt = get_json(git, API_BASE + "/actions/runs/" + str(ctx["run_id"])
        + "/attempts/" + str(ctx["run_attempt"]) + "/jobs?per_page=100", output, "official-jobs.json")
    artifact, artifact_receipt = get_json(git, API_BASE + "/actions/artifacts/"
        + str(ctx["artifact_id"]), output, "official-artifact.json")
    checked = validate_official(ctx, phase, run, jobs, artifact)
    return {"complete_raw_response_receipts": [run_receipt, job_receipt, artifact_receipt],
            "semantic_validation": checked}


def read_blob(git, expected):
    expected = pin(expected)
    status, raw = git.request("GET", API_BASE + "/git/blobs/" + expected["blob_sha"])
    need(status == 200, "REQUIRED_IMMUTABLE_BLOB_MISSING_STOP")
    value = decode(raw)
    need(type(value) is dict and value.get("sha") == expected["blob_sha"]
         and type(value.get("size")) is int and value["size"] == expected["bytes"]
         and value.get("encoding") == "base64" and type(value.get("content")) is str,
         "WHOLE_BLOB_METADATA")
    text = value["content"].replace("\n", "")
    try:
        body = base64.b64decode(text, validate=True)
    except (ValueError, TypeError):
        raise ReceiptError("WHOLE_BLOB_BASE64") from None
    need(base64.b64encode(body).decode("ascii") == text and identity(body) == expected,
         "WHOLE_IMMUTABLE_BLOB_BYTES")
    return body


def read_receipt(git, expected, ctx):
    raw = read_blob(git, expected)
    index = decode(raw)
    need(index["schema"] == "heptatorch.ci.complete-source-receipt-index.v1"
         and equal(index["context"], ctx) and index["qualification_granted"] is False
         and index["source_job_result"] == "success"
         and type(index["files"]) is int and 0 < index["files"] <= E.MAX_FILES
         and type(index["source_bytes"]) is int and 0 < index["source_bytes"] <= E.MAX_TREE_BYTES,
         "COMPLETE_SUCCESSFUL_SOURCE_RECEIPT_INDEX")
    pieces = index["complete_manifest_parts"]
    need(type(pieces) is list and 1 <= len(pieces) <= 25
         and index["manifest_storage"] == ("whole" if len(pieces) == 1 else "bounded-ASCII-parts"),
         "BOUNDED_MANIFEST_PARTS")
    offset, data = 0, []
    for ordinal, row in enumerate(pieces):
        piece = read_blob(git, row)
        need(row["ordinal"] == ordinal and row["byte_offset"] == offset
             and row["byte_end"] == offset + len(piece) and len(piece) > 0,
             "CONTIGUOUS_COMPLETE_MANIFEST")
        piece.decode("ascii", errors="strict")
        data.append(piece); offset += len(piece)
        need(offset <= E.MAX_FILE_BYTES, "WHOLE_MANIFEST_LIMIT")
    complete = b"".join(data)
    need(identity(complete) == pin(index["manifest"], E.MAX_FILE_BYTES), "WHOLE_MANIFEST_IDENTITY")
    manifest = decode(complete)
    need(manifest["schema"] == "heptatorch.ci.complete-source-receipt-manifest.v1"
         and manifest["status"] == "COMPLETE_SOURCE_OUTPUT_TRANSPORT_ONLY"
         and equal(manifest["context"], ctx) and manifest["files"] == index["files"]
         and manifest["bytes"] == index["source_bytes"]
         and manifest["all_source_bytes_rechecked"] is True
         and manifest["source_report_status_interpreted"] is False
         and manifest["actual_CPython_SOURCE_qualification_granted"] is False
         and manifest["native_qualification_granted"] is False
         and manifest["compiler_or_native_or_Torch_executed_by_exporter"] is False,
         "FULL_RECEIPT_REMAINS_TRANSPORT_ONLY")
    need(manifest.get("large_report_policy") == E.REPORT_FILE_POLICY
         and equal(manifest["limits"], {
             "file_bytes": E.MAX_REPORT_BYTES, "tree_bytes": E.MAX_TREE_BYTES,
             "files": E.MAX_FILES, "directories": E.MAX_DIRS,
             "physical_blob_bytes": E.MAX_BLOB_BYTES, "source_chunk_bytes": E.CHUNK_BYTES,
             "http_response_bytes": E.MAX_HTTP_BYTES}), "EXACT_BOUNDED_REPORT_TRANSPORT_POLICY")
    artifact = manifest["original_artifact_metadata"]
    artifact_raw = artifact["complete_response_utf8"].encode("utf-8")
    need(identity(artifact_raw) == pin(artifact["complete_response_identity"], E.MAX_HTTP_BYTES)
         and equal(decode(artifact_raw), artifact["complete_metadata"]), "ORIGINAL_ARTIFACT_RAW_BYTES")
    need(artifact["complete_metadata"].get("id") == ctx["artifact_id"]
         and artifact["complete_metadata"].get("name") == ctx["artifact_name"]
         and artifact["complete_metadata"].get("digest") == "sha256:" + ctx["artifact_digest"]
         and artifact["complete_metadata"].get("expired") is False
         and artifact["complete_metadata"].get("workflow_run", {}).get("id") == ctx["run_id"]
         and artifact["complete_metadata"].get("workflow_run", {}).get("head_sha") == ctx["commit"],
         "TRANSPORT_ARTIFACT_BOUND_TO_THIS_SOURCE")
    files = manifest["complete_files"]
    need(type(files) is list and len(files) == index["files"]
         and [row["path"] for row in files] == sorted({row["path"] for row in files}),
         "ALL_ORDERED_UNIQUE_SOURCE_FILES")
    total, blobs = 0, set()
    for row in files:
        E.canonical_relative(row["path"])
        original = pin(row["original_file"], E.MAX_REPORT_BYTES)
        validate_physical(row["transport_snapshot_physical"], original["bytes"], alternate=True)
        total += original["bytes"]
        need(total <= E.MAX_TREE_BYTES, "WHOLE_SOURCE_TREE_LIMIT")
        offset = 0
        expected_count = max(1, (original["bytes"] + E.CHUNK_BYTES - 1) // E.CHUNK_BYTES)
        need(type(row["complete_parts"]) is list and len(row["complete_parts"]) == expected_count,
             "ALL_SOURCE_FILE_PARTS")
        for number, part in enumerate(row["complete_parts"]):
            stored = pin(part["stored_blob"])
            count = min(E.CHUNK_BYTES, original["bytes"] - offset)
            need(part["ordinal"] == number and part["byte_offset"] == offset
                 and part["source_bytes"] == count and part["byte_end"] == offset + count
                 and part["stored_encoding"] == "canonical-base64-as-UTF8"
                 and stored["bytes"] == 4 * ((count + 2) // 3), "EXACT_BASE64_PART_BOUNDARIES")
            offset += count; blobs.add(stored["blob_sha"])
        need(offset == original["bytes"], "WHOLE_SOURCE_FILE_EXTENT")
    need(total == index["source_bytes"] and len(blobs) == manifest["unique_data_blobs"],
         "COMPLETE_SOURCE_RECEIPT_CENSUS")
    return index, manifest


def validate_physical(value, length, *, alternate=False):
    keys = ALTERNATE_FIELDS if alternate else FIELDS
    need(type(value) is dict and set(value) == set(keys)
         and all(type(value[key]) is int for key in keys), "COMPLETE_SEVEN_PHYSICAL_INTEGERS")
    mode, size, links = (("mode", "size", "links") if alternate else ("st_mode", "st_size", "st_nlink"))
    need(stat.S_ISREG(value[mode]) and value[size] == length and value[links] >= 1,
         "ORIGINAL_PHYSICAL_REGULAR_FILE")


def original_artifact_snapshot(path, manifest, manifest_pin, ctx, isolated_from):
    """Bind the explicit original artifact to every qualified source byte and part."""
    need(type(manifest) is dict and equal(manifest.get("context"), ctx)
         and type(manifest.get("files")) is int and manifest["files"] == 75,
         "ORIGINAL_ARTIFACT_EXACT_CONTEXT_AND75_FILES")
    root = E.directory_root(path)
    for other in isolated_from:
        other = E.directory_root(other)
        need(root != other and root not in other.parents and other not in root.parents,
             "ORIGINAL_ARTIFACT_SEPARATE_FROM_FRESH_SOURCE_AND_OUTPUT")
    snap = E.snapshot(root, report_mode=True)
    complete = compare_snapshot(snap, manifest)
    need(complete["files"] == 75, "ALL75_QUALIFIED_ORIGINAL_ARTIFACT_FILES")
    proof = {
        "schema": "heptatorch.training3991-mse.original-source-artifact-input.v1",
        "mode": "explicit-same-run-source-artifact",
        "context": ctx,
        "qualified_transport_manifest": pin(manifest_pin, E.MAX_FILE_BYTES),
        "complete_snapshot_comparison": complete,
        "complete_current_snapshot": {
            "root": str(root), "directories": snap["directories"],
            "files": [{"path": name, "original_file": identity(snap["data"][name]),
                       "current_physical": snap["physical"][name]} for name in snap["names"]]},
        "every_original_file_and_canonical_part_identity_checked": True,
        "source_data_blob_reads": 0, "REST_failure_fallback": False,
        "artifact_archive_bytes_independently_hashed": False,
        "native_qualification_granted": False, "refs_written": False}
    return snap, proof


def compare_snapshot(snap, manifest):
    files, objects = E.source_plan(snap)
    need([row["path"] for row in files] == [row["path"] for row in manifest["complete_files"]],
         "ENTIRE_DOWNLOADED_SOURCE_ROSTER_EQUALS_RECEIPT")
    for actual, saved in zip(files, manifest["complete_files"]):
        need(equal({key:value for key,value in actual.items() if key != "transport_snapshot_physical"},
                   {key:value for key,value in saved.items() if key != "transport_snapshot_physical"}),
             "ALL_ORIGINAL_SOURCE_AND_CANONICAL_PART_IDENTITIES")
    need(snap["bytes"] == manifest["bytes"], "ENTIRE_DOWNLOADED_SOURCE_BYTES")
    E.recheck(snap)
    return {"files": len(files), "bytes": snap["bytes"], "complete_content_binding": True,
            "physical_fields_are_separate_snapshot_receipts": True}


def restore_file(git, manifest, name):
    matches = [row for row in manifest["complete_files"] if row["path"] == name]
    need(len(matches) == 1, "EXACT_QUALIFIED_REPORT_FILE")
    row = matches[0]
    chunks = []
    for part in row["complete_parts"]:
        raw = read_blob(git, part["stored_blob"])
        try:
            value = base64.b64decode(raw, validate=True)
        except (ValueError, TypeError):
            raise ReceiptError("STORED_SOURCE_PART_BASE64") from None
        need(base64.b64encode(value) == raw and len(value) == part["source_bytes"],
             "LOSSLESS_SOURCE_PART_RESTORATION")
        chunks.append(value)
    whole = b"".join(chunks)
    need(identity(whole) == pin(row["original_file"], E.MAX_REPORT_BYTES),
         "RESTORED_WHOLE_ORIGINAL_SOURCE_REPORT")
    return whole


def prior_report_path(ctx):
    return ("tools/public_tensor_training_f64_mse_main3908_v1/activation/receipts/"
            + str(ctx["run_id"]) + "/" + str(ctx["run_attempt"]) + "/source-report.json")


def qualification(ctx, spec, source_report, public_report, index_pin, semantic, official_receipt):
    return {"schema": "heptatorch.f64-mse.actual-source-qualification.v1",
        "status": "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY",
        "publication": ctx["commit"], "source_publication": ctx["commit"],
        "publication_kind": "exact-workflow-source-commit-not-a-receipt-ref",
        "qualification_storage": "separate-complete-readback-immutable-Git-blob-no-ref-written",
        "source_definition_publication": spec["source_definition_publication"],
        "context": ctx, "candidate_source": SOURCE,
        "activation_contract": spec["self_identity"],
        "native_template": spec["dependencies"]["native_template"],
        "public_interface_contract": spec["dependencies"]["interface_contract"],
        "complete_source_report": dict(path=prior_report_path(ctx), **identity(source_report)),
        "source_report_artifact_path": "native/source-check/source-report.json",
        "complete_public_source_report": dict(path="public/source.json", **identity(public_report)),
        "complete_transport_index": pin(index_pin),
        "complete_semantic_evidence": pin(semantic),
        "complete_official_evidence": pin(official_receipt),
        "actual_CPython_SOURCE_qualified": True,
        "native_qualification_granted": False, "Module_qualification_granted": False,
        "Optimizer_qualification_granted": False, "image": None, "refs_written": False,
        "automatic_native_execution_permitted_only_after_consume": True}


def validate_qualification(value, ctx, spec):
    need(type(value) is dict and value.get("schema") == "heptatorch.f64-mse.actual-source-qualification.v1"
         and value.get("status") == "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY"
         and equal(value.get("context"), ctx) and value.get("candidate_source") == SOURCE
         and value.get("publication") == ctx["commit"] and value.get("source_publication") == ctx["commit"]
         and value.get("publication_kind") == "exact-workflow-source-commit-not-a-receipt-ref"
         and value.get("qualification_storage") == "separate-complete-readback-immutable-Git-blob-no-ref-written"
         and value.get("source_definition_publication") == spec["source_definition_publication"]
         and equal(value.get("activation_contract"), spec["self_identity"])
         and equal(value.get("native_template"), spec["dependencies"]["native_template"])
         and equal(value.get("public_interface_contract"), spec["dependencies"]["interface_contract"])
         and value.get("actual_CPython_SOURCE_qualified") is True
         and value.get("native_qualification_granted") is False
         and value.get("Module_qualification_granted") is False
         and value.get("Optimizer_qualification_granted") is False and value.get("image") is None
         and value.get("refs_written") is False
         and value.get("automatic_native_execution_permitted_only_after_consume") is True
         and value.get("complete_source_report", {}).get("path") == prior_report_path(ctx)
         and value.get("source_report_artifact_path") == "native/source-check/source-report.json"
         and value.get("complete_public_source_report", {}).get("path") == "public/source.json",
         "EXACT_SAME_RUN_SOURCE_QUALIFICATION")
    pin(value["complete_source_report"], E.MAX_REPORT_BYTES)
    pin(value["complete_public_source_report"], E.MAX_REPORT_BYTES)
    for key in ("complete_transport_index", "complete_semantic_evidence", "complete_official_evidence"):
        pin(value[key])


def active_contract(template, qualification_value):
    need(template["native_execution_enabled"] is False and template["actual_source_qualification"] is None
         and template["actual_native_image"] is None and template["native_qualification"] is None
         and template["candidate_source"] == SOURCE, "UNMODIFIED_SOURCE_NATIVE_TEMPLATE")
    active = dict(template, native_execution_enabled=True,
                  actual_source_qualification=qualification_value,
                  status="AUTOMATIC_SAME_RUN_SOURCE_ADMITTED_NEW_IMAGE_REQUIRED")
    allowed = ("native_execution_enabled", "actual_source_qualification", "status")
    need(set(active) == set(template)
         and equal({k:v for k,v in active.items() if k not in allowed},
                   {k:v for k,v in template.items() if k not in allowed}), "ONLY_THREE_ACTIVATION_FIELDS")
    inverse = dict(active)
    for key in allowed:
        inverse[key] = template[key]
    need(equal(inverse, template), "COMPLETE_ACTIVATION_INVERSE")
    return active
