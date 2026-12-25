#!/usr/bin/env python3
"""Recover one fixed existing Power artifact into immutable Git blobs.

No SOURCE, Torch, HIA, numerical, protocol or memory test is executed.
The original bytes remain intact; this transport grants no numerical qualification.
"""
import argparse
import base64
import contextlib
import datetime
import email.utils
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import ssl
import stat
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
PROGRAM_PATH = "continuation/power_result_artifact_recovery_v1/recover_evidence.py"
REQUEST_PATH = "continuation/power_result_artifact_recovery_v1/request.json"
SCHEMA = "heptatorch.fixed-power-artifact-evidence-recovery.v1"
API_VERSION = "2022-11-28"
TARGET = json.loads("{\"run_id\":51796478080,\"run_attempt\":1,\"job_id\":160129559641,\"head_sha\":\"925abe07557abfe4e9829b0860a51eafcccce428\",\"branch\":\"hia/continuation-20261215\",\"workflow_path\":\".github/workflows/hia-i64-power-portable-root-seed-native.yml\",\"workflow_name\":\"Exact-source portable PyTorch I64 power on the root-seed profile\",\"job_name\":\"portable-pytorch-source-oracle\"}")
ARTIFACT = json.loads("{\"id\":17857324446,\"name\":\"portable-power-root-seed-51796478080-1\",\"bytes\":5913947156,\"sha256\":\"471e0528d7715829eb7856915127b456964abaf08c4944b8ec328d777dc97a62\"}")
FIXED_SOURCES = json.loads("{\"selection\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-power-private-import-success-v1/artifact-recovery-selection.json\",\"blob_sha\":\"fc29d059737aca52bbc88d2ad78d37b9ff8a7051\",\"bytes\":412950,\"sha256\":\"a258b75b2cda0b5316597e0ea52497296990fb25a4d1f78ff7b13db1bcfd686b\"},\"functional_input\":{\"path\":\"continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json\",\"blob_sha\":\"4d797f0897fc42d0492a9ed71e504908beb84063\",\"bytes\":69253,\"sha256\":\"e78f3d75598ab20b537a748550c72a9c717f8dee67b4a13627df9ebf26788bd2\"},\"cases\":{\"blob_sha\":\"959cb89c7c4774fd51ac67920cd1076c317e1a65\",\"bytes\":30123,\"path\":\"continuation/i64_tensor_power_v1/functional-v1/cases.json\",\"sha256\":\"a5aec47157d911263b9657080c84ef8f5e3b364acce28dc3bab2d437277f1381\"}}")
LIMITS = json.loads("{\"selected_member_bytes\":33554432,\"selected_total_bytes\":268435456,\"published_unique_bytes\":268435456,\"owner_raw_member_bytes\":33554432,\"owner_raw_total_bytes\":268435456,\"part_bytes\":400000,\"max_selected_files\":4096,\"max_git_blobs\":4096,\"max_zip_members\":500000,\"max_zip_uncompressed_bytes\":34359738368,\"api_response_bytes\":2097152,\"stream_block_bytes\":1048576,\"metadata_seconds\":120,\"download_seconds\":1800,\"zip_restore_seconds\":1800,\"publication_seconds\":9000,\"work_seconds\":12900,\"failure_finalize_seconds\":60,\"socket_seconds\":30,\"git_interval_seconds\":1.1,\"receipt_bytes\":65536,\"console_bytes\":2097152,\"minimum_free_disk_extra_bytes\":536870912,\"max_api_rate_retries\":5,\"secondary_backoff_initial_seconds\":60,\"secondary_backoff_max_seconds\":960,\"api_rate_reset_margin_seconds\":1}")

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
PUBLIC_CONTEXT = ("GITHUB_ACTOR", "GITHUB_EVENT_NAME", "GITHUB_JOB", "GITHUB_REF",
                  "GITHUB_REPOSITORY", "GITHUB_RUN_ATTEMPT", "GITHUB_RUN_ID",
                  "GITHUB_SERVER_URL", "GITHUB_SHA", "GITHUB_WORKFLOW")

class RecoveryFailure(ValueError):
    pass

class DeadlineExpired(TimeoutError):
    pass

def need(condition, code):
    if not condition:
        raise RecoveryFailure(code)

def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right

def identity(raw):
    need(type(raw) is bytes, "identity_requires_original_bytes")
    return dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw,
        usedforsecurity=False).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pin3(value):
    need(type(value) is dict and type(value.get("bytes")) is int
         and value["bytes"] >= 0 and type(value.get("blob_sha")) is str
         and HEX40.fullmatch(value["blob_sha"]) is not None
         and type(value.get("sha256")) is str and HEX64.fullmatch(value["sha256"]) is not None,
         "complete_original_three_identity")
    return {key: value[key] for key in ("blob_sha", "bytes", "sha256")}

def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate_JSON_key")
            result[key] = value
        return result
    def nonfinite(_):
        raise RecoveryFailure("nonfinite_JSON_number")
    need(type(raw) is bytes, "JSON_original_bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)

def relative(name):
    need(type(name) is str and name != "" and "\\" not in name and ":" not in name
         and "\0" not in name and all(ord(c) >= 32 and ord(c) != 127 for c in name),
         "ordinary_relative_path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical_relative_path")
    return path

def stat_value(value):
    return {key: getattr(value, key) for key in STAT_FIELDS}

def read_plain(path, maximum, expected=None):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as handle:
        before = os.fstat(handle.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "bounded_single_regular_file")
        raw = handle.read(maximum + 1)
        after = os.fstat(handle.fileno())
    need(len(raw) == before.st_size and len(raw) <= maximum
         and same(stat_value(before), stat_value(after)), "whole_stable_regular_file")
    got = identity(raw)
    if expected is not None:
        need(same(got, pin3(expected)), "complete_file_three_identity_mismatch")
    return raw, dict(path=str(path), **got, physical=stat_value(after))

def write_new(path, raw):
    need(type(raw) is bytes and not path.exists() and not path.is_symlink(),
         "new_retained_original_file")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        os.chmod(path, 0o600)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(path, 0o400)
    _, fact = read_plain(path, LIMITS["selected_member_bytes"], identity(raw))
    return fact

def replace_small(path, raw):
    need(type(raw) is bytes and len(raw) <= LIMITS["receipt_bytes"], "small_receipt_bytes")
    temporary = path.with_name(path.name + ".tmp")
    need(not temporary.exists() and not temporary.is_symlink(), "fresh_receipt_temporary")
    with temporary.open("xb") as handle:
        os.chmod(temporary, 0o600)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    return dict(path=str(path), **identity(raw))

class Clock:
    def __init__(self, seconds=None):
        seconds = LIMITS["work_seconds"] if seconds is None else seconds
        need(type(seconds) is int and 0 < seconds <= LIMITS["work_seconds"], "fixed_clock_bound")
        self.started = time.monotonic()
        self.work_end = self.started + seconds
        self.active_end = self.work_end
        self.stage_name = "bootstrap"
        self.expired = False
        self.previous_handler = signal.getsignal(signal.SIGALRM)
        signal.signal(signal.SIGALRM, self.alarm)
        self.arm()
    def alarm(self, _number, _frame):
        self.expired = True
        raise DeadlineExpired("fixed_recovery_deadline")
    def check(self):
        if self.expired or time.monotonic() >= min(self.work_end, self.active_end):
            self.expired = True
            raise DeadlineExpired("fixed_recovery_deadline")
    def remaining(self):
        self.check()
        return max(0.001, min(self.work_end, self.active_end) - time.monotonic())
    def arm(self):
        signal.setitimer(signal.ITIMER_REAL, max(
            0.001, min(self.work_end, self.active_end) - time.monotonic()))
    @contextlib.contextmanager
    def stage(self, name, seconds):
        self.check()
        prior_end, prior_name = self.active_end, self.stage_name
        self.active_end = min(prior_end, self.work_end, time.monotonic() + seconds)
        self.stage_name = name
        self.arm()
        try:
            yield
            self.check()
        finally:
            self.active_end, self.stage_name = prior_end, prior_name
            if not self.expired:
                self.arm()
    def close(self):
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self.previous_handler)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, _req, _fp, _code, _msg, _headers, _newurl):
        return None


def api_paths():
    base = "/repos/" + REPOSITORY + "/actions/"
    return dict(
        run=base + "runs/%d/attempts/%d" % (TARGET["run_id"], TARGET["run_attempt"]),
        jobs=base + "runs/%d/attempts/%d/jobs?per_page=100&page=1" % (
            TARGET["run_id"], TARGET["run_attempt"]),
        job=base + "jobs/%d" % TARGET["job_id"],
        artifact=base + "artifacts/%d" % ARTIFACT["id"],
        archive=base + "artifacts/%d/zip" % ARTIFACT["id"])

class Network:
    def __init__(self, token, clock):
        need(type(token) is str and 0 < len(token) <= 4096
             and all(32 < ord(c) < 127 for c in token), "private_token_shape")
        self.token = token
        self.clock = clock
        self.records = []
        self.next_git_call = 0.0
        self.download_body_requests = 0
        self.downloaded_bytes = 0
        self.api_not_before = 0.0
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    def pace_git(self):
        delay = self.next_git_call - time.monotonic()
        if delay > 0:
            need(delay < self.clock.remaining(), "Git_throttle_inside_deadline")
            time.sleep(delay)
        self.clock.check()
        self.next_git_call = time.monotonic() + LIMITS["git_interval_seconds"]
    def wait_api(self, seconds, record, reason):
        need(type(seconds) in (int, float) and 0 <= seconds < float("inf"),
             "bounded_GitHub_rate_wait")
        self.clock.check()
        if seconds > 0:
            need(seconds < self.clock.remaining(), "GitHub_rate_wait_fits_original_stage_and_work_deadlines")
            record.setdefault("rate_waits", []).append(dict(reason=reason, seconds=seconds))
            time.sleep(seconds)
            self.clock.check()
    def observe_api_limits(self, response, record):
        values = {}
        for key, header in (("limit", "X-RateLimit-Limit"),
                            ("remaining", "X-RateLimit-Remaining"), ("reset", "X-RateLimit-Reset")):
            text = response.headers.get(header)
            if text is not None:
                need(type(text) is str and re.fullmatch(r"[0-9]{1,16}", text) is not None,
                     "ordinary_GitHub_rate_limit_header")
                values[key] = int(text)
        record["rate_limit"] = values
        if values.get("remaining") == 0:
            need("reset" in values, "exhausted_GitHub_window_has_exact_reset")
            delay = max(0.0, values["reset"] + LIMITS["api_rate_reset_margin_seconds"] - time.time())
            self.api_not_before = max(self.api_not_before, time.monotonic() + delay)
        return values
    def rate_retry_delay(self, response, values, raw, attempt, record):
        retry_header = response.headers.get("Retry-After")
        retry_after = 0.0
        if retry_header is not None:
            need(type(retry_header) is str and 0 < len(retry_header) <= 128,
                 "bounded_GitHub_Retry_After_header")
            if re.fullmatch(r"[0-9]+", retry_header) is not None:
                retry_after = int(retry_header)
            else:
                date = email.utils.parsedate_to_datetime(retry_header)
                need(date is not None and date.tzinfo is not None, "exact_UTC_Retry_After_date")
                retry_after = max(0.0, date.timestamp() - time.time())
        message = ""
        try:
            error = decode(raw)
            if type(error) is dict and type(error.get("message")) is str:
                message = error["message"].lower()
        except (ValueError, UnicodeError):
            pass
        secondary_message = ("secondary rate limit" in message or "abuse detection mechanism" in message)
        primary = values.get("remaining") == 0
        need(response.status == 429 or response.status == 403
             and (primary or secondary_message or retry_header is not None),
             "ordinary_authentication_or_permission_error_is_not_retried")
        need(attempt < LIMITS["max_api_rate_retries"], "bounded_GitHub_rate_limit_retries_exhausted")
        secondary = not primary
        backoff = (min(LIMITS["secondary_backoff_max_seconds"],
                       LIMITS["secondary_backoff_initial_seconds"] * (2 ** attempt)) if secondary else 0)
        reset_delay = max(0.0, self.api_not_before - time.monotonic()) if primary else 0.0
        delay = max(retry_after, reset_delay, backoff)
        record.update(rate_limited=True, primary_rate_limit=primary, secondary_rate_limit=secondary,
                      retry_after_seconds=retry_after, exponential_backoff_seconds=backoff,
                      consumed_rate_error_identity=identity(raw))
        return delay
    def api_response(self, method, path, payload=None):
        allowed_get = set(api_paths().values())
        blob_base = "/repos/" + REPOSITORY + "/git/blobs"
        blob_get = re.fullmatch(re.escape(blob_base) + r"/[0-9a-f]{40}", path) is not None
        need((method == "GET" and (path in allowed_get or blob_get) and payload is None)
             or (method == "POST" and path == blob_base and type(payload) is dict),
             "only_fixed_metadata_GET_or_this_repository_immutable_blob_POST")
        url = "https://api.github.com" + path
        parsed = urllib.parse.urlsplit(url)
        need(parsed.scheme == "https" and parsed.hostname == "api.github.com"
             and parsed.username is None and parsed.password is None
             and parsed.port is None and not parsed.fragment,
             "Authorization_only_exact_GitHub_API_host")
        headers = {"Accept": "application/vnd.github+json",
                   "Accept-Encoding": "identity",
                   "User-Agent": "HeptaTorch-fixed-Power-evidence-recovery",
                   "X-GitHub-Api-Version": API_VERSION,
                   "Authorization": "Bearer " + self.token}
        body = None if payload is None else encode(payload)
        if body is not None:
            need(len(body) <= LIMITS["api_response_bytes"], "bounded_blob_JSON_request")
            headers["Content-Type"] = "application/json"
        # Only this exact method/path/body can repeat after an explicit API rate limit.
        # Storage-body requests do not use this retry loop.
        for attempt in range(LIMITS["max_api_rate_retries"] + 1):
            self.clock.check()
            record = dict(method=method, api_path=path, authorization_host="api.github.com",
                          status=None, complete=False, request_attempt=attempt + 1)
            self.records.append(record)
            self.wait_api(max(0.0, self.api_not_before - time.monotonic()), record,
                          "previous_exhausted_GitHub_rate_window")
            if path == blob_base or blob_get:
                self.pace_git()
            request = urllib.request.Request(url, data=body, headers=headers, method=method)
            try:
                response = self.opener.open(request, timeout=min(
                    LIMITS["socket_seconds"], self.clock.remaining()))
            except urllib.error.HTTPError as error:
                response = error
            # Other network/TLS errors propagate; no generic request retry is allowed.
            record["status"] = response.status
            try:
                values = self.observe_api_limits(response, record)
                if response.status not in (403, 429):
                    return response, record
                with response:
                    need(response.headers.get("Content-Encoding", "identity") == "identity",
                         "bounded_unencoded_GitHub_rate_error")
                    raw = response.read(LIMITS["api_response_bytes"] + 1)
                    need(len(raw) <= LIMITS["api_response_bytes"], "whole_bounded_GitHub_rate_error")
                    delay = self.rate_retry_delay(response, values, raw, attempt, record)
                record["complete"] = True
                self.wait_api(delay, record, "same_API_request_rate_limit_backoff")
            except BaseException:
                response.close()
                raise
        raise RecoveryFailure("bounded_GitHub_rate_limit_retries_exhausted")
    def api_json(self, method, path, payload=None, expected_status=200):
        response, record = self.api_response(method, path, payload)
        with response:
            need(response.status == expected_status, "fixed_GitHub_API_response_status")
            need(response.headers.get("Content-Encoding", "identity") == "identity",
                 "GitHub_JSON_identity_encoding")
            raw = response.read(LIMITS["api_response_bytes"] + 1)
            need(len(raw) <= LIMITS["api_response_bytes"], "complete_bounded_GitHub_JSON")
        self.clock.check()
        value = decode(raw)
        record.update(complete=True, response_identity=identity(raw))
        return value, raw
    def metadata(self, directory):
        result, facts = {}, {}
        for kind in ("run", "jobs", "job", "artifact"):
            value, raw = self.api_json("GET", api_paths()[kind])
            result[kind] = value
            facts[kind] = write_new(directory / (kind + ".json"), raw)
        return result, facts
    def storage_response(self, url):
        need(type(url) is str and 0 < len(url) <= 16384
             and all(ord(c) >= 32 and ord(c) != 127 for c in url),
             "transient_storage_URL_shape")
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower()
        need(parsed.scheme == "https" and parsed.username is None and parsed.password is None
             and parsed.port in (None, 443) and not parsed.fragment
             and (host.endswith(".blob.core.windows.net")
                  or host.endswith(".actions.githubusercontent.com")
                  or host.endswith(".githubusercontent.com")),
             "explicit_HTTPS_artifact_storage_host_without_credentials")
        # This is a newly constructed unauthenticated request. No API headers are reused.
        request = urllib.request.Request(url, method="GET", headers={
            "User-Agent": "HeptaTorch-fixed-Power-evidence-recovery",
            "Accept": "application/octet-stream", "Accept-Encoding": "identity"})
        self.clock.check()
        record = dict(method="GET", storage_host=host, authorization_sent=False,
                      signed_URL_saved=False, status=None)
        self.records.append(record)
        try:
            response = self.opener.open(request, timeout=min(
                LIMITS["socket_seconds"], self.clock.remaining()))
        except urllib.error.HTTPError as error:
            response = error
        record["status"] = response.status
        return response, record
    def download_once(self, target):
        need(self.download_body_requests == 0 and not target.exists()
             and not target.is_symlink(), "one_new_artifact_download_only")
        response, api_record = self.api_response("GET", api_paths()["archive"])
        with response:
            need(response.status == 302, "fixed_archive_endpoint_redirect")
            transient_url = response.headers.get("Location")
            need(type(transient_url) is str and transient_url != "", "archive_transient_location")
        api_record["complete"] = True
        sha1 = hashlib.sha1(b"blob " + str(ARTIFACT["bytes"]).encode("ascii") + b"\0",
                            usedforsecurity=False)
        sha256 = hashlib.sha256()
        for _hop in range(4):
            storage, record = self.storage_response(transient_url)
            with storage:
                if storage.status in (301, 302, 303, 307, 308):
                    location = storage.headers.get("Location")
                    need(type(location) is str and location != "", "bounded_storage_redirect")
                    transient_url = urllib.parse.urljoin(transient_url, location)
                    continue
                need(storage.status == 200
                     and storage.headers.get("Content-Encoding", "identity") == "identity",
                     "complete_unencoded_artifact_response")
                length = storage.headers.get("Content-Length")
                if length is not None:
                    need(re.fullmatch(r"[0-9]+", length) is not None
                         and int(length) == ARTIFACT["bytes"], "fixed_artifact_HTTP_size")
                self.download_body_requests += 1
                need(self.download_body_requests == 1, "no_artifact_body_retry")
                with target.open("xb") as handle:
                    os.chmod(target, 0o600)
                    while True:
                        self.clock.check()
                        block = storage.read(LIMITS["stream_block_bytes"])
                        if not block:
                            break
                        self.downloaded_bytes += len(block)
                        need(self.downloaded_bytes <= ARTIFACT["bytes"], "archive_size_never_exceeded")
                        sha1.update(block)
                        sha256.update(block)
                        handle.write(block)
                    handle.flush()
                    os.fsync(handle.fileno())
                self.clock.check()
                need(self.downloaded_bytes == ARTIFACT["bytes"]
                     and sha256.hexdigest() == ARTIFACT["sha256"], "whole_fixed_archive_size_and_SHA256")
                os.chmod(target, 0o400)
                value = os.lstat(target)
                need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1
                     and value.st_size == self.downloaded_bytes, "complete_retained_archive_file")
                record.update(complete=True, downloaded_bytes=self.downloaded_bytes,
                              original_archive_verified=True)
                return dict(path=str(target), blob_sha=sha1.hexdigest(),
                            bytes=self.downloaded_bytes, sha256=sha256.hexdigest(),
                            physical=stat_value(value))
        raise RecoveryFailure("storage_redirect_count_exhausted")

def bind_metadata(values):
    need(set(values) == {"run", "jobs", "job", "artifact"}, "four_complete_API_records")
    run, jobs, job, artifact = (values[k] for k in ("run", "jobs", "job", "artifact"))
    need(type(run["id"]) is int and run["id"] == TARGET["run_id"]
         and type(run["run_attempt"]) is int and run["run_attempt"] == TARGET["run_attempt"]
         and run["head_sha"] == TARGET["head_sha"] and run["head_branch"] == TARGET["branch"]
         and run["name"] == TARGET["workflow_name"] and run["status"] == "completed"
         and run["conclusion"] == "success" and run["event"] in ("push", "workflow_dispatch"),
         "exact_successful_target_run_attempt")
    workflow_paths = {TARGET["workflow_path"], TARGET["workflow_path"] + "@" + TARGET["branch"],
                      TARGET["workflow_path"] + "@refs/heads/" + TARGET["branch"]}
    need(run["path"] in workflow_paths and run["repository"]["full_name"] == REPOSITORY
         and run["head_repository"]["full_name"] == REPOSITORY
         and type(run["repository"]["id"]) is int and run["repository"]["id"] > 0
         and run["head_repository"]["id"] == run["repository"]["id"],
         "fixed_workflow_and_nonfork_repository")
    need(type(jobs) is dict and type(jobs["total_count"]) is int and jobs["total_count"] == 1
         and type(jobs["jobs"]) is list and len(jobs["jobs"]) == 1
         and all(same(jobs["jobs"][0].get(k), job.get(k)) for k in (
             "id", "run_id", "head_sha", "head_branch", "workflow_name", "name",
             "status", "conclusion", "started_at", "completed_at", "steps")),
         "complete_attempt_specific_job_record")
    need(type(job["id"]) is int and job["id"] == TARGET["job_id"]
         and job["run_id"] == TARGET["run_id"] and job["head_sha"] == TARGET["head_sha"]
         and job["head_branch"] == TARGET["branch"] and job["workflow_name"] == TARGET["workflow_name"]
         and job["name"] == TARGET["job_name"] and job["status"] == "completed"
         and job["conclusion"] == "success", "fixed_successful_original_job")
    need(type(artifact["id"]) is int and artifact["id"] == ARTIFACT["id"]
         and artifact["name"] == ARTIFACT["name"] and artifact["expired"] is False
         and type(artifact["size_in_bytes"]) is int and artifact["size_in_bytes"] == ARTIFACT["bytes"]
         and artifact["digest"] == "sha256:" + ARTIFACT["sha256"],
         "fixed_new_Power_artifact_size_digest_and_liveness")
    association = artifact["workflow_run"]
    need(association["id"] == TARGET["run_id"] and association["head_sha"] == TARGET["head_sha"]
         and association["head_branch"] == TARGET["branch"]
         and association["repository_id"] == run["repository"]["id"]
         and association["head_repository_id"] == run["head_repository"]["id"]
         and artifact["archive_download_url"] == "https://api.github.com" + api_paths()["archive"],
         "new_artifact_original_run_head_repository")
    def utc(value):
        need(type(value) is str and value.endswith("Z"), "whole_API_UTC_timestamp")
        return datetime.datetime.fromisoformat(value[:-1] + "+00:00")
    need(utc(run["run_started_at"]) <= utc(artifact["created_at"]) <= utc(run["updated_at"])
         and utc(job["started_at"]) <= utc(artifact["created_at"]) <= utc(job["completed_at"]),
         "artifact_within_successful_original_attempt")
    return dict(repository=REPOSITORY, **TARGET, artifact=dict(ARTIFACT),
                metadata_only_does_not_grant_numerical_qualification=True)


def zip_entry(item):
    return dict(path=item.filename, directory=item.is_dir(), bytes=item.file_size,
                compressed_bytes=item.compress_size, compression=item.compress_type,
                CRC32="%08x" % item.CRC, external_attr=item.external_attr,
                flags=item.flag_bits, header_offset=item.header_offset)

class RecoveryStore:
    def __init__(self, archive, scope, roots, clock):
        self.archive, self.scope, self.clock = archive, scope, clock
        self.roots = set(roots)
        self.files, self.directories, self.entries = {}, set(), []
        self.wanted, self.saved = {}, {}
        self.selected_bytes = 0
        self.all_crc_complete = False
        self.crc_members = 0
        self.crc_bytes = 0
        self.layout_sha256 = None
        self.declared_uncompressed_bytes = 0
        seen, offsets = set(), set()
        digest = hashlib.sha256()
        infos = archive.infolist()
        need(0 < len(infos) <= LIMITS["max_zip_members"], "bounded_complete_ZIP_directory")
        for item in infos:
            clock.check()
            need(item.orig_filename == item.filename and "\0" not in item.orig_filename,
                 "exact_original_ZIP_filename")
            name = item.filename[:-1] if item.is_dir() else item.filename
            path = relative(name)
            need(path.parts[0] in self.roots and name not in seen,
                 "unique_ZIP_member_in_exact_upload_roots")
            seen.add(name)
            mode = item.external_attr >> 16
            allowed_mode = (0, stat.S_IFDIR) if item.is_dir() else (0, stat.S_IFREG)
            need(stat.S_IFMT(mode) in allowed_mode and not stat.S_ISLNK(mode)
                 and item.flag_bits & 1 == 0
                 and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                 "ordinary_unencrypted_regular_ZIP_member")
            need(type(item.file_size) is int and type(item.compress_size) is int
                 and 0 <= item.file_size <= LIMITS["max_zip_uncompressed_bytes"]
                 and 0 <= item.compress_size <= ARTIFACT["bytes"]
                 and type(item.header_offset) is int
                 and 0 <= item.header_offset < ARTIFACT["bytes"]
                 and item.header_offset not in offsets, "ZIP_declared_size_and_unique_header")
            offsets.add(item.header_offset)
            if item.is_dir():
                need(item.file_size == 0, "empty_ZIP_directory_record")
                self.directories.add(name)
            else:
                self.files[name] = item
                self.declared_uncompressed_bytes += item.file_size
                need(self.declared_uncompressed_bytes <= LIMITS["max_zip_uncompressed_bytes"],
                     "complete_ZIP_expansion_transport_bound")
            self.entries.append(item)
            digest.update(encode(zip_entry(item)))
        for name in self.files:
            for parent in PurePosixPath(name).parents:
                if str(parent) != ".":
                    need(str(parent) not in self.files, "no_file_is_ZIP_path_ancestor")
        self.layout_sha256 = digest.hexdigest()
    def add(self, name, expected, source):
        relative(name)
        need(name in self.files, "requested_exact_ZIP_member_exists")
        expected = pin3(expected)
        need(expected["bytes"] <= LIMITS["selected_member_bytes"]
             and self.files[name].file_size == expected["bytes"],
             "selected_original_size_within32MiB")
        if name in self.wanted:
            need(same(self.wanted[name]["identity"], expected), "same_member_same_three_identity")
            if source not in self.wanted[name]["sources"]:
                self.wanted[name]["sources"].append(source)
            return
        need(len(self.wanted) < LIMITS["max_selected_files"], "bounded_selected_file_count")
        self.selected_bytes += expected["bytes"]
        need(self.selected_bytes <= LIMITS["selected_total_bytes"],
             "all_selected_originals_within256MiB")
        self.wanted[name] = dict(identity=expected, sources=[source])
    def restore(self, name):
        self.clock.check()
        need(name in self.wanted, "only_explicit_selected_member")
        if name in self.saved:
            return self.saved[name]
        item, expected = self.files[name], self.wanted[name]["identity"]
        target = self.scope / "selected" / Path(*relative(name).parts)
        need(not target.exists() and not target.is_symlink(), "fresh_selected_output")
        target.parent.mkdir(parents=True, exist_ok=True)
        sha1 = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0",
                            usedforsecurity=False)
        sha256, crc, count = hashlib.sha256(), 0, 0
        with self.archive.open(item, "r") as source, target.open("xb") as output:
            os.chmod(target, 0o600)
            while True:
                self.clock.check()
                block = source.read(LIMITS["stream_block_bytes"])
                if not block:
                    break
                count += len(block)
                need(count <= expected["bytes"], "selected_member_never_exceeds_declared_size")
                sha1.update(block)
                sha256.update(block)
                crc = zlib.crc32(block, crc)
                output.write(block)
            output.flush()
            os.fsync(output.fileno())
        self.clock.check()
        got = dict(blob_sha=sha1.hexdigest(), bytes=count, sha256=sha256.hexdigest())
        need(same(got, expected) and count == item.file_size
             and crc & 0xffffffff == item.CRC, "selected_full_Git_bytes_SHA256_CRC")
        os.chmod(target, 0o400)
        physical = os.lstat(target)
        need(stat.S_ISREG(physical.st_mode) and physical.st_nlink == 1
             and physical.st_size == count, "retained_selected_regular_file")
        value = dict(zip_member=name, original_identity=got,
                     recovered_path=str(target), recovered_physical=stat_value(physical),
                     zip_entry=zip_entry(item), original_bytes_retained=True)
        self.saved[name] = value
        return value
    def restore_all(self):
        for name in sorted(self.wanted):
            self.restore(name)
    def raw(self, name):
        row = self.restore(name)
        raw, current = read_plain(Path(row["recovered_path"]),
                                  LIMITS["selected_member_bytes"], row["original_identity"])
        need(same(current["physical"], row["recovered_physical"]),
             "original_restored_file_remains_stable")
        return raw
    def json(self, name):
        return decode(self.raw(name))
    def original_tree(self, prefix, pins, label):
        relative(prefix)
        need(type(pins) is list and len(pins) <= LIMITS["max_selected_files"],
             "bounded_original_report_artifact_roster")
        names = []
        by_name = {}
        for pin in pins:
            need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
                 "original_artifact_flat_four_field_pin")
            name = pin["path"]
            relative(name)
            names.append(name)
            need(name not in by_name, "unique_original_artifact")
            by_name[name] = pin
            self.add(prefix + "/" + name, pin, label + ".artifacts")
        need(names == sorted(set(names)) and "REPORT.json" not in by_name,
             "complete_sorted_original_report_artifact_roster")
        actual = sorted(name[len(prefix) + 1:] for name in self.files
                        if name.startswith(prefix + "/"))
        need(actual == sorted(["REPORT.json"] + names),
             "exact_complete_original_output_tree_in_new_ZIP")
        return by_name
    def verify_every_crc(self):
        for item in self.entries:
            self.clock.check()
            count, crc = 0, 0
            with self.archive.open(item, "r") as handle:
                while True:
                    self.clock.check()
                    block = handle.read(LIMITS["stream_block_bytes"])
                    if not block:
                        break
                    count += len(block)
                    need(count <= item.file_size, "ZIP_CRC_stream_declared_size")
                    crc = zlib.crc32(block, crc)
            need(count == item.file_size and crc & 0xffffffff == item.CRC,
                 "whole_ZIP_member_CRC_and_size")
            self.crc_members += 1
            self.crc_bytes += count
        need(self.crc_members == len(self.entries)
             and self.crc_bytes == self.declared_uncompressed_bytes,
             "all_ZIP_members_checked_not_only_selected")
        self.all_crc_complete = True
    def audit(self):
        return dict(total_entries=len(self.entries), regular_files=len(self.files),
                    directory_entries=len(self.directories),
                    declared_uncompressed_bytes=self.declared_uncompressed_bytes,
                    complete_central_directory_record_stream_sha256=self.layout_sha256,
                    all_original_names_types_duplicates_and_ancestors_checked=True,
                    all_member_CRC_and_size_checked=self.all_crc_complete,
                    CRC_checked_members=self.crc_members, CRC_checked_bytes=self.crc_bytes,
                    selected_files=len(self.wanted), selected_original_bytes=self.selected_bytes,
                    unselected_content_not_published=True)

def historical_path(member):
    relative(member)
    return "/home/runner/work/_temp/" + member

def seed_selection(store, selection):
    need(selection["schema"] == "heptatorch.actual-power-private-import-success.artifact-recovery-selection.v1"
         and selection["observed"]["run_id"] == TARGET["run_id"]
         and selection["observed"]["job_id"] == TARGET["job_id"]
         and selection["observed"]["run_attempt"] == TARGET["run_attempt"]
         and selection["observed"]["head_sha"] == TARGET["head_sha"],
         "fixed_capture_selection_context")
    rows = selection["recorded_roles"]
    need(type(rows) is list and len(rows) == 415
         and len({row["role"] for row in rows}) == 415, "all415_original_roles")
    roles, missing, existing = {}, [], 0
    for row in rows:
        name = row["expected_zip_member"]
        relative(name)
        need(row["physical_path"] == historical_path(name), "exact_historical_relative_member")
        roles[row["role"]] = name
        if row["availability"] == "MISSING":
            need(row["identity"] is None, "missing_is_not_reconstructed")
            missing.append(dict(role=row["role"], zip_member=name,
                                present_in_final_ZIP=name in store.files))
        else:
            need(row["availability"] in ("WHOLE_UTF8", "INDEX_ONLY"),
                 "only_existing_observed_role")
            store.add(name, row["identity"], "captured-role:" + row["role"])
            existing += 1
    need(existing == 403 and len(missing) == 12, "exact403_existing12_missing")
    extras = selection["extra_outer_process_files"]
    need(type(extras) is list and len(extras) == 3, "three_exact_outer_original_files")
    for row in extras:
        store.add(row["expected_zip_member"], row["identity"], "whole-outer-receipt-reference")
    need(len(store.wanted) == 406, "403_roles_plus3_distinct_outer_files")
    store.restore_all()
    return roles, missing

def restore_original_rosters(store, roles, selection, functional_input, cases_document):
    case_rows = cases_document["cases"]
    forms = ["method", "function", "operator"]
    need(len(case_rows) == 37 and functional_input["case_count"] == 37
         and functional_input["primary_calls"] == 111
         and same(functional_input["forms"], forms), "unchanged37_recipe111_call_population")
    native_member, reference_member = roles["native-report"], roles["reference-report"]
    functional_member = roles["functional-report"]
    native, reference, functional = (store.json(name) for name in (
        native_member, reference_member, functional_member))
    need(native["schema"] == "heptatorch.i64-tensor-power.actual-native.v1"
         and native["status"] == "PASS_ACTUAL_POWER37_ALL_THREE_PUBLIC_FORMS"
         and native["complete"] is True and native["actual_HIA_execution"] is True
         and native["Torch_executed"] is False and native["native_numeric_qualification"] is False
         and native["requires_parent_oracle_admission"] is True
         and native["exact_source_reference_compared"] is True
         and native["full_PyTorch_qualification"] is False,
         "whole_fixed_original_native_report_scope")
    need(reference["schema"] == "heptatorch.i64-tensor-power.exact-reference.v1"
         and reference["status"] == "PASS_ACTUAL_EXACT31A_POWER37_REFERENCE"
         and reference["complete"] is True and reference["actual_Torch_executed"] is True
         and reference["actual_HIA_execution"] is False
         and reference["source_commit"] == functional_input["source_commit"]
         and reference["oracle_version"]["git_version"] == functional_input["source_commit"]
         and reference["oracle_version"]["version"] == functional_input["oracle_build_version"],
         "whole_fixed_original_reference_report_scope")
    need(functional["schema"] == "heptatorch.i64-tensor-power.portable-functional.v1"
         and functional["status"] == "PASS_PORTABLE_EXACT31A_POWER37_NATIVE_COMPARISON"
         and functional["complete"] is True and functional["actual_Torch_executed"] is True
         and functional["actual_HIA_execution"] is True and functional["cases"] == 37
         and functional["calls_each"] == 111 and functional["native_numeric_qualification"] is True
         and functional["full_PyTorch_qualification"] is False
         and functional["primary_failure"] is None and "retention_error" not in functional,
         "whole_original_parent_success_report")
    for report in (native, functional):
        need(same(report["source_runtime"], functional_input["source_runtime"])
             and report["source_commit"] == functional_input["source_commit"],
             "original_integrated86_and_frozen31a_bindings")
    need(same(native["client14"], functional_input["client14"])
         and len(native["client14"]) == 14, "original_fourteen_clients_unchanged")
    native_prefix = str(PurePosixPath(native_member).parent)
    reference_prefix = str(PurePosixPath(reference_member).parent)
    collector_prefix = str(PurePosixPath(functional_member).parent)
    native_pins = store.original_tree(native_prefix, native["artifacts"], "native")
    reference_pins = store.original_tree(reference_prefix, reference["artifacts"], "reference")
    # The exact original parent roster also retains reference/native child stdout,
    # stderr, runner receipts, and oracle-before/after; no new execution is added.
    store.original_tree(collector_prefix, functional["artifacts"], "functional")
    store.restore_all()
    need(len(native["records"]) == 111 and len(native["cases"]) == 37
         and len(reference["cases"]) == 37 and len(reference["case_files"]) == 37
         and reference["actual_power_calls"] == 111, "restored_original_call_census")
    for report, field, role in ((native, "reference", "reference-report"),
                                (native, "reference_request", "reference-request"),
                                (reference, "request", "reference-request")):
        need(same(pin3(report[field]), store.wanted[roles[role]]["identity"])
             and report[field]["path"] == historical_path(roles[role]),
             "original_cross_report_file_binding")
    reference_observation_files = 0
    for index, case in enumerate(case_rows):
        name = "cases/" + case["id"] + ".json"
        need(native["cases"][index]["path"] == name and reference["case_files"][index]["path"] == name
             and same(native["cases"][index], native_pins[name])
             and same(reference["case_files"][index], reference_pins[name]),
             "original37_case_roster_order")
        ncase = store.json(native_prefix + "/" + name)
        rcase = store.json(reference_prefix + "/" + name)
        need(same(ncase["input"], case) and same(rcase["input"], case)
             and same(rcase, reference["cases"][index])
             and ncase["record_first"] == index * 3
             and ncase["record_end"] == (index + 1) * 3
             and [row["form"] for row in rcase["results"]] == forms,
             "whole_original_case_bodies_and_three_forms")
        for ordinal, form in enumerate(forms):
            expected = rcase["results"][ordinal]
            record = native["records"][index * 3 + ordinal]
            need(same(record["expected_reference"], expected)
                 and record["route"]["case_id"] == case["id"]
                 and record["route"]["method"] == form
                 and record["route"]["opcode"] == 150 and record["route"]["action"] == 8,
                 "existing111_native_reference_record_pairing_only")
            stem = "observations/%03d-%s" % (index, form)
            before_name, actual_name = stem + "-before.json", stem + "-actual.json"
            need(before_name in reference_pins and actual_name in reference_pins,
                 "all111_original_before_actual_file_pairs")
            before = store.json(reference_prefix + "/" + before_name)
            actual = store.json(reference_prefix + "/" + actual_name)
            need(same(actual, expected) and same(before["input"], case)
                 and before["form"] == form
                 and same(before["left"], rcase["left"])
                 and same(before["right"], rcase["right"])
                 and same(before["input_versions"], [rcase["left_version"], rcase["right_version"]]),
                 "original_reference_file_copy_relationships")
            reference_observation_files += 2
    owners, raw_total = {}, 0
    for item in native["owners"]:
        need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
             and type(item["pointer"]) is str and re.fullmatch(r"[1-9][0-9]*", item["pointer"]) is not None
             and 0 < int(item["pointer"]) < 1 << 64 and type(item["live"]) is int and item["live"] == 1
             and type(item["length"]) is int and item["length"] == pin3(item["raw"])["bytes"]
             and 0 < item["length"] <= LIMITS["owner_raw_member_bytes"],
             "original_Owner_identity_pointer_length_live")
        compressed = item["compressed"]
        name = compressed["path"]
        need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
             and name in native_pins and same(compressed, native_pins[name]),
             "Owner_carrier_belongs_to_original_native_roster")
        if name in owners:
            need(same(owners[name]["raw_identity"], pin3(item["raw"])),
                 "same_Owner_carrier_same_original_raw_identity")
            continue
        zipped = store.raw(native_prefix + "/" + name)
        decoder = zlib.decompressobj(31)
        raw = decoder.decompress(zipped, LIMITS["owner_raw_member_bytes"] + 1)
        need(decoder.eof and decoder.unused_data == b"" and decoder.unconsumed_tail == b""
             and len(raw) <= LIMITS["owner_raw_member_bytes"]
             and same(identity(raw), pin3(item["raw"])),
             "whole_single_member_gzip_CRC_ISIZE_and_original_Owner_three_identity")
        raw_total += len(raw)
        need(raw_total <= LIMITS["owner_raw_total_bytes"]
             and store.selected_bytes + raw_total <= LIMITS["selected_total_bytes"],
             "selected_members_plus_unique_Owner_raw_within256MiB")
        raw_path = store.scope / "derived-owner-raw" / (item["raw"]["sha256"] + ".bin")
        raw_fact = write_new(raw_path, raw)
        owners[name] = dict(zip_member=native_prefix + "/" + name,
                            compressed_identity=pin3(compressed),
                            raw_identity=identity(raw), entire_gzip_and_original_bytes_verified=True,
                            raw_recovered_path=str(raw_path), raw_recovered_physical=raw_fact["physical"],
                            original_raw_bytes_retained=True, memory_semantics_replayed=False)
    need(set(owners) == {name for name in native_pins if name.startswith("owners/")},
         "every_original_native_Owner_carrier_restored")
    for prior in selection["observed_owner_carriers"]["files"]:
        name = prior["expected_zip_member"][len(native_prefix) + 1:]
        need(name in owners and same(owners[name]["compressed_identity"], prior["compressed_identity"])
             and same(owners[name]["raw_identity"], prior["original_identity"]),
             "all168_previously_visible_Owner_descriptors_preserved")
    for known in selection["original_native_transport_payloads"]:
        member = known["expected_zip_member"]
        need(member in store.wanted
             and store.wanted[member]["identity"]["bytes"] == known["identity"]["bytes"]
             and store.wanted[member]["identity"]["sha256"] == known["identity"]["sha256"],
             "original_frame_files_match_captured_transport_sizes_SHA256")
    need(reference_observation_files == 222, "exact111_before_actual_pairs_recovered")
    return dict(native_report=pin3(store.wanted[native_member]["identity"]),
                reference_report=pin3(store.wanted[reference_member]["identity"]),
                functional_report=pin3(store.wanted[functional_member]["identity"]),
                original_recipes=37, original_native_records=111,
                original_reference_calls=111, original_before_actual_files=222,
                exact_native_reference_and_parent_output_trees_restored=True,
                Owner_records=len(native["owners"]), unique_Owner_files=len(owners),
                unique_Owner_raw_bytes=raw_total,
                Owner_carriers=[owners[name] for name in sorted(owners)],
                numerical_operations_reexecuted=False, memory_semantics_replayed=False,
                original_protocol_frames_recovered_but_not_reexecuted=True,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


class BlobPublisher:
    def __init__(self, network, clock):
        self.network, self.clock = network, clock
        self.parts = {}
        self.logical_files = []
        self.unique_bytes = 0
        self.base = "/repos/" + REPOSITORY + "/git/blobs"
    def physical(self, raw, suggested_path):
        self.clock.check()
        need(type(raw) is bytes and len(raw) <= LIMITS["part_bytes"],
             "immutable_physical_part_at_most400000_bytes")
        raw.decode("utf-8", errors="strict")
        expected = identity(raw)
        key = expected["blob_sha"]
        if key in self.parts:
            need(same(pin3(self.parts[key]), expected), "deduplicated_blob_has_all_three_identities")
            return dict(self.parts[key])
        need(len(self.parts) < LIMITS["max_git_blobs"]
             and self.unique_bytes + len(raw) <= LIMITS["published_unique_bytes"],
             "bounded_unique_immutable_blob_publication")
        created, _ = self.network.api_json("POST", self.base, {
            "encoding": "base64", "content": base64.b64encode(raw).decode("ascii")}, expected_status=201)
        need(created.get("sha") == key, "Git_blob_POST_identity")
        readback, _ = self.network.api_json("GET", self.base + "/" + key)
        need(readback.get("encoding") == "base64" and readback.get("sha") == key
             and type(readback.get("size")) is int and readback["size"] == len(raw)
             and type(readback.get("content")) is str, "whole_Git_blob_readback_shape")
        text = re.sub(r"[\r\n]", "", readback["content"])
        restored = base64.b64decode(text.encode("ascii"), validate=True)
        need(base64.b64encode(restored).decode("ascii") == text
             and same(identity(restored), expected) and restored == raw,
             "immutable_POST_then_whole_GET_bytes_and_three_identities")
        result = dict(path=suggested_path, repository=REPOSITORY, **expected,
                      immutable_git_blob=True, path_is_manifest_locator_not_created_tree=True)
        self.parts[key] = result
        self.unique_bytes += len(raw)
        return dict(result)
    def logical(self, name, raw, kind, force_base64=False):
        relative(name)
        need(type(raw) is bytes and len(raw) <= LIMITS["selected_member_bytes"],
             "one_complete_logical_original_at_most32MiB")
        original = identity(raw)
        force_base64 = (force_base64 or b"\0" in raw or raw.startswith(b"\x7fELF")
                        or PurePosixPath(name).suffix in (".bin", ".gz", ".zip", ".whl", ".o", ".elf", ".so"))
        try:
            raw.decode("utf-8", errors="strict")
            encoded, encoding = ((base64.b64encode(raw), "base64") if force_base64 else (raw, "utf-8"))
        except UnicodeDecodeError:
            encoded, encoding = base64.b64encode(raw), "base64"
        encoded_identity = identity(encoded)
        rows = []
        start = 0
        while start < len(encoded) or not rows:
            self.clock.check()
            end = min(len(encoded), start + LIMITS["part_bytes"])
            if encoding == "utf-8" and end < len(encoded):
                while end > start and encoded[end] & 0xc0 == 0x80:
                    end -= 1
            need(end > start or len(encoded) == 0, "whole_UTF8_part_boundary_progress")
            piece = encoded[start:end]
            piece.decode("utf-8", errors="strict")
            suggested = PROGRAM_PATH.rsplit("/", 1)[0] + "/recovered-parts/" + \
                original["blob_sha"] + "-" + encoding.replace("-", "") + \
                "/part-%04d.utf8" % len(rows)
            physical = self.physical(piece, suggested)
            rows.append(dict(index=len(rows), encoded_offset=start,
                             encoded_bytes=len(piece), physical=physical))
            start = end
            if start == len(encoded):
                break
        need(start == len(encoded)
             and sum(row["encoded_bytes"] for row in rows) == len(encoded),
             "complete_logical_file_without_omitted_suffix")
        # The independent reader concatenates physical bytes, checks encoded_identity,
        # and only then decodes canonical base64 when encoding is base64.
        result = dict(logical_path=name, kind=kind, original_identity=original,
                      encoding=encoding, encoded_identity=encoded_identity,
                      parts=rows, original_bytes_not_reserialized=True)
        self.logical_files.append(result)
        return result
    def audit(self):
        return dict(unique_physical_blobs=len(self.parts), unique_physical_bytes=self.unique_bytes,
                    minimum_Git_request_interval_seconds=LIMITS["git_interval_seconds"],
                    every_part_POST_then_complete_GET_three_identity=True,
                    writes_only_this_repository_git_blobs=True,
                    commit_tree_ref_or_workflow_writes=0,
                    part_bytes_limit=LIMITS["part_bytes"])

def no_links(path):
    path = Path(path)
    for current in (path, *path.parents):
        need(not current.is_symlink(), "no_symlink_in_local_path")
    return path

def bootstrap(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.flags.dont_write_bytecode == 1
         and sys.flags.ignore_environment == 1,
         "actual_CPython312_I_S_B_Linux_recovery_process")
    context = {key: os.environ.get(key) for key in PUBLIC_CONTEXT}
    need(all(type(value) is str and value != "" for value in context.values())
         and context["GITHUB_REPOSITORY"] == REPOSITORY
         and context["GITHUB_SERVER_URL"] == "https://github.com"
         and context["GITHUB_JOB"] == "recover-power-artifact"
         and context["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch")
         and re.fullmatch(r"[1-9][0-9]*", context["GITHUB_RUN_ID"]) is not None
         and re.fullmatch(r"[1-9][0-9]*", context["GITHUB_RUN_ATTEMPT"]) is not None
         and HEX40.fullmatch(context["GITHUB_SHA"]) is not None,
         "real_current_recovery_job_context_not_original_job_impersonation")
    repository = no_links(Path(args.repository).absolute())
    workspace = no_links(Path(os.environ.get("GITHUB_WORKSPACE", "")).absolute())
    temporary = no_links(Path(os.environ.get("RUNNER_TEMP", "")).absolute())
    need(repository == workspace and repository.is_dir() and temporary.is_dir()
         and str(repository) == os.environ.get("GITHUB_WORKSPACE")
         and str(temporary) == os.environ.get("RUNNER_TEMP")
         and not temporary.is_relative_to(repository), "real_workspace_and_independent_RUNNER_TEMP")
    request_path = no_links(Path(args.request).absolute())
    need(request_path == repository / REQUEST_PATH and HEX64.fullmatch(args.request_sha256) is not None,
         "one_fixed_request_path_and_external_SHA256")
    request_raw, request_fact = read_plain(request_path, LIMITS["selected_member_bytes"])
    need(request_fact["sha256"] == args.request_sha256, "entire_request_external_SHA256")
    request = decode(request_raw)
    need(set(request) == {"schema", "repository", "target", "artifact", "program",
                         "sources", "transport_limits", "purpose"}
         and request["schema"] == SCHEMA + ".request"
         and request["repository"] == REPOSITORY
         and same(request["target"], TARGET) and same(request["artifact"], ARTIFACT)
         and same(request["sources"], FIXED_SOURCES)
         and same(request["transport_limits"], LIMITS)
         and request["purpose"] == "Recover original fixed Power evidence only; execute no original tests.",
         "complete_fixed_request_keys_and_authorities")
    program_pin = request["program"]
    need(set(program_pin) == {"path", "blob_sha", "bytes", "sha256"}
         and program_pin["path"] == PROGRAM_PATH
         and Path(__file__).absolute() == repository / PROGRAM_PATH,
         "request_binds_actual_recovery_program")
    _, program_fact = read_plain(no_links(repository / PROGRAM_PATH),
                                 LIMITS["selected_member_bytes"], program_pin)
    sources, source_facts = {}, {}
    for role, pin in FIXED_SOURCES.items():
        path = no_links(repository / Path(*relative(pin["path"]).parts))
        need(path.is_relative_to(repository), "fixed_source_inside_checkout")
        raw, fact = read_plain(path, LIMITS["selected_member_bytes"], pin)
        sources[role], source_facts[role] = decode(raw), fact
    selection = sources["selection"]
    need(selection["archive_layout"]["declared_common_physical_parent"] == "/home/runner/work/_temp"
         and same({key: selection["new_power_artifact_metadata_supplied_by_root"][key]
                   for key in ("id", "name", "bytes", "sha256")}, ARTIFACT)
         and same(sources["functional_input"]["cases"], FIXED_SOURCES["cases"]),
         "fixed_selection_new_artifact_and_original_cases")
    roots = selection["archive_layout"]["expected_upload_roots"]
    need(type(roots) is list and len(roots) == 12 and roots == sorted(set(roots))
         and all(len(relative(root).parts) == 1 for root in roots),
         "exact_twelve_original_upload_roots")
    scope = no_links(Path(args.output).absolute())
    expected_scope = temporary / ("heptatorch-power-artifact-recovery-%s-%s" % (
        context["GITHUB_RUN_ID"], context["GITHUB_RUN_ATTEMPT"]))
    need(scope == expected_scope and not scope.exists() and not scope.is_relative_to(repository),
         "fresh_separate_current_recovery_scope")
    need(shutil.disk_usage(temporary).free >= ARTIFACT["bytes"]
         + LIMITS["selected_total_bytes"] + LIMITS["minimum_free_disk_extra_bytes"],
         "disk_space_for_complete_archive_and_bounded_originals")
    scope.mkdir(mode=0o700)
    return dict(repository=repository, scope=scope, context=context, request=request,
                request_fact=request_fact, program_fact=program_fact,
                source_facts=source_facts, sources=sources, roots=roots)

def stable_inputs(bound):
    for fact in [bound["request_fact"], bound["program_fact"], *bound["source_facts"].values()]:
        _, reread = read_plain(no_links(Path(fact["path"])), LIMITS["selected_member_bytes"], fact)
        need(same(reread["physical"], fact["physical"]), "all_fixed_input_files_unchanged")


def safe_failure(error):
    code = str(error) if type(error) in (RecoveryFailure, DeadlineExpired) else None
    if code is not None and re.fullmatch(r"[A-Za-z0-9_]+", code) is None:
        code = "nonpublic_exception_detail_omitted"
    frames = [dict(file=frame.filename, line=frame.lineno, function=frame.name)
              for frame in traceback.extract_tb(error.__traceback__)]
    return dict(type=type(error).__name__, code=code, traceback_locations=frames,
                exception_message_and_locals_omitted=True)

def publish_originals(store, expansion, metadata_facts, publisher):
    logical = []
    for name in sorted(store.saved):
        row = store.saved[name]
        published = publisher.logical(name, store.raw(name), "original-ZIP-member")
        need(same(published["original_identity"], row["original_identity"]),
             "published_member_is_whole_original")
        logical.append(dict(**row, admission_sources=store.wanted[name]["sources"],
                            published=published))
    owner_raw = []
    for owner in expansion["Owner_carriers"]:
        raw, fact = read_plain(Path(owner["raw_recovered_path"]),
                              LIMITS["owner_raw_member_bytes"], owner["raw_identity"])
        need(same(fact["physical"], owner["raw_recovered_physical"]),
             "whole_derived_Owner_original_stable")
        name = "derived-owner-raw/" + owner["raw_identity"]["sha256"] + ".bin"
        published = publisher.logical(name, raw, "original-Owner-raw-from-fixed-gzip", force_base64=True)
        owner_raw.append(dict(**owner, published_original_raw=published))
    metadata = {}
    for name in ("run", "jobs", "job", "artifact"):
        fact = metadata_facts[name]
        raw, current = read_plain(Path(fact["path"]), LIMITS["api_response_bytes"], fact)
        need(same(current["physical"], fact["physical"]), "whole_original_API_metadata_stable")
        metadata[name] = dict(fact=fact, published=publisher.logical(
            "recovery-metadata/" + name + ".json", raw, "new-original-GitHub-API-response"))
    return logical, owner_raw, metadata

def run_recovery(args, token):
    clock = Clock()
    bound, network, store, publisher = None, None, None, None
    metadata_facts, metadata_binding, archive_fact, expansion = None, None, None, None
    state = dict(stage="bootstrap", complete=False)
    failure = None
    receipt = None
    try:
        bound = bootstrap(args)
        network = Network(token, clock)
        state["stage"] = "fixed-original-metadata"
        with clock.stage(state["stage"], LIMITS["metadata_seconds"]):
            values, metadata_facts = network.metadata(bound["scope"] / "metadata")
            metadata_binding = bind_metadata(values)
        state["stage"] = "one-complete-new-artifact-download"
        with clock.stage(state["stage"], LIMITS["download_seconds"]):
            archive_fact = network.download_once(bound["scope"] / "artifact.zip")
        state["stage"] = "whole-ZIP-CRC-and-original-report-rosters"
        with clock.stage(state["stage"], LIMITS["zip_restore_seconds"]):
            archive_path = Path(archive_fact["path"])
            with os.fdopen(os.open(archive_path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)), "rb") as archive_file:
                before = os.fstat(archive_file.fileno())
                need(same(stat_value(before), archive_fact["physical"]),
                     "same_complete_downloaded_archive_opened")
                with zipfile.ZipFile(archive_file, mode="r") as archive:
                    store = RecoveryStore(archive, bound["scope"], bound["roots"], clock)
                    roles, missing = seed_selection(store, bound["sources"]["selection"])
                    expansion = restore_original_rosters(
                        store, roles, bound["sources"]["selection"],
                        bound["sources"]["functional_input"], bound["sources"]["cases"])
                    store.verify_every_crc()
                    after = os.fstat(archive_file.fileno())
                    need(same(stat_value(before), stat_value(after)),
                         "entire_fixed_archive_stable_through_all_member_reads")
            stable_inputs(bound)
        state["stage"] = "immutable-Git-blob-original-byte-publication"
        with clock.stage(state["stage"], LIMITS["publication_seconds"]):
            publisher = BlobPublisher(network, clock)
            logical, owner_raw, metadata = publish_originals(
                store, expansion, metadata_facts, publisher)
            stable_inputs(bound)
            manifest = dict(
                schema=SCHEMA + ".manifest", status="COMPLETE_FIXED_ORIGINAL_BYTES_RECOVERED",
                complete=True, original_target=dict(TARGET), original_artifact=dict(ARTIFACT),
                metadata_binding=metadata_binding, original_API_metadata=metadata,
                original_archive=archive_fact, current_recovery_context=bound["context"],
                current_recovery_process=dict(
                    pid=os.getpid(), ppid=os.getppid(), executable=sys.executable,
                    python_version=sys.version, isolated=sys.flags.isolated,
                    no_site=sys.flags.no_site, dont_write_bytecode=sys.flags.dont_write_bytecode,
                    ignore_environment=sys.flags.ignore_environment),
                request=bound["request_fact"], recovery_program=bound["program_fact"],
                fixed_source_inputs=bound["source_facts"], original_role_selection=FIXED_SOURCES["selection"],
                archive_audit=store.audit(), original_missing_roles=missing,
                original_role_count=415, original_existing_role_count=403,
                extra_outer_original_files=3, restored_original_files=logical,
                report_driven_expansion=expansion, complete_original_Owner_raw_files=owner_raw,
                all_selected_and_Owner_original_bytes=store.selected_bytes + expansion["unique_Owner_raw_bytes"],
                transport_limits=dict(LIMITS), immutable_payload_audit=publisher.audit(),
                HTTP_journal_before_manifest_publication=list(network.records),
                storage_contract=dict(
                    repository=REPOSITORY, physical_parts_are_complete_UTF8=True,
                    binary_encoding="canonical-base64",
                    every_original_has_separate_original_and_encoded_three_identity=True,
                    each_part_at_most_bytes=LIMITS["part_bytes"],
                    path_fields_are_manifest_locators_not_Git_tree_publication=True,
                    only_immutable_blobs_created=True, commits_trees_refs_created=False),
                scope=dict(original_SOURCE_executed=False, original_Torch_executed=False,
                           original_HIA_executed=False, original_tests_rerun=False,
                           new_test_cases=0, original_execution_limits_changed=False,
                           original_frames_reexecuted=False, Owner_memory_semantics_replayed=False,
                           native_numeric_qualification=False, full_PyTorch_qualification=False,
                           old_CPU_artifact_requested=False, Actions_logs_requested=False))
            manifest_raw = encode(manifest)
            manifest_fact = write_new(bound["scope"] / "MANIFEST.json", manifest_raw)
            manifest_publication = publisher.logical(
                "MANIFEST.json", manifest_raw, "complete-original-byte-recovery-manifest")
            need(same(manifest_publication["original_identity"], pin3(manifest_fact)),
                 "whole_manifest_three_identity")
            stable_inputs(bound)
            clock.check()
            receipt = dict(
                schema=SCHEMA + ".receipt", status="PASS_FIXED_POWER_ARTIFACT_EVIDENCE_RECOVERY",
                complete=True, original_target=dict(TARGET), original_artifact=dict(ARTIFACT),
                current_recovery_context=bound["context"], request=pin3(bound["request_fact"]),
                program=pin3(bound["program_fact"]), manifest=manifest_publication,
                original_roles_recovered=403, additional_outer_original_files=3,
                selected_original_files=len(store.saved), original_case_recipes=37,
                original_native_call_records=111, original_reference_before_actual_files=222,
                unique_Owner_files=expansion["unique_Owner_files"],
                selected_and_Owner_bytes=manifest["all_selected_and_Owner_original_bytes"],
                archive_download_body_requests=network.download_body_requests,
                archive_complete_size_and_SHA256_verified=True,
                all_ZIP_member_CRC_and_size_verified=True,
                immutable_publication=publisher.audit(), original_files_retained=True,
                original_execution_repeated=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False, elapsed_seconds=time.monotonic() - clock.started)
            need(len(encode(receipt)) <= LIMITS["receipt_bytes"], "bounded_complete_manifest_receipt")
            state.update(stage="complete", complete=True)
    except BaseException as error:
        failure = safe_failure(error)
    finally:
        elapsed = time.monotonic() - clock.started
        clock.close()
    final_clock = Clock(LIMITS["failure_finalize_seconds"])
    try:
        if failure is not None:
            # This is a separate, bounded failure-retention phase. It never resumes
            # the expired download, extraction, validation or normal publication.
            partial = dict(
                schema=SCHEMA + ".failure", complete=False, original_target=dict(TARGET),
                original_artifact=dict(ARTIFACT), phase_state=state, primary_failure=failure,
                elapsed_seconds=elapsed, current_recovery_context=None if bound is None else bound["context"],
                request=None if bound is None else bound["request_fact"],
                metadata_binding=metadata_binding, metadata_files=metadata_facts,
                downloaded_archive=archive_fact, archive_audit=None if store is None else store.audit(),
                restored_complete_file_facts=[] if store is None else list(store.saved.values()),
                already_published_complete_logical_files=[] if publisher is None else list(publisher.logical_files),
                already_published_verified_physical_parts=[] if publisher is None else list(publisher.parts.values()),
                HTTP_journal=[] if network is None else list(network.records),
                archive_download_body_requests=0 if network is None else network.download_body_requests,
                native_numeric_qualification=False, full_PyTorch_qualification=False,
                no_failed_or_partial_original_is_marked_complete=True)
            receipt = dict(
                schema=SCHEMA + ".receipt", status="FAIL_FIXED_POWER_ARTIFACT_EVIDENCE_RECOVERY",
                complete=False, original_target=dict(TARGET), original_artifact=dict(ARTIFACT),
                phase_state=state, primary_failure=failure, failure_manifest=None,
                archive_download_body_requests=0 if network is None else network.download_body_requests,
                immutable_partial_blobs=0 if publisher is None else len(publisher.parts),
                original_execution_repeated=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)
            if bound is not None:
                try:
                    partial_raw = encode(partial)
                    fact = write_new(bound["scope"] / "FAILURE.json", partial_raw)
                    receipt["local_failure_identity"] = pin3(fact)
                    if network is not None:
                        network.clock = final_clock
                        failure_publisher = BlobPublisher(network, final_clock)
                        if publisher is not None:
                            failure_publisher.parts = dict(publisher.parts)
                            failure_publisher.unique_bytes = publisher.unique_bytes
                        receipt["failure_manifest"] = failure_publisher.logical(
                            "FAILURE.json", partial_raw, "complete-failure-retention-manifest")
                except BaseException as retention_error:
                    receipt["failure_retention_error"] = safe_failure(retention_error)
        if network is not None:
            network.token = ""
        if bound is not None:
            try:
                replace_small(bound["scope"] / "RECEIPT.json", encode(receipt))
            except BaseException as receipt_error:
                receipt["complete"] = False
                receipt["status"] = "FAIL_FIXED_POWER_ARTIFACT_EVIDENCE_RECOVERY"
                receipt["receipt_retention_error"] = safe_failure(receipt_error)
        need(type(receipt) is dict and len(encode(receipt)) <= LIMITS["receipt_bytes"],
             "small_final_public_receipt")
        return receipt
    finally:
        final_clock.close()

def main():
    # The token is removed before any subprocess-free recovery work or public context capture.
    token = os.environ.pop("GITHUB_TOKEN", "")
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--request", required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    receipt = run_recovery(args, token)
    token = ""
    text = encode(receipt)
    need(len(text) <= LIMITS["receipt_bytes"] <= LIMITS["console_bytes"],
         "single_small_terminal_receipt")
    sys.stdout.write(text.decode("utf-8"))
    sys.stdout.flush()
    return 0 if receipt["complete"] is True else 1

if __name__ == "__main__":
    raise SystemExit(main())
