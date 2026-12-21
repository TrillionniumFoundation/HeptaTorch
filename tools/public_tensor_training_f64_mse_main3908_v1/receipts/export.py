#!/usr/bin/env python3
"""Export complete SOURCE artifacts as immutable Git blobs; grants no qualification."""
import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import ssl
import stat
import sys

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
REF = "refs/heads/hia/continuation-20261215"
API_HOST = "api.github.com"
API_BASE = "/repos/" + REPOSITORY
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TREE_BYTES = 256 * 1024 * 1024
MAX_REPORT_BYTES = MAX_TREE_BYTES
REPORT_FILE_POLICY = "training3963-original-files-within-existing-tree-budget-v1"
MAX_FILES = 2048
MAX_DIRS = 2048
CHUNK_BYTES = 491520
MAX_BLOB_BYTES = 675000
MAX_HTTP_BYTES = 1000000
KINDS = {
    "module3919": ("hia-main3908-module-state-source.yml", "module-state-complete-source"),
    "optimizer3924": ("hia-main3908-optimizer-state-source.yml", "optimizer3924-complete-source"),
    "optimizer3924joint": ("hia-public-optimizer3924-native.yml", "hia-optimizer3924-source"),
    "optimizer3924typedjoint": ("hia-public-optimizer3924-typed-native.yml", "hia-optimizer3924-typed-source"),
    "training3963joint": ("hia-public-training3963-native.yml", "hia-training3963-source"),
    "training3991msejoint": ("hia-public-training3991-mse-native.yml", "hia-training3991-mse-source"),
}


class ReceiptError(ValueError):
    """Only fixed nonsecret diagnostic codes cross the workflow log boundary."""


def need(value, code):
    if not value:
        raise ReceiptError(code)


def identity(raw):
    need(type(raw) is bytes, "IDENTITY_REQUIRES_BYTES")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def decode(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            need(key not in obj, "DUPLICATE_JSON_KEY")
            obj[key] = value
        return obj
    try:
        return json.loads(raw, object_pairs_hook=unique,
                          parse_constant=lambda unused: (_ for _ in ()).throw(
                              ReceiptError("NONFINITE_JSON")))
    except ReceiptError:
        raise
    except (ValueError, TypeError, UnicodeError):
        raise ReceiptError("INVALID_JSON") from None


def physical(info):
    return {"device": info.st_dev, "inode": info.st_ino, "mode": info.st_mode,
            "size": info.st_size, "mtime_ns": info.st_mtime_ns,
            "ctime_ns": info.st_ctime_ns, "links": info.st_nlink}


def canonical_relative(name):
    need(type(name) is str and name and len(name.encode("utf-8")) <= 1024,
         "RELATIVE_PATH_EXTENT")
    need("\\" not in name and not name.startswith("/")
         and all(ord(char) >= 32 and ord(char) != 127 for char in name)
         and all(part not in ("", ".", "..") for part in name.split("/")),
         "RELATIVE_PATH_COMPONENT")


def directory_root(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "CANONICAL_DIRECTORY")
    need(stat.S_ISDIR(path.lstat().st_mode), "REGULAR_DIRECTORY")
    return path


def inventory(root):
    files, directories = [], {}
    pending = [("", root)]
    while pending:
        relative, directory = pending.pop()
        before = directory.lstat()
        need(stat.S_ISDIR(before.st_mode) and not stat.S_ISLNK(before.st_mode),
             "DIRECTORY_LINK_REFUSED")
        directories[relative] = physical(before)
        need(len(directories) <= MAX_DIRS, "DIRECTORY_COUNT_LIMIT")
        with os.scandir(directory) as scan:
            entries = sorted(scan, key=lambda entry: entry.name)
        for entry in entries:
            name = (relative + "/" if relative else "") + entry.name
            canonical_relative(name)
            fact = entry.stat(follow_symlinks=False)
            need(not stat.S_ISLNK(fact.st_mode), "SOURCE_SYMLINK_REFUSED")
            if stat.S_ISDIR(fact.st_mode):
                pending.append((name, root / name))
            else:
                need(stat.S_ISREG(fact.st_mode) and fact.st_nlink == 1,
                     "SOURCE_REGULAR_SINGLE_LINK_REQUIRED")
                files.append(name)
                need(len(files) <= MAX_FILES, "FILE_COUNT_LIMIT")
        need(physical(directory.lstat()) == directories[relative],
             "DIRECTORY_CHANGED_DURING_INVENTORY")
    return sorted(files), directories


def read_regular(root, name, *, maximum_file_bytes=MAX_FILE_BYTES, remaining_tree_bytes=None):
    canonical_relative(name)
    need(type(maximum_file_bytes) is int
         and maximum_file_bytes in (MAX_FILE_BYTES, MAX_REPORT_BYTES),
         "EXACT_SOURCE_FILE_BUDGET")
    need(remaining_tree_bytes is None or (type(remaining_tree_bytes) is int
         and 0 <= remaining_tree_bytes <= MAX_TREE_BYTES), "EXACT_REMAINING_TREE_BUDGET")
    path = root / name
    for parent in path.parents:
        if parent == root:
            break
        need(not parent.is_symlink(), "SOURCE_PARENT_SYMLINK_REFUSED")
    descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "SOURCE_REGULAR_DESCRIPTOR_REQUIRED")
        need(0 <= before.st_size <= maximum_file_bytes, "WHOLE_FILE_LIMIT")
        need(remaining_tree_bytes is None or before.st_size <= remaining_tree_bytes,
             "WHOLE_SOURCE_TREE_LIMIT")
        amount = before.st_size + 1 if maximum_file_bytes == MAX_REPORT_BYTES else MAX_FILE_BYTES + 1
        raw = stream.read(amount)
        after = os.fstat(stream.fileno())
    current = path.lstat()
    need(physical(before) == physical(after) == physical(current)
         and len(raw) == before.st_size, "SOURCE_CHANGED_DURING_READ")
    return raw, physical(before)


def snapshot_file_bytes(value):
    if "report_mode" not in value and "maximum_file_bytes" not in value:
        return MAX_FILE_BYTES
    need(value.get("report_mode") is True
         and type(value.get("maximum_file_bytes")) is int
         and value["maximum_file_bytes"] == MAX_REPORT_BYTES, "EXACT_REPORT_SNAPSHOT_POLICY")
    return MAX_REPORT_BYTES


def snapshot(root, *, report_mode=False):
    need(type(report_mode) is bool, "SOURCE_REPORT_MODE_BOOLEAN")
    maximum = MAX_REPORT_BYTES if report_mode else MAX_FILE_BYTES
    root = directory_root(root)
    names, dirs = inventory(root)
    data, facts, total = {}, {}, 0
    for name in names:
        raw, fact = read_regular(root, name, maximum_file_bytes=maximum,
                                 remaining_tree_bytes=MAX_TREE_BYTES - total)
        total += len(raw)
        need(total <= MAX_TREE_BYTES, "WHOLE_SOURCE_TREE_LIMIT")
        data[name], facts[name] = raw, fact
    value = {"root": root, "names": names, "directories": dirs,
             "data": data, "physical": facts, "bytes": total}
    if report_mode:
        value.update(report_mode=True, maximum_file_bytes=maximum)
    recheck(value)
    return value


def recheck(value):
    maximum = snapshot_file_bytes(value)
    names, directories = inventory(value["root"])
    need(names == value["names"] and directories == value["directories"],
         "SOURCE_TREE_CHANGED")
    total = 0
    for name in names:
        raw, fact = read_regular(value["root"], name, maximum_file_bytes=maximum,
                                 remaining_tree_bytes=MAX_TREE_BYTES - total)
        total += len(raw)
        need(fact == value["physical"][name] and raw == value["data"][name],
             "WHOLE_SOURCE_FILE_CHANGED")
    need(total == value["bytes"], "WHOLE_SOURCE_TREE_BYTES_UNCHANGED")


def context(kind, environment):
    need(kind in KINDS, "SOURCE_KIND")
    workflow, artifact_prefix = KINDS[kind]
    need(environment.get("GITHUB_ACTIONS") == "true"
         and environment.get("GITHUB_REPOSITORY") == REPOSITORY
         and environment.get("GITHUB_REF") == REF
         and environment.get("GITHUB_SERVER_URL") == "https://github.com"
         and environment.get("GITHUB_API_URL") == "https://api.github.com"
         and environment.get("GITHUB_EVENT_NAME") in ("push", "workflow_dispatch"),
         "TRUSTED_WORKFLOW_CONTEXT")
    commit = environment.get("GITHUB_SHA", "")
    run = environment.get("GITHUB_RUN_ID", "")
    attempt = environment.get("GITHUB_RUN_ATTEMPT", "")
    artifact_id = environment.get("HEPTA_SOURCE_ARTIFACT_ID", "")
    digest = environment.get("HEPTA_SOURCE_ARTIFACT_DIGEST", "")
    need(re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "SOURCE_COMMIT")
    for value in (run, attempt, artifact_id):
        need(re.fullmatch(r"[1-9][0-9]{0,19}", value) is not None, "SOURCE_NUMERIC_CONTEXT")
    need(re.fullmatch(r"[0-9a-f]{64}", digest) is not None, "ARTIFACT_DIGEST")
    expected_url = ("https://github.com/" + REPOSITORY + "/actions/runs/" + run
                    + "/artifacts/" + artifact_id)
    need(environment.get("HEPTA_SOURCE_ARTIFACT_URL") == expected_url, "ARTIFACT_URL")
    workflow_ref = REPOSITORY + "/.github/workflows/" + workflow + "@" + REF
    need(environment.get("GITHUB_WORKFLOW_REF") == workflow_ref, "EXACT_SOURCE_WORKFLOW")
    outcome = environment.get("HEPTA_SOURCE_JOB_RESULT")
    need(outcome in ("success", "failure", "cancelled", "skipped"), "SOURCE_JOB_OUTCOME")
    return {"repository": REPOSITORY, "ref": REF, "commit": commit,
            "run_id": int(run), "run_attempt": int(attempt), "workflow_ref": workflow_ref,
            "source_kind": kind, "source_job_result": outcome, "artifact_id": int(artifact_id),
            "artifact_name": artifact_prefix + "-" + run + "-" + attempt,
            "artifact_digest": digest, "artifact_url": expected_url,
            "artifact_archive_bytes_independently_hashed_by_exporter": False}


class Journal:
    def __init__(self, path):
        self.stream = Path(path).open("xb")
        self.events = 0

    def append(self, value):
        row = dict(value, event_ordinal=self.events)
        raw = json.dumps(row, sort_keys=True, ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"
        self.stream.write(raw)
        self.stream.flush()
        os.fsync(self.stream.fileno())
        self.events += 1

    def close(self):
        self.stream.close()


class Github:
    """Fixed-host immutable blob IO plus one exact artifact metadata read."""
    def __init__(self, token, record):
        need(type(token) is str and 1 <= len(token) <= 512
             and all(33 <= ord(char) <= 126 for char in token), "TOKEN_FORMAT")
        self._token, self.record, self.sequence = token, record, 0
        self.halted = False
        self.last_outcome = None
        self.last_transport = None
        self.primary_failure = None
        self.secondary_failures = []

    def _exchange(self, method, path, body):
        conn = http.client.HTTPSConnection(API_HOST, timeout=30,
                                          context=ssl.create_default_context())
        primary = None
        self.last_transport = None
        try:
            conn.request(method, path, body=body, headers={
                "Accept": "application/vnd.github+json",
                "Authorization": "Bearer " + self._token,
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "HeptaTorch-Source-Receipt-v1",
                "Content-Type": "application/json",
            })
            response = conn.getresponse()
            lengths = response.headers.get_all("Content-Length", [])
            need(len(lengths) <= 1 and (not lengths or re.fullmatch(
                 r"0|[1-9][0-9]*", lengths[0]) is not None), "HTTP_CONTENT_LENGTH")
            declared = int(lengths[0]) if lengths else None
            need(declared is None or declared <= MAX_HTTP_BYTES, "HTTP_DECLARED_LIMIT")
            need(not (response.chunked and lengths), "HTTP_AMBIGUOUS_FRAMING")
            self.last_transport = {"status": response.status, "declared_bytes": declared,
                                   "complete_EOF": False, "whole_body_received": False}
            raw = response.read(MAX_HTTP_BYTES + 1)
            need(len(raw) <= MAX_HTTP_BYTES, "HTTP_RESPONSE_LIMIT")
            need(declared is None or len(raw) == declared, "HTTP_PREMATURE_EOF")
            tail = response.read(1)
            need(tail == b"" and response.isclosed() and response.length in (None, 0),
                 "HTTP_FINAL_EOF")
            self.last_transport.update(complete_EOF=True, whole_body_received=True,
                                       complete_response_identity=identity(raw))
            return response.status, raw
        except BaseException as error:
            primary = error
            raise
        finally:
            try:
                conn.close()
            except BaseException as error:
                self.secondary_failures.append({"phase": "HTTPS_connection_close",
                    "error_type": type(error).__name__, "original_message_exported": False})
                if primary is None:
                    raise ReceiptError("HTTP_CLEANUP_FAILED_AFTER_COMPLETE_RETURN") from None

    def request(self, method, path, value=None):
        need(not self.halted, "PRIOR_IO_FAILURE_NO_RETRY")
        blob_collection = API_BASE + "/git/blobs"
        allowed = ((method == "POST" and path == blob_collection)
                   or (method == "GET" and re.fullmatch(
                       re.escape(blob_collection) + r"/[0-9a-f]{40}", path) is not None)
                   or (method == "GET" and re.fullmatch(
                       re.escape(API_BASE) + r"/actions/artifacts/[1-9][0-9]{0,19}", path) is not None))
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

    def artifact(self, ctx):
        status, raw = self.request("GET", API_BASE + "/actions/artifacts/" + str(ctx["artifact_id"]))
        need(status == 200, "ARTIFACT_METADATA_HTTP_STATUS")
        item = decode(raw)
        need(type(item) is dict and item.get("id") == ctx["artifact_id"]
             and item.get("name") == ctx["artifact_name"] and item.get("expired") is False
             and item.get("digest") == "sha256:" + ctx["artifact_digest"],
             "EXACT_ARTIFACT_METADATA")
        origin = item.get("workflow_run")
        need(type(origin) is dict and origin.get("id") == ctx["run_id"]
             and origin.get("head_sha") == ctx["commit"]
             and origin.get("head_branch") == REF.removeprefix("refs/heads/"),
             "ARTIFACT_SOURCE_COMMIT_AND_RUN")
        return {"complete_response_utf8": raw.decode("utf-8", errors="strict"),
                "complete_response_identity": identity(raw), "complete_metadata": item}

    def _get(self, expected):
        status, body = self.request("GET", API_BASE + "/git/blobs/" + expected["blob_sha"])
        if status == 404:
            return False
        need(status == 200, "BLOB_GET_HTTP_STATUS")
        item = decode(body)
        need(type(item) is dict and item.get("sha") == expected["blob_sha"]
             and type(item.get("size")) is int and item["size"] == expected["bytes"]
             and item.get("encoding") == "base64" and type(item.get("content")) is str,
             "WHOLE_GIT_BLOB_RESPONSE")
        try:
            raw = base64.b64decode(item["content"].replace("\n", ""), validate=True)
        except (ValueError, TypeError):
            raise ReceiptError("GIT_BLOB_BASE64") from None
        need(identity(raw) == expected, "WHOLE_GIT_BLOB_READBACK")
        return True

    def ensure_blob(self, raw):
        need(type(raw) is bytes and len(raw) <= MAX_BLOB_BYTES, "BOUNDED_PHYSICAL_BLOB")
        try:
            text = raw.decode("utf-8", errors="strict")
        except UnicodeError:
            raise ReceiptError("PHYSICAL_BLOB_MUST_BE_UTF8") from None
        expected = identity(raw)
        if self._get(expected):
            return expected
        status, body = self.request("POST", API_BASE + "/git/blobs",
                                    {"encoding": "utf-8", "content": text})
        need(status == 201, "BLOB_CREATE_HTTP_STATUS_STOP_NO_RETRY")
        item = decode(body)
        need(type(item) is dict and item.get("sha") == expected["blob_sha"],
             "BLOB_CREATE_IDENTITY_STOP_NO_RETRY")
        need(self._get(expected), "CREATED_BLOB_READBACK_MISSING_STOP_NO_RETRY")
        return expected


def source_plan(snap):
    files, objects = [], {}
    for name in snap["names"]:
        raw = snap["data"][name]
        parts = []
        offsets = range(0, len(raw), CHUNK_BYTES) if raw else (0,)
        for number, offset in enumerate(offsets):
            chunk = raw[offset:offset + CHUNK_BYTES]
            encoded = base64.b64encode(chunk)
            pin = identity(encoded)
            need(len(encoded) <= MAX_BLOB_BYTES, "SOURCE_PIECE_LIMIT")
            prior = objects.setdefault(pin["blob_sha"], encoded)
            need(prior == encoded, "PHYSICAL_IDENTITY_ALIAS_MISMATCH")
            parts.append({"ordinal": number, "byte_offset": offset,
                          "byte_end": offset + len(chunk), "source_bytes": len(chunk),
                          "stored_encoding": "canonical-base64-as-UTF8", "stored_blob": pin})
        files.append({"path": name, "original_file": identity(raw),
                      "transport_snapshot_physical": snap["physical"][name], "complete_parts": parts})
    return files, objects


def write_new(path, raw):
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "COMPLETE_LOCAL_REPORT_READBACK")


def export_snapshot(snap, ctx, git, out, progress=None):
    progress = {} if progress is None else progress
    out = directory_root(out)
    need(snap["root"] != out and snap["root"] not in out.parents
         and out not in snap["root"].parents, "SEPARATE_EXPORT_DIRECTORY")
    maximum = snapshot_file_bytes(snap)
    need((maximum == MAX_REPORT_BYTES) == (ctx["source_kind"] in ("training3963joint", "training3991msejoint")),
         "EXACT_REPORT_POLICY_FOR_SOURCE_KIND")
    artifact = git.artifact(ctx)
    files, objects = source_plan(snap)
    prepared = {"schema": "heptatorch.ci.source-receipt-prepared-plan.v1",
                "context": ctx, "complete_files": files, "unique_data_blobs": len(objects),
                "source_bytes": snap["bytes"], "qualification_granted": False}
    prepared_raw = encode(prepared)
    need(len(prepared_raw) <= MAX_FILE_BYTES, "COMPLETE_PREPARED_PLAN_LIMIT")
    write_new(out / "prepared-plan.json", prepared_raw)
    prepared_parts = []
    for number, offset in enumerate(range(0, len(prepared_raw), MAX_BLOB_BYTES)):
        chunk = prepared_raw[offset:offset + MAX_BLOB_BYTES]
        pin = git.ensure_blob(chunk)
        prepared_parts.append({"ordinal": number, "byte_offset": offset,
                               "byte_end": offset + len(chunk), **pin})
    prepared_index = {"schema": "heptatorch.ci.source-receipt-prepared-index.v1",
                      "status": "PREPARED_INPUTS_ONLY_SOURCE_PARTS_NOT_YET_CONFIRMED",
                      "context": ctx, "prepared_plan": identity(prepared_raw),
                      "complete_prepared_parts": prepared_parts,
                      "qualification_granted": False}
    prepared_index_raw = encode(prepared_index)
    progress["prepared_index_expected"] = identity(prepared_index_raw)
    write_new(out / "prepared-index.json", prepared_index_raw)
    progress["prepared_index"] = git.ensure_blob(prepared_index_raw)
    print("HEPTA_SOURCE_RECEIPT_PREPARED " + json.dumps(
        {"index": progress["prepared_index"], "context": ctx, "qualification_granted": False},
        sort_keys=True, ensure_ascii=True, allow_nan=False))
    for raw in objects.values():
        git.ensure_blob(raw)
    recheck(snap)
    manifest = {
        "schema": "heptatorch.ci.complete-source-receipt-manifest.v1",
        "status": "COMPLETE_SOURCE_OUTPUT_TRANSPORT_ONLY",
        "context": ctx, "original_artifact_metadata": artifact,
        "complete_files": files, "files": len(files), "bytes": snap["bytes"],
        "directories": snap["directories"], "unique_data_blobs": len(objects),
        "all_source_bytes_rechecked": True, "source_report_status_interpreted": False,
        "actual_CPython_SOURCE_qualification_granted": False, "native_qualification_granted": False,
        "compiler_or_native_or_Torch_executed_by_exporter": False,
        "limits": {"file_bytes": maximum, "tree_bytes": MAX_TREE_BYTES,
                   "files": MAX_FILES, "directories": MAX_DIRS, "physical_blob_bytes": MAX_BLOB_BYTES,
                   "source_chunk_bytes": CHUNK_BYTES, "http_response_bytes": MAX_HTTP_BYTES},
    }
    if maximum == MAX_REPORT_BYTES:
        manifest["large_report_policy"] = REPORT_FILE_POLICY
    manifest_raw = encode(manifest)
    need(len(manifest_raw) <= MAX_FILE_BYTES, "COMPLETE_MANIFEST_LIMIT")
    write_new(out / "complete-manifest.json", manifest_raw)
    pieces = []
    for number, offset in enumerate(range(0, len(manifest_raw), MAX_BLOB_BYTES)):
        chunk = manifest_raw[offset:offset + MAX_BLOB_BYTES]
        pin = git.ensure_blob(chunk)
        pieces.append({"ordinal": number, "byte_offset": offset, "byte_end": offset + len(chunk), **pin})
    recheck(snap)
    index = {"schema": "heptatorch.ci.complete-source-receipt-index.v1",
             "context": ctx, "manifest": identity(manifest_raw),
             "manifest_storage": "whole" if len(pieces) == 1 else "bounded-ASCII-parts",
             "complete_manifest_parts": pieces, "files": len(files), "source_bytes": snap["bytes"],
             "qualification_granted": False, "source_job_result": ctx["source_job_result"]}
    index_raw = encode(index)
    write_new(out / "complete-index.json", index_raw)
    progress["complete_index_expected"] = identity(index_raw)
    index_pin = git.ensure_blob(index_raw)
    progress["complete_index"] = index_pin
    recheck(snap)
    return {"status": "COMPLETE_SOURCE_RECEIPT_INDEX_PUBLISHED",
            "index": index_pin, "manifest": identity(manifest_raw), "context": ctx,
            "files": len(files), "source_bytes": snap["bytes"], "unique_data_blobs": len(objects),
            "qualification_granted": False, "refs_written": False}


def finalize(terminal, code, journal, output, progress, git=None, write=write_new):
    original = dict(terminal)
    terminal = dict(terminal)
    secondary = []
    terminal["last_known_export_progress"] = dict(progress)
    terminal["journal_events"] = journal.events
    if git is not None:
        terminal["primary_io_failure"] = git.primary_failure
        terminal["last_io_outcome"] = git.last_outcome
        terminal["secondary_io_failures"] = list(git.secondary_failures)

    def failed(phase, error):
        nonlocal code
        secondary.append({"phase": phase, "error_type": type(error).__name__,
                          "original_message_exported": False})
        if code == 0:
            terminal["complete_original_result_before_local_failure"] = original
            terminal["status"] = "FAIL_SOURCE_RECEIPT_LOCAL_FINALIZATION"
            terminal["error_code"] = "LOCAL_FINALIZATION_FAILED"
            code = 1
        terminal["secondary_local_failures"] = list(secondary)

    try:
        journal.close()
    except BaseException as error:
        failed("journal_close", error)
    raw = encode(terminal)
    terminal_file = {"expected_identity": identity(raw), "complete_write_readback": False}
    try:
        write(output / "terminal.json", raw)
        terminal_file["complete_write_readback"] = True
    except BaseException as error:
        failed("terminal_write_or_readback", error)
    terminal["local_terminal_file"] = terminal_file
    return terminal, code


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--kind", choices=sorted(KINDS), required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists(),
         "FRESH_EXPORT_OUTPUT")
    output.mkdir()
    journal = Journal(output / "complete-io-journal.jsonl")
    terminal = {"status": "FAIL_SOURCE_RECEIPT_EXPORT", "qualification_granted": False,
                "refs_written": False, "automatic_retry": False}
    code = 1
    progress = {}
    git = None
    try:
        need(__debug__ and sys.implementation.name == "cpython"
             and sys.version_info[:2] == (3, 12) and sys.flags.isolated
             and sys.flags.no_site and sys.flags.dont_write_bytecode,
             "ISOLATED_CPYTHON312_REQUIRED")
        ctx = context(args.kind, os.environ)
        terminal["context"] = ctx
        token = os.environ.pop("GH_RECEIPT_TOKEN", None)
        git = Github(token, journal.append)
        source = directory_root(args.input)
        need(source != output and source not in output.parents and output not in source.parents,
             "SOURCE_EXPORT_DIRECTORIES_MUST_BE_SEPARATE")
        snap = snapshot(source, report_mode=ctx["source_kind"] in ("training3963joint", "training3991msejoint"))
        terminal = export_snapshot(snap, ctx, git, output, progress)
        terminal["exporter_source"] = identity(Path(__file__).read_bytes())
        terminal["automatic_retry"] = False
        code = 0
    except BaseException as error:
        terminal["error_type"] = type(error).__name__
        terminal["error_code"] = (str(error) if isinstance(error, ReceiptError)
                                  else "UNEXPECTED_FAILURE_MESSAGE_NOT_EXPORTED")
        terminal["original_exception_message_exported"] = isinstance(error, ReceiptError)
        terminal["native_or_SOURCE_qualification_changed"] = False
    finally:
        terminal, code = finalize(terminal, code, journal, output, progress, git)
    try:
        print("HEPTA_SOURCE_RECEIPT_TERMINAL " + json.dumps(
            terminal, sort_keys=True, ensure_ascii=True, allow_nan=False))
    except BaseException as error:
        secondary = {"schema": "heptatorch.ci.source-receipt-output-failure.v1",
                     "complete_primary_terminal": terminal,
                     "secondary_output_error_type": type(error).__name__,
                     "original_message_exported": False, "qualification_granted": False}
        try:
            write_new(output / "terminal-output-error.json", encode(secondary))
        except BaseException:
            pass
        return 1
    return code


if __name__ == "__main__":
    raise SystemExit(main())
