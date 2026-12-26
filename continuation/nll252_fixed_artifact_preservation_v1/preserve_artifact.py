#!/usr/bin/env python3
"""One fixed Control artifact: preserve bytes only; execute no recovered code."""
import argparse
import base64
import contextlib
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import ssl
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

FIXED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","target":{"run_id":51854646639,"job_id":160315310151,"run_attempt":1,"head_sha":"cd4adaa41fc2beef457808b97828b4003c0c4d51","branch":"hia/continuation-20261215","workflow_path":".github/workflows/hia-nll252-control-source-extraction.yml","job_name":"source-control-extraction","conclusion":"failure","workflow_name":"HIA NLL original control source extraction"},"artifact":{"id":17881670740,"name":"nll252-control-source-51854646639-1","bytes":465349,"sha256":"bc4d628e76d0ea468742efe2c63070041b541d5a330f43d999c6209d8a0caa3e"},"original_transport":{"path":"continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/root-original-plain-readback-v1/bodies/11-TRANSPORT.json/0000.utf8.txt","blob_sha":"2a2da3b76439adfbb7cd2513bd8160b42ee5f224","bytes":6353,"sha256":"793b6512806ee5828aef87c2232e2bfcd7f7495c9700726ffb5146ca319b9ec1"},"original_emitter":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py","blob_sha":"64e56fb15d933d104233e480540e03350797e108","bytes":17618,"sha256":"f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"},"expected_files":[{"path":"TRANSPORT.json","blob_sha":"2a2da3b76439adfbb7cd2513bd8160b42ee5f224","bytes":6353,"sha256":"793b6512806ee5828aef87c2232e2bfcd7f7495c9700726ffb5146ca319b9ec1"},{"path":"diagnostics/ADMISSION.json","blob_sha":"ed32a4f39d4d0dcf0883c68955573d57a1e23787","bytes":17516,"sha256":"58c314373b42d7f46534d5ebdfeb7de19e0201c0b1c0b11f0d1d27d7863569e9"},{"path":"diagnostics/SUPERVISION.json","blob_sha":"a87cb9f3ba1cbf12c37b0483ccfe3a6ed6e38cbe","bytes":2936,"sha256":"f0784a711060f3a40041db9a571c8679625bba8fc228bc27826c7a3280d2dfe2"},{"path":"diagnostics/extractor.stderr","blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{"path":"diagnostics/extractor.stdout","blob_sha":"cf59e46dcfaffe1c7651f32c39b27b4bac8f2763","bytes":352,"sha256":"e140da6b896f0230157e64306a75475c0a727f866ef13fcc099dc41af5f5a10d"},{"path":"selected/EXTRACTION.json","blob_sha":"cd404edef868ce49ddc7aecb7fdbffff75a2e23b","bytes":80828,"sha256":"5c8bfe8fedaf0feff2193f25f430bf64d05e953c8a3c6a79027bfe1fe83a81a2"},{"path":"selected/QUALIFICATION_INDEX.json","blob_sha":"7eb4d0b6e6566902ab491d2cb87760ef6b06aad3","bytes":5571,"sha256":"5701b34aab02c58e1c7766fb1c917109c2a40155e5625cf198f4a5a98788bba2"},{"path":"selected/SOURCE_METADATA.json","blob_sha":"90d1c347ca3591df10217d2b6157bd9b02ed3c3a","bytes":2608709,"sha256":"99055c95d1adc82c5822e9f4f90db49a5952bdf0c980c1fff1701986a3e9c6e0"},{"path":"selected/controls/CONTROL_SEMANTIC_LOCK.json","blob_sha":"cf6bd6885f2be850f3e8ba0b30e65f9075ed13c4","bytes":275874,"sha256":"cc95411fbaee935c1f00cfc3143a3239184fbb71c4ec65a9895234ff08496234"},{"path":"selected/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},{"path":"selected/controls/comparator.py","blob_sha":"940be8fbbba9eb0cd87d248145a7f1d0d5b4f3d9","bytes":3279,"sha256":"5d1b0d0ee8ef12d32259c05d891f17409c853344dd7a96efb521032f6603f05c"},{"path":"selected/controls/worker.py","blob_sha":"8684cb5d211d521802e6dad4088b57e7b5c7c726","bytes":10564,"sha256":"e0dfde0c2f167045fdcbd330e326f86f51cce6477b89b47e00c2c8aca395c4d8"}],"limits":{"physical_part_bytes":400000,"packet_and_console_bytes":2097152,"API_response_bytes":2097152,"stream_block_bytes":65536,"work_seconds":1200,"socket_seconds":30,"storage_redirects":4,"original_file_count":12,"original_total_bytes":3288626}}''')
LIMITS = json.loads(r'''{"selected_member_bytes":2608709,"selected_total_bytes":3288626,"max_zip_members":15,"max_zip_uncompressed_bytes":3288626,"max_selected_files":12,"stream_block_bytes":65536,"socket_seconds":30,"work_seconds":1200,"part_bytes":400000,"receipt_bytes":65536,"api_response_bytes":2097152}''')
REPOSITORY = FIXED["repository"]
TARGET, ARTIFACT = FIXED["target"], FIXED["artifact"]
PROGRAM_PATH = "continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py"
INPUT_PATH = "continuation/nll252_fixed_artifact_preservation_v1/input.json"
SCHEMA = "heptatorch.fixed-control-artifact-original-preservation.v1"
PREFIX = "OWNED_LEAF"
LIMIT = 2*1024*1024
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
STAT_FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")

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
def packet(kind,value):
    return (PREFIX+"-"+kind+" "+json.dumps(value,sort_keys=True,allow_nan=False)+"\n").encode("ascii")

def whole_file_packets(role, raw, identity):
    need(type(raw) is bytes and len(raw) <= LIMIT,
         "complete original payload within original buffering bound")
    observed = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    need(observed == identity, "complete original bytes and original three identities")

    def frame(payload, compressed_identity=None):
        parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b""]
        header = dict(role=role, identity=identity, parts=len(parts))
        if compressed_identity is not None:
            header.update(encoding="gzip", encoded_identity=compressed_identity,
                          compression_level=9, gzip_mtime=0)
        lines = [packet("COMPLETE", header)]
        for ordinal, part in enumerate(parts):
            lines.append(packet("PART", dict(role=role, index=ordinal, bytes=len(part),
                sha256=hashlib.sha256(part).hexdigest(),
                base64=base64.b64encode(part).decode("ascii"))))
        return b"".join(lines)

    original = frame(raw)
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == raw,
         "whole gzip encoding reverses to every complete original byte")
    compressed_identity = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(compressed)).encode() + b"\0" + compressed).hexdigest(),
        bytes=len(compressed), sha256=hashlib.sha256(compressed).hexdigest())
    if len(compressed) <= LIMIT:
        candidate = frame(compressed, compressed_identity)
        if len(candidate) < len(original):
            return candidate
    return original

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
        self.token, self.clock = token, clock
        self.records = []
        self.download_body_requests = self.downloaded_bytes = self.archive_requests = 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    def api_response(self, method, path):
        need(method == "GET" and path in api_paths().values(), "fixed_readonly_API")
        if path == api_paths()["archive"]:
            need(self.archive_requests == 0, "unique_archive_endpoint_no_retry")
            self.archive_requests += 1
        self.clock.check()
        request = urllib.request.Request("https://api.github.com"+path, method="GET", headers={
            "Accept":"application/vnd.github+json", "Accept-Encoding":"identity",
            "User-Agent":"HeptaTorch-fixed-Control-original-preservation",
            "X-GitHub-Api-Version":"2022-11-28", "Authorization":"Bearer "+self.token})
        try:
            response = self.opener.open(request, timeout=min(LIMITS["socket_seconds"],self.clock.remaining()))
        except urllib.error.HTTPError as error:
            response = error
        record = dict(method="GET",api_path=path,authorization_host="api.github.com",
                      status=response.status,complete=False)
        self.records.append(record)
        return response, record
    def api_json(self, path):
        response,record = self.api_response("GET",path)
        with response:
            need(response.status == 200
                 and response.headers.get("Content-Encoding","identity") == "identity", "metadata_status_encoding")
            raw = response.read(LIMITS["api_response_bytes"]+1)
            need(len(raw) <= LIMITS["api_response_bytes"], "complete_metadata_bound")
        self.clock.check()
        value = decode(raw)
        record.update(complete=True,response_identity=identity(raw))
        return value,raw
    def metadata(self, scope):
        values,rows = {},[]
        for kind in ("run","jobs","job","artifact"):
            value,raw = self.api_json(api_paths()[kind])
            fact = write_new(scope/"metadata"/(kind+".json"),raw)
            values[kind] = value
            rows.append((kind,raw,fact))
        return values,rows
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
            "User-Agent": "HeptaTorch-fixed-Control-original-preservation",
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
             "selected_original_fixed_size")
        if name in self.wanted:
            need(same(self.wanted[name]["identity"], expected), "same_member_same_three_identity")
            if source not in self.wanted[name]["sources"]:
                self.wanted[name]["sources"].append(source)
            return
        need(len(self.wanted) < LIMITS["max_selected_files"], "bounded_selected_file_count")
        self.selected_bytes += expected["bytes"]
        need(self.selected_bytes <= LIMITS["selected_total_bytes"],
             "selected_total_fixed_bound")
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

def bind_control_metadata(values):
    need(set(values) == {"run", "jobs", "job", "artifact"}, "four_complete_API_records")
    run, jobs, job, artifact = (values[k] for k in ("run", "jobs", "job", "artifact"))
    need(type(run["id"]) is int and run["id"] == TARGET["run_id"]
         and type(run["run_attempt"]) is int and run["run_attempt"] == TARGET["run_attempt"]
         and run["head_sha"] == TARGET["head_sha"] and run["head_branch"] == TARGET["branch"]
         and run["name"] == TARGET["workflow_name"] and run["status"] == "completed"
         and run["conclusion"] == "failure" and run["event"] == "push",
         "exact_failed_target_run_attempt")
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
         and job["conclusion"] == "failure", "fixed_failed_original_job")
    need(type(artifact["id"]) is int and artifact["id"] == ARTIFACT["id"]
         and artifact["name"] == ARTIFACT["name"] and artifact["expired"] is False
         and type(artifact["size_in_bytes"]) is int and artifact["size_in_bytes"] == ARTIFACT["bytes"]
         and artifact["digest"] == "sha256:" + ARTIFACT["sha256"],
         "fixed_new_Control_artifact_size_digest_and_liveness")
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
         "artifact_within_failed_original_attempt")
    return dict(repository=REPOSITORY, **TARGET, artifact=dict(ARTIFACT),
                metadata_only_does_not_grant_numerical_qualification=True)

def no_links(path):
    path = Path(path).absolute()
    for item in [*reversed(path.parents),path]:
        need(not item.is_symlink(), "no_symlink_path")
    return path

def bind(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.flags.dont_write_bytecode == 1,
         "actual_CPython312_I_S_B")
    keys = ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT",
            "GITHUB_JOB","GITHUB_EVENT_NAME","GITHUB_WORKSPACE")
    context = {k:os.environ.get(k) for k in keys}
    need(context["GITHUB_REPOSITORY"] == REPOSITORY
         and HEX40.fullmatch(context["GITHUB_SHA"] or "") is not None
         and all(re.fullmatch(r"[1-9][0-9]*",context[k] or "") is not None
                 for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
         and context["GITHUB_JOB"] == "preserve-fixed-control-artifact"
         and context["GITHUB_EVENT_NAME"] in ("push","workflow_dispatch"),
         "real_new_preservation_job_context")
    workspace = no_links(context["GITHUB_WORKSPACE"])
    repository = no_links(args.repository)
    need(repository == workspace/"preservation-package" and repository.is_dir(), "new_checkout_path")
    input_path = no_links(args.input)
    need(input_path == repository/INPUT_PATH, "fixed_input_path")
    raw,input_fact = read_plain(input_path,LIMIT)
    need(HEX64.fullmatch(args.input_sha256) is not None
         and input_fact["sha256"] == args.input_sha256, "external_input_identity")
    inp = decode(raw)
    boundary = dict(old_console_failure_unchanged=True,original_executables_never_run=True,
                    native_numeric_SOURCE_PyTorch_qualification=False)
    need(set(inp) == {"schema","fixed","limits","program","qualification_boundary"}
         and inp["schema"] == SCHEMA+".input" and same(inp["fixed"],FIXED)
         and same(inp["limits"],LIMITS) and same(inp["qualification_boundary"],boundary),
         "entire_fixed_input")
    need(inp["program"]["path"] == PROGRAM_PATH
         and no_links(__file__) == repository/PROGRAM_PATH, "actual_fixed_program")
    _,program_fact = read_plain(repository/PROGRAM_PATH,LIMIT,inp["program"])
    facts,source = [input_fact,program_fact],{}
    for role in ("original_transport","original_emitter"):
        pin = FIXED[role]
        raw,fact = read_plain(no_links(repository/pin["path"]),LIMIT,pin)
        source[role] = raw
        facts.append(fact)
    transport = decode(source["original_transport"])
    need(transport["status"] == "FAIL_SOURCE_RETURN"
         and transport["source_extraction_complete"] is True
         and transport["console_complete"] is False
         and transport["original_whole_file_packet_limit_bytes"] == LIMIT,
         "unchanged_original_failed_console")
    expected = [dict(path=k,**pin3(v["identity"])) for k,v in transport["files"].items()]
    expected.append(dict(path="TRANSPORT.json",**pin3(FIXED["original_transport"])))
    need(same(sorted(expected,key=lambda r:r["path"]),FIXED["expected_files"])
         and len(expected) == 12 and sum(r["bytes"] for r in expected) == 3288626,
         "all12_original_identities_from_complete_TRANSPORT")
    scope = no_links(args.output)
    expected_scope = workspace/("fixed-control-artifact-preservation-%s-%s"%
                               (context["GITHUB_RUN_ID"],context["GITHUB_RUN_ATTEMPT"]))
    need(scope == expected_scope and not scope.exists(), "fresh_preservation_scope")
    scope.mkdir(mode=0o700)
    return dict(scope=scope,context=context,facts=facts,source=source)

def stable_inputs(bound):
    for fact in bound["facts"]:
        _,again = read_plain(no_links(fact["path"]),LIMIT,fact)
        need(same(again["physical"],fact["physical"]), "fixed_input_stable")

def validate_zip(path,scope,expected_rows,expected_archive,clock):
    """Internal checker; production arguments are bound to this artifact only."""
    raw,archive_fact = read_plain(path,ARTIFACT["bytes"])
    need(len(raw) == expected_archive["bytes"]
         and archive_fact["sha256"] == expected_archive["sha256"], "whole_archive_identity")
    expected = {r["path"]:pin3(r) for r in expected_rows}
    need(len(expected) == len(expected_rows), "complete_unique_expected_roster")
    roots,allowed_dirs = set(),set()
    for name in expected:
        p = relative(name)
        roots.add(p.parts[0])
        for ancestor in p.parents:
            if str(ancestor) != ".":
                need(str(ancestor) not in expected, "no_expected_file_ancestor")
                allowed_dirs.add(str(ancestor))
    with os.fdopen(os.open(path,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)),"rb") as file:
        before = stat_value(os.fstat(file.fileno()))
        need(same(before,archive_fact["physical"]), "same_archive_open")
        with zipfile.ZipFile(file,mode="r") as archive:
            store = RecoveryStore(archive,scope,roots,clock)
            need(set(store.files) == set(expected) and store.directories <= allowed_dirs,
                 "exact_fixed12_files_and_only_parent_directories")
            for name in sorted(expected):
                store.add(name,expected[name],"original_saved_TRANSPORT")
            store.restore_all()
            store.verify_every_crc()
            audit = store.audit()
            rows = [dict(store.saved[name]) for name in sorted(store.saved)]
        after = stat_value(os.fstat(file.fileno()))
    need(same(before,after), "whole_archive_stable_after_all_member_reads")
    return dict(archive=archive_fact,audit=audit,originals=rows)

class LocalParts:
    def __init__(self,scope,clock):
        self.scope,self.clock = scope,clock
        self.parts = {}
    def physical(self,raw):
        self.clock.check()
        need(type(raw) is bytes and len(raw) <= LIMITS["part_bytes"], "physical_part_bound")
        raw.decode("utf-8")
        got = identity(raw)
        name = "parts/"+got["blob_sha"]+".utf8"
        if name in self.parts:
            old = self.parts[name]
            need(same(old["identity"],got),"same_part_three_identity")
            reread,_ = read_plain(self.scope/name,LIMITS["part_bytes"],got)
            need(reread == raw, "same_complete_part_bytes")
            return dict(old)
        fact = write_new(self.scope/name,raw)
        row = dict(path=name,identity=got,physical=fact["physical"])
        self.parts[name] = row
        return dict(row)
    def logical(self,name,raw):
        relative(name)
        need(type(raw) is bytes and len(raw) <= LIMITS["selected_member_bytes"],
             "complete_logical_bound")
        try:
            raw.decode("utf-8")
            encoded,encoding = (base64.b64encode(raw),"base64") if b"\0" in raw else (raw,"utf-8")
        except UnicodeDecodeError:
            encoded,encoding = base64.b64encode(raw),"base64"
        rows,start = [],0
        while start < len(encoded) or not rows:
            end = min(len(encoded),start+LIMITS["part_bytes"])
            if encoding == "utf-8" and end < len(encoded):
                while end > start and encoded[end] & 0xc0 == 0x80:
                    end -= 1
            need(end > start or not encoded, "complete_part_progress")
            physical = self.physical(encoded[start:end])
            rows.append(dict(index=len(rows),encoded_offset=start,encoded_bytes=end-start,physical=physical))
            start = end
            if start == len(encoded):
                break
        need(sum(r["encoded_bytes"] for r in rows) == len(encoded), "complete_encoded_parts")
        return dict(logical_path=name,original_identity=identity(raw),encoding=encoding,
                    encoded_identity=identity(encoded),parts=rows,original_bytes_not_reserialized=True)

def failure_packet(value):
    raw = encode(value)
    need(len(raw) <= LIMITS["receipt_bytes"], "bounded_failure_receipt")
    packet_bytes = whole_file_packets("fixed-control-artifact/FAILURE.json",raw,identity(raw))
    need(len(packet_bytes) <= LIMIT, "bounded_complete_failure")
    return raw,packet_bytes

def run(args,clock,state):
    bound = bind(args)
    state["scope"] = bound["scope"]
    scope = bound["scope"]
    network = Network(os.environ.pop("GITHUB_TOKEN",None),clock)
    values,metadata = network.metadata(scope)
    metadata_binding = bind_control_metadata(values)
    archive_fact = network.download_once(scope/"original-artifact.zip")
    restored = validate_zip(scope/"original-artifact.zip",scope,FIXED["expected_files"],ARTIFACT,clock)
    need(same(pin3(restored["archive"]),pin3(archive_fact)), "same_verified_archive")
    saved_transport,_ = read_plain(scope/"selected"/"TRANSPORT.json",LIMIT,FIXED["original_transport"])
    need(saved_transport == bound["source"]["original_transport"], "exact_saved_TRANSPORT_bytes")
    local = LocalParts(scope,clock)
    originals,API = [],[]
    for row in restored["originals"]:
        raw,_ = read_plain(Path(row["recovered_path"]),row["original_identity"]["bytes"],row["original_identity"])
        originals.append(local.logical(row["zip_member"],raw))
    for kind,raw,fact in metadata:
        API.append(local.logical("metadata/"+kind+".json",raw))
    stable_inputs(bound)
    manifest = dict(schema=SCHEMA+".manifest",status="ALL_TWELVE_ORIGINAL_BYTES_VERIFIED",
        original_target=TARGET,original_artifact=ARTIFACT,original_transport=FIXED["original_transport"],
        current_context=bound["context"],fixed_inputs=bound["facts"],metadata_binding=metadata_binding,
        archive=archive_fact,ZIP_audit=restored,original_files=originals,
        original_file_count=12,original_bytes=3288626,complete_API_records=API,
        physical_parts=list(local.parts.values()),HTTP_journal=network.records,
        archive_endpoint_requests=network.archive_requests,archive_body_requests=network.download_body_requests,
        storage=dict(physical_part_bytes=400000,complete_local_parts=True,Git_blobs_already_created=False,
                     original_bytes_not_reserialized=True,binary_encoding="canonical-base64"),
        qualification=dict(old_console_status="FAIL_SOURCE_RETURN",old_console_2MiB_gate_unchanged=True,
                           original_executables_run=False,native_numeric_SOURCE_PyTorch_qualification=False))
    manifest_raw = encode(manifest)
    need(len(manifest_raw) <= LIMITS["part_bytes"], "complete_manifest_part_bound")
    manifest_fact = write_new(scope/"MANIFEST.json",manifest_raw)
    payloads = []
    for row in sorted(local.parts.values(),key=lambda r:r["path"]):
        raw,_ = read_plain(scope/row["path"],LIMITS["part_bytes"],row["identity"])
        payload = whole_file_packets("fixed-control-artifact/"+row["path"],raw,row["identity"])
        need(len(payload) <= LIMIT, "one_complete_packet_bound")
        payloads.append(payload)
    payloads.append(whole_file_packets("fixed-control-artifact/MANIFEST.json",manifest_raw,pin3(manifest_fact)))
    payload = b"".join(payloads)
    receipt = dict(schema=SCHEMA+".receipt",status="PASS_FIXED_ARTIFACT_ORIGINAL_BYTES_ONLY",
        original_target=TARGET,original_artifact=ARTIFACT,manifest=pin3(manifest_fact),
        original_file_count=12,original_bytes=3288626,physical_part_count=len(local.parts),
        payload_packet_bytes=len(payload),console_limit_bytes=LIMIT,
        old_console_failure_unchanged=True,original_executables_run=False,
        native_numeric_SOURCE_PyTorch_qualification=False)
    receipt_raw = encode(receipt)
    receipt_payload = whole_file_packets("fixed-control-artifact/RECEIPT.json",receipt_raw,identity(receipt_raw))
    complete = payload+receipt_payload
    if len(complete) > LIMIT:
        raw,packet_bytes = failure_packet(dict(schema=SCHEMA+".receipt",status="FAIL_CONSOLE_LIMIT",
            original_bytes_verified=True,console_complete=False,manifest=pin3(manifest_fact),
            attempted_console_bytes=len(complete),unchanged_console_limit_bytes=LIMIT,
            no_INDEX_fallback=True,old_console_failure_unchanged=True,
            native_numeric_SOURCE_PyTorch_qualification=False))
        write_new(scope/"FAILURE.json",raw)
        sys.stdout.buffer.write(packet_bytes)
        sys.stdout.buffer.flush()
        return 1
    write_new(scope/"RECEIPT.json",receipt_raw)
    stable_inputs(bound)
    clock.check()
    sys.stdout.buffer.write(complete)
    sys.stdout.buffer.flush()
    return 0

def main():
    parser = argparse.ArgumentParser()
    for name in ("repository","input","input-sha256","output"):
        parser.add_argument("--"+name,required=True)
    args = parser.parse_args()
    state,clock = {"scope":None},Clock()
    try:
        return run(args,clock,state)
    except BaseException as error:
        code = str(error) if type(error) in (RecoveryFailure,DeadlineExpired) else "unexpected_"+type(error).__name__
        raw,packet_bytes = failure_packet(dict(schema=SCHEMA+".receipt",status="FAIL_FIXED_ARTIFACT_PRESERVATION",
            error=code,complete=False,old_console_failure_unchanged=True,
            original_executables_run=False,native_numeric_SOURCE_PyTorch_qualification=False))
        if state["scope"] is not None and not (state["scope"]/"FAILURE.json").exists():
            try:
                write_new(state["scope"]/"FAILURE.json",raw)
            except BaseException:
                pass
        sys.stdout.buffer.write(packet_bytes)
        sys.stdout.buffer.flush()
        sys.stderr.write("FAIL_FIXED_ARTIFACT_PRESERVATION\n")
        return 1
    finally:
        clock.close()

if __name__ == "__main__":
    raise SystemExit(main())
