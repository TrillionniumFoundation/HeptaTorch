#!/usr/bin/env python3
"""One exact common131 artifact; four original reports via verified immutable blobs. Offline SOURCE opens no network."""
import argparse
import base64
import binascii
import datetime
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import ssl
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
import zipfile

REQUEST_PIN = json.loads(r'''{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common131-artifact-reader-v1/session-request.json","blob_sha":"a41a662a3d926eeb545aeab055c90a1d8da1079a","bytes":8258,"sha256":"842fc99d0f75d13f086f63868307860321aa69bad8b126db2a8db4266256925a"}''')
MAX_ARCHIVE = 3580346
MAX_MEMBER = 2097152  # Legacy SOURCE18 only; production targets use exact per-role caps.
MAX_TARGET_TOTAL = 11074369
EXACT_MEMBER_ROLES = ["common","logical","tracked","readmission"]
EXACT_MEMBER_NAMES = ["controls/source-report.json","logical-controls/source-report.json","logical-controls/tracked-owner-source/source-report.json","controls/complete-source-readmission.json"]
EXACT_MEMBER_LIMITS = {"common":1370140,"logical":2600070,"tracked":1563713,"readmission":5540446}
BLOB_PART_BYTES = 400000
MAX_BLOB_PARTS = 29
BLOB_API_BYTES = 800000
BLOB_API_ROOT = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs"
FIXED_REQUEST = json.loads(r'''{"schema":"heptatorch.fixed-artifact.four-original-report-immutable-parts.request.v1","session_id":"logical-tracked-common131-artifact17715734938-independent-v1","root_budget":"COMMON131_NEW_INDEPENDENT_SESSION_NOT_OPENED","repository":"TrillionniumFoundation/HeptaTorch","source_run_id":51461413252,"source_job_id":159027447312,"source_head":"cbec57d0287d00f37d050d438f753f8165a88914","artifact":{"id":17715734938,"name":"logical-tracked-common-source-51461413252-1","archive_bytes":3580346,"archive_sha256":"7b498385a6b5f7889803db641d99863d4005df6e9d0b233e300e15d461901752"},"targets":[{"role":"common","member":"controls/source-report.json","identity":{"blob_sha":"a8454f3c12510c8a1147b850b9bfe8dc3ec21a02","bytes":1370140,"sha256":"b79835f3a4b1921566e5fcddb563473eb08a382f4eef2ec0e41eb8f5e0e103c4"},"expected_parts":4},{"role":"logical","member":"logical-controls/source-report.json","identity":{"blob_sha":"bfe626a304b47dc459882daad725add35e21ad84","bytes":2600070,"sha256":"c57981ad25fce44aa9238f4895f032d6d7720dff229fa117e6595d3e3610d8be"},"expected_parts":7},{"role":"tracked","member":"logical-controls/tracked-owner-source/source-report.json","identity":{"blob_sha":"93237feb5cfad7a141791f1d652352951242f48b","bytes":1563713,"sha256":"bc4189da253249a79871f3457bb469ed41a0529be823992539b2e5f279acb5f5"},"expected_parts":4},{"role":"readmission","member":"controls/complete-source-readmission.json","identity":{"blob_sha":"e6dfec37baaff8575e9eb91b88f0d861947af0a1","bytes":5540446,"sha256":"35117b363611b5c12bc18d175db762301cff4c5317029a547c327a3755a0e64d"},"expected_parts":14}],"retained_parts_prefix":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-reports-v1/","limits":{"archive_bytes":3580346,"target_member_bytes":{"common":1370140,"logical":2600070,"tracked":1563713,"readmission":5540446},"target_total_bytes":11074369,"legacy_SOURCE_member_bytes":2097152,"zip_entries":8192,"member_name_UTF8_bytes":4096,"network_socket_seconds":30,"network_wall_seconds":240,"outer_kill_after_seconds":30,"part_bytes":16384,"blob_part_bytes":400000,"blob_parts":29,"blob_API_reply_bytes":800000,"console_rendered_bytes":2097152,"console_reserve_bytes":65536},"policy":{"one_independent_session":true,"one_fixed_artifact_id":true,"api_requests_max":1,"storage_redirect_requests_max":1,"require_one_storage_redirect":true,"automatic_retries":0,"cross_host_Authorization":false,"HTTPS_only":true,"allowed_storage_hostname_suffixes":[".blob.core.windows.net",".actions.githubusercontent.com"],"allowed_storage_exact_hostnames":["objects.githubusercontent.com"],"fuzzy_suffix_or_basename_fallback":false,"complete_all_member_headers_required":true,"immutable_blob_POSTs_max":29,"immutable_blob_GETs_max":29,"one_POST_and_one_complete_GET_per_part":true,"blob_endpoints_fixed_repository_only":true,"refs_or_trees_or_commits_written":false,"old_R104_archive_session_remains_closed":true,"old115_archive_and_log_sessions_remain_closed":true,"owner_archive_and_log_sessions_remain_closed":true,"original123_job_logs_remain_closed":true,"no_model_execution":true,"no_numerical_qualification_claim":true,"extract_only_exact_four_target_members":true,"original123_archive_session_remains_closed":true,"original131_job_logs_remain_closed":true},"permissions":{"actions":"read","contents":"write","contents_write_use":"POST immutable Git blobs only; one whole GET per part; no refs/trees/commits"},"evidence":{"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/capture.json","blob_sha":"6ab40eaa12b5be42e4b26e3a4e58012670cd7c0d","bytes":6208,"sha256":"419df37215823fb79cdaa39f11a49c37ba94d447f5d54f7e5b3f61fcbf5886fe"},"terminal_complete_parts_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/complete-terminal.txt.complete-manifest.json","blob_sha":"7f993165100068954fa51fb01d8d667d27578013","bytes":2345,"sha256":"736e9c13246c70746b33620993165bc68f9a88361da6f707bc8426dfdc9fccb6"},"original_INDEX_packets":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked-common-descriptor-repair-source/cbec57d0287d00f37d050d438f753f8165a88914/original-index-packets.json","blob_sha":"679e2bdd2f4946fed0bffd4295ff3a0cfc220d50","bytes":3708,"sha256":"2c50e5f0021b6b177ce55d385aa11b4b8923b1009b036f420f7346eda2e5c45b"},"source_workflow":{"path":".github/workflows/hia-public-logical-tracked-common-source.yml","blob_sha":"9ed4e36ee703aefcbb0102e2855393f7e2e32fea","bytes":203108,"sha256":"1a3316ccd9da8066bc64f808b3dd1d4237636202813b2a8e09810a198e9b3c35"},"member_layout_READY":{"path":"continuation/actual_collector_terminal_recovery_v1/artifact-member-layout-v1/READY.json","blob_sha":"5ae9a074cb436548c8a40f6221a2a1cfa13c677a","bytes":4325,"sha256":"ea45f88ae6e9d4d63865e19072f1b6c4811021634e8a1d10223b069c06e3eb78"},"member_layout_proof":{"path":"continuation/actual_collector_terminal_recovery_v1/artifact-member-layout-v1/proof.json","blob_sha":"9a78f2a09a11a6b9619457ca3276cea6a431fc85","bytes":10553,"sha256":"4e9b1b3741d4ccade228fea2d286a9dc7488333af119fe0ed96306bcafd1f712"},"original123_actual_reader_gate":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked123-fixed-reader/64d10f724043d05918dc2078b4689525415bc6c9/actual-reader-gate.json","blob_sha":"39b7c9724c571fa8ad69e1902c6c3b59ff11f3d2","bytes":1478,"sha256":"a84b1399c9b4792578c2fc68d0e6233348c332ebb7978cf6316762eff9abb800"}},"derivation":{"base_commit":"64d10f724043d05918dc2078b4689525415bc6c9","base_READY":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked123-artifact-reader-v1/READY-single-session-reader.json","blob_sha":"6638453719894863eee43e7912bd0d34ca007f42","bytes":18154,"sha256":"a387edf1d6f392889f7a0bc2974d98dda4887ceaefadd70728ac0b9a12f9deb1"},"base_reader":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked123-artifact-reader-v1/read_exact_artifact.py","blob_sha":"3245b1c104e0cb7a1987ad2514a0c25a7d0b3835","bytes":77880,"sha256":"97a4fad3046a53fe78d5de6aa0c6c18ac4acc4c2261610a9640d0997ec97ab3a"},"base_workflow":{"path":".github/workflows/hia-logical-tracked123-fixed-artifact-reader.yml","blob_sha":"2c931d79f3f2b0909363e453b24d325b50663781","bytes":7304,"sha256":"19ba8f688ef52a87f257d23b91e45cc019dc10a382e75cd8217f2fe22c6933c3"},"base_decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/logical-tracked123-artifact-reader-v1/decode_complete_manifest.js","blob_sha":"5e2be3a63a3e08d3a1b9eba985e1437c7d4fcc24","bytes":13652,"sha256":"a54f7c8c114c15c7e5c6e591ea141f268f1db30e4741ddf9d8c17f9da75c5cc9"},"original_18_SOURCE_controls_preserved_whole":true,"original_22_SOURCE_controls_adapted_to_all_four_fixed_targets":true,"new_artifact_contract_only":true,"old_reader_or_session_modified":false}}''')
NEW_SOURCE_NAMES = tuple(json.loads(r'''["four-exact-targets-and-unrelated-member-never-decompressed","suffix-lookalike-cannot-substitute-exact-member","duplicate-exact-target-refused","unsafe-unrelated-member-headers-refused","per-role-exact-target-size-bound","exact-target-CRC-corruption-refused","exact-target-whole-identity-refused","exact-target-invalid-UTF8-refused","twentynine-parts-reconstruct-all-four-original-bodies-above-legacy-cap","UTF8-codepoint-boundaries-preserved","immutable-blob-POST-and-complete-GET-readback","blob-POST-identity-mismatch-refused","blob-GET-full-content-mismatch-refused","blob-GET-size-mismatch-refused","blob-GET-invalid-base64-refused","blob-HTTP-redirect-refused-without-following","blob-response-byte-bound-refused","token-and-signed-URL-not-retained","per-part-request-budgets-stop-before-retry","manifest-overflow-refused-before-any-frame","complete-manifest-and-frame-reconstruction","fixed-blob-endpoint-and-wall-deadline-refused"]'''))
MAX_ENTRIES = 8192
PART_BYTES = 16384
CONSOLE_BYTES = 2097152
CONSOLE_RESERVE = 65536
MARKER = "LOGICAL-TRACKED-COMMON131-ARTIFACT-MANIFEST "
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
SOURCE_NAMES = (
    "whole-valid-single-target-zip",
    "duplicate-member-refused",
    "parent-traversal-refused",
    "absolute-member-refused",
    "backslash-member-refused",
    "symlink-member-refused",
    "missing-target-refused",
    "two-target-suffixes-refused",
    "oversized-target-refused",
    "whole-archive-identity-mismatch-refused",
    "whole-target-identity-mismatch-refused",
    "target-CRC-corruption-refused",
    "invalid-UTF8-target-refused",
    "JSON-escaped-UTF8-parts-reconstruct-exact-bytes",
    "console-overflow-refused-before-any-part",
    "redirect-Authorization-absent-and-host-closed",
    "automatic-redirects-disabled",
    "existing-session-output-refused",
)


class ReaderError(Exception):
    pass


def need(condition, code):
    if not condition:
        raise ReaderError(code)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def decode(raw):
    def pairs(rows):
        out = {}
        for key, value in rows:
            need(key not in out, "DUPLICATE_JSON_KEY")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ReaderError("NONFINITE_JSON")))


def whole(path, limit=MAX_ARCHIVE + 65536):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "INPUT_SYMLINK_OR_NONCANONICAL")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "INPUT_NOT_BOUNDED_REGULAR_SINGLE_LINK")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    need(eof == b"" and len(raw) == before.st_size <= limit
         and all(tuple(getattr(s, k) for k in FIELDS) == tuple(getattr(before, k) for k in FIELDS)
                 for s in (opened, finished, after)), "INPUT_EOF_OR_PHYSICAL_CUSTODY_CHANGED")
    return raw, dict(identity=identity(raw), physical={k: getattr(after, k) for k in FIELDS},
                     complete_EOF=True)


def save(path, raw):
    raw = raw if type(raw) is bytes else encoded(raw)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    actual, _ = whole(path, max(len(raw), 1))
    need(actual == raw, "OUTPUT_WHOLE_READBACK_MISMATCH")
    return identity(raw)


def fresh_output(path, repository):
    path = Path(path).absolute()
    need(path.resolve(strict=False) == path and not path.exists()
         and path != repository and repository not in path.parents,
         "OUTPUT_NOT_FRESH_CANONICAL_OUTSIDE_REPOSITORY")
    path.mkdir(parents=True, exist_ok=False)
    return path


def request_input(repository, path):
    repository = Path(repository).resolve(strict=True)
    path = Path(path).absolute()
    need(path == repository / REQUEST_PIN["path"], "REQUEST_PATH_NOT_FIXED")
    raw, fact = whole(path, 65536)
    need(identity(raw) == {k: REQUEST_PIN[k] for k in ("blob_sha", "bytes", "sha256")},
         "REQUEST_WHOLE_IDENTITY_NOT_FIXED")
    value = decode(raw)
    need(value == FIXED_REQUEST and value["repository"] == "TrillionniumFoundation/HeptaTorch"
         and value["artifact"]["id"] == 17715734938 and value["source_run_id"] == 51461413252
         and value["source_job_id"] == 159027447312
         and value["limits"]["archive_bytes"] == value["artifact"]["archive_bytes"] == MAX_ARCHIVE
         and value["limits"]["target_member_bytes"] == EXACT_MEMBER_LIMITS
         and value["limits"]["target_total_bytes"] == MAX_TARGET_TOTAL
         and value["limits"]["legacy_SOURCE_member_bytes"] == MAX_MEMBER
         and value["limits"]["zip_entries"] == MAX_ENTRIES
         and value["limits"]["part_bytes"] == PART_BYTES
         and value["limits"]["blob_part_bytes"] == BLOB_PART_BYTES
         and value["limits"]["blob_parts"] == MAX_BLOB_PARTS
         and value["limits"]["blob_API_reply_bytes"] == BLOB_API_BYTES
         and value["limits"]["console_rendered_bytes"] == CONSOLE_BYTES
         and value["limits"]["console_reserve_bytes"] == CONSOLE_RESERVE,
         "FIXED_FULL_SESSION_CONTRACT_AND_ALL_LIMITS_REQUIRED")
    return value, raw, fact


def checked_members(archive, target_suffix):
    infos = archive.infolist()
    need(0 < len(infos) <= MAX_ENTRIES, "ZIP_MEMBER_COUNT_BOUND")
    seen, targets, rows = set(), [], []
    for item in infos:
        name = item.orig_filename
        need(type(name) is str and name and name == item.filename
             and "\0" not in name and "\\" not in name
             and not any(ord(c) < 32 for c in name)
             and len(name.encode("utf-8")) <= 4096, "ZIP_MEMBER_NAME_INVALID")
        canonical = name[:-1] if name.endswith("/") else name
        path = PurePosixPath(canonical)
        need(canonical and not path.is_absolute() and str(path) == canonical
             and all(part not in ("", ".", "..") for part in path.parts)
             and ":" not in path.parts[0], "ZIP_MEMBER_PATH_INVALID")
        need(canonical not in seen, "ZIP_DUPLICATE_MEMBER_PATH")
        seen.add(canonical)
        mode = (item.external_attr >> 16) & 0xffff
        kind = stat.S_IFMT(mode)
        need(kind != stat.S_IFLNK and kind in (0, stat.S_IFREG, stat.S_IFDIR),
             "ZIP_SYMLINK_OR_SPECIAL_MEMBER")
        need((kind != stat.S_IFDIR or item.is_dir())
             and (kind != stat.S_IFREG or not item.is_dir()), "ZIP_MEMBER_TYPE_DISAGREES")
        need(not item.flag_bits & 1, "ZIP_ENCRYPTED_MEMBER")
        if not item.is_dir() and (canonical == target_suffix or canonical.endswith("/" + target_suffix)):
            targets.append(item)
        rows.append(dict(name=name, bytes=item.file_size, compressed_bytes=item.compress_size,
                         compression=item.compress_type, CRC32=item.CRC, mode=mode,
                         flags=item.flag_bits, header_offset=item.header_offset))
    need(len(targets) == 1, "ZIP_EXACTLY_ONE_FIXED_TARGET_REQUIRED")
    return targets[0], rows


def unpack_zip(raw, zip_expected, report_expected, target_suffix):
    need(len(raw) <= MAX_ARCHIVE and identity(raw)["bytes"] == zip_expected["bytes"]
         and identity(raw)["sha256"] == zip_expected["sha256"], "WHOLE_ARCHIVE_IDENTITY_MISMATCH")
    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            item, rows = checked_members(archive, target_suffix)
            need(item.file_size == report_expected["bytes"]
                 and 0 <= item.file_size <= MAX_MEMBER
                 and 0 <= item.compress_size <= len(raw)
                 and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                 "ZIP_FIXED_TARGET_SIZE_OR_COMPRESSION")
            with archive.open(item, "r") as stream:
                report = stream.read(MAX_MEMBER + 1)
                eof = stream.read(1)
            need(eof == b"" and len(report) == item.file_size <= MAX_MEMBER,
                 "ZIP_TARGET_COMPLETE_EOF_REQUIRED")
            need((binascii.crc32(report) & 0xffffffff) == item.CRC, "ZIP_TARGET_CRC_MISMATCH")
    except ReaderError:
        raise
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError):
        raise ReaderError("ZIP_TARGET_READ_OR_CRC_FAILED") from None
    need(identity(report) == report_expected, "WHOLE_TARGET_IDENTITY_MISMATCH")
    try:
        text = report.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise ReaderError("TARGET_NOT_STRICT_UTF8") from None
    need(text.encode("utf-8") == report, "TARGET_UTF8_ROUNDTRIP_FAILED")
    return report, dict(name=item.filename, identity=identity(report), CRC32=item.CRC,
                        complete_EOF=True, only_member_decompressed=True), rows


def packet(value):
    return (MARKER + json.dumps(value, sort_keys=True, separators=(",", ":"),
                              ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def build_frames(raw, context, token, budget=CONSOLE_BYTES, reserve=CONSOLE_RESERVE):
    need(type(token) is str and 16 <= len(token) <= 128
         and all(c in "0123456789abcdef" for c in token), "COMMAND_TOKEN_FORMAT")
    raw.decode("utf-8", errors="strict")
    parts, offset = [], 0
    while offset < len(raw):
        end = min(len(raw), offset + PART_BYTES)
        while end < len(raw) and raw[end] & 0xc0 == 0x80:
            end -= 1
        need(end > offset, "UTF8_PART_BOUNDARY")
        body = raw[offset:end]
        text = body.decode("utf-8", errors="strict")
        need(text.encode("utf-8") == body, "WHOLE_PART_UTF8_IDENTITY")
        parts.append(dict(kind="part", role="controls/source-report.json", ordinal=len(parts),
                          offset=offset, identity=identity(body), utf8=text))
        offset = end
    fact = identity(raw)
    frames = [packet(dict(kind="begin", role="controls/source-report.json", identity=fact,
                          part_count=len(parts), context=context))]
    frames.extend(packet(part) for part in parts)
    frames.append(packet(dict(kind="end", role="controls/source-report.json", identity=fact,
                              part_count=len(parts), complete_EOF=True)))
    data = b"".join(frames)
    need(token.encode("ascii") not in data, "COMMAND_TOKEN_OCCURS_IN_DATA")
    stream = b"::stop-commands::" + token.encode("ascii") + b"\n" + data + b"::" + token.encode("ascii") + b"::\n"
    need(len(stream) + reserve <= budget, "COMPLETE_FRAME_STREAM_EXCEEDS_CONSOLE_BUDGET")
    return stream, dict(identity=fact, part_count=len(parts), part_bytes=PART_BYTES,
                        rendered_bytes=len(stream), reserved_bytes=reserve, budget=budget,
                        whole_stream_precomputed_before_any_part=True,
                        original_report_not_JSON_reserialized=True)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def storage_request(location, policy):
    parsed = urllib.parse.urlsplit(location)
    host = parsed.hostname
    need(parsed.scheme == "https" and host is not None and parsed.username is None
         and parsed.password is None and parsed.fragment == ""
         and parsed.port in (None, 443), "STORAGE_REDIRECT_NOT_SAFE_HTTPS")
    need(host in policy["allowed_storage_exact_hostnames"]
         or any(host.endswith(suffix) and host != suffix[1:]
                for suffix in policy["allowed_storage_hostname_suffixes"]),
         "STORAGE_REDIRECT_HOST_NOT_ALLOWED")
    request = urllib.request.Request(location, headers={"Accept": "application/zip",
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    need(request.get_header("Authorization") is None and request.get_header("Cookie") is None,
         "STORAGE_REQUEST_MUST_HAVE_NO_CREDENTIAL_HEADERS")
    return request, host


def safe_error(error):
    if isinstance(error, ReaderError):
        return dict(type="ReaderError", code=str(error))
    if isinstance(error, urllib.error.HTTPError):
        return dict(type="HTTPError", status=int(error.code))
    return dict(type=type(error).__name__, code="UNEXPECTED_FAILURE_NO_SENSITIVE_EXCEPTION_TEXT")


def bounded_response(response, output, receipt, deadline):
    chunks, count, eof = [], 0, False
    with (output / "archive-download.zip").open("xb") as stream:
        try:
            while True:
                need(time.monotonic() < deadline, "ARTIFACT_WALL_DEADLINE")
                part = response.read(min(65536, MAX_ARCHIVE + 1 - count))
                if not part:
                    break
                stream.write(part)
                chunks.append(part)
                count += len(part)
                need(count <= MAX_ARCHIVE, "ARTIFACT_EXCEEDS_FIXED_ARCHIVE_LIMIT")
            need(response.read(1) == b"", "ARTIFACT_NETWORK_EOF_CHANGED")
            eof = True
        finally:
            stream.flush()
            os.fsync(stream.fileno())
            receipt["download_bytes_received"] = count
            receipt["download_complete_EOF"] = eof
    raw = b"".join(chunks)
    stored, _ = whole(output / "archive-download.zip", MAX_ARCHIVE + 1)
    need(raw == stored and eof, "ARTIFACT_DOWNLOAD_WHOLE_FILE_READBACK")
    receipt["download_identity"] = identity(raw)
    return raw


def download_once(request, output, receipt, token, deadline):
    need(type(token) is str and len(token) > 0, "ACTIONS_READ_AND_IMMUTABLE_BLOB_WRITE_TOKEN_REQUIRED")
    url = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17715734938/zip"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    api = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "Authorization": "Bearer " + token,
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    timeout = request["limits"]["network_socket_seconds"]
    receipt["API_request_started_UTC"] = utc()
    receipt["API_endpoint"] = url
    save(output / "API-request-intent.json", dict(session_id=request["session_id"],
         artifact_id=17715734938, fixed_endpoint=url, method="GET", started_UTC=receipt["API_request_started_UTC"],
         Authorization_present=True, Authorization_value_retained=False, automatic_redirects=False,
         request_budget=1, retries=0))
    response = None
    location = None
    try:
        try:
            receipt["API_requests"] = 1
            receipt["API_dispatch_UTC"] = utc()
            response = opener.open(api, timeout=timeout)
            receipt["API_status"] = int(response.status)
            need(response.status == 200, "API_UNEXPECTED_NONREDIRECT_STATUS")
        except urllib.error.HTTPError as error:
            receipt["API_status"] = int(error.code)
            try:
                if error.code not in (302, 307):
                    raise ReaderError("API_HTTP_STATUS_" + str(int(error.code))) from None
                location = error.headers.get("Location")
                need(type(location) is str and location, "API_REDIRECT_LOCATION_MISSING")
            finally:
                error.close()
        receipt["API_request_finished_UTC"] = utc()
        del token
        need(location is not None and response is None, "EXACT_ONE_API_REDIRECT_REQUIRED")
        if location is not None:
            need(response is None and time.monotonic() < deadline, "ONE_REDIRECT_AND_DEADLINE")
            public, host = storage_request(location, request["policy"])
            receipt["storage_host"] = host
            receipt["storage_Authorization_present"] = False
            receipt["storage_request_started_UTC"] = utc()
            save(output / "storage-request-intent.json", dict(session_id=request["session_id"],
                 storage_host=host, scheme="https", method="GET", request_budget=1,
                 started_UTC=receipt["storage_request_started_UTC"], Authorization_present=False,
                 Cookie_present=False, signed_URL_or_query_retained=False, automatic_redirects=False))
            location = None
            try:
                receipt["storage_requests"] = 1
                receipt["storage_dispatch_UTC"] = utc()
                response = opener.open(public, timeout=min(timeout, max(0.1, deadline - time.monotonic())))
                receipt["storage_status"] = int(response.status)
                need(response.status == 200, "STORAGE_UNEXPECTED_STATUS")
            except urllib.error.HTTPError as error:
                status = int(error.code)
                error.close()
                raise ReaderError("STORAGE_HTTP_STATUS_" + str(status)) from None
        need(response is not None, "ARTIFACT_RESPONSE_REQUIRED")
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and int(declared) == request["artifact"]["archive_bytes"],
                 "ARTIFACT_CONTENT_LENGTH_MISMATCH")
        raw = bounded_response(response, output, receipt, deadline)
        need(time.monotonic() < deadline, "ARTIFACT_WALL_DEADLINE")
        return raw
    finally:
        if response is not None:
            response.close()
        receipt["network_finished_UTC"] = utc()


def make_zip(entries, compressed=False):
    output = io.BytesIO()
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always", UserWarning)
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED if compressed else zipfile.ZIP_STORED) as z:
            for name, raw, mode in entries:
                item = zipfile.ZipInfo(name)
                item.create_system = 3
                item.external_attr = mode << 16
                item.compress_type = zipfile.ZIP_DEFLATED if compressed else zipfile.ZIP_STORED
                z.writestr(item, raw)
        need(all(issubclass(w.category, UserWarning) and "Duplicate name" in str(w.message)
                 for w in captured), "UNEXPECTED_CONTROL_ZIP_WARNING")
    return output.getvalue()


def source_controls(request, output, program_identity):
    rows = []
    suffix = "controls/source-report.json"
    body = b'{"status":"SOURCE_FIXTURE_ONLY","text":"retained raw bytes"}\n'
    ordinary = stat.S_IFREG | 0o600
    good = make_zip([(suffix, body, ordinary)])
    def expect(raw, target=body, suffix_value=suffix):
        value = identity(raw)
        return unpack_zip(raw, {k:value[k] for k in ("bytes", "sha256")}, identity(target), suffix_value)
    def reject(action, fragment):
        try:
            action()
        except ReaderError as error:
            need(fragment in str(error), "SOURCE_REFUSAL_BOUNDARY_MISMATCH")
            return dict(error=safe_error(error))
        raise ReaderError("SOURCE_REQUIRED_REFUSAL_MISSING")
    def check(name, action):
        need(name == SOURCE_NAMES[len(rows)], "SOURCE_CONTROL_ORDER")
        row = dict(name=name, status="ENTERED")
        rows.append(row)
        try:
            row["details"] = action()
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["error"] = safe_error(error)
            save(output / ("source-control-%02d.json" % (len(rows) - 1)), row)
            raise ReaderError("SOURCE_CONTROL_FAILED_" + name + "_" + row["error"].get("code", row["error"]["type"])) from None
        save(output / ("source-control-%02d.json" % (len(rows) - 1)), row)
    def positive():
        recovered, member, members = expect(good)
        need(recovered == body and len(members) == 1, "SOURCE_POSITIVE_WHOLE_TARGET")
        return dict(identity=identity(recovered), one_member=member["only_member_decompressed"])
    check(SOURCE_NAMES[0], positive)
    check(SOURCE_NAMES[1], lambda: reject(lambda: expect(make_zip([
        (suffix, body, ordinary), (suffix, body, ordinary)])), "DUPLICATE"))
    check(SOURCE_NAMES[2], lambda: reject(lambda: expect(make_zip([
        (suffix, body, ordinary), ("../escape", b"x", ordinary)])), "PATH"))
    check(SOURCE_NAMES[3], lambda: reject(lambda: expect(make_zip([
        (suffix, body, ordinary), ("/absolute", b"x", ordinary)])), "PATH"))
    check(SOURCE_NAMES[4], lambda: reject(lambda: expect(make_zip([
        (suffix, body, ordinary), ("back\\slash", b"x", ordinary)])), "NAME"))
    check(SOURCE_NAMES[5], lambda: reject(lambda: expect(make_zip([
        (suffix, body, ordinary), ("link", b"target", stat.S_IFLNK | 0o777)])), "SYMLINK"))
    check(SOURCE_NAMES[6], lambda: reject(lambda: expect(make_zip([("elsewhere", body, ordinary)])),
                                       "EXACTLY_ONE"))
    check(SOURCE_NAMES[7], lambda: reject(lambda: expect(make_zip([
        ("a/" + suffix, body, ordinary), ("b/" + suffix, body, ordinary)])), "EXACTLY_ONE"))
    large = b"x" * (MAX_MEMBER + 1)
    check(SOURCE_NAMES[8], lambda: reject(lambda: expect(make_zip([(suffix, large, ordinary)], True),
                                                       large), "SIZE_OR_COMPRESSION"))
    check(SOURCE_NAMES[9], lambda: reject(lambda: unpack_zip(good,
        dict(bytes=len(good), sha256="0" * 64), identity(body), suffix), "ARCHIVE_IDENTITY"))
    check(SOURCE_NAMES[10], lambda: reject(lambda: unpack_zip(good,
        {k:identity(good)[k] for k in ("bytes", "sha256")},
        dict(identity(body), sha256="0" * 64), suffix), "TARGET_IDENTITY"))
    corrupt = bytearray(good)
    start = good.index(body)
    corrupt[start] ^= 1
    check(SOURCE_NAMES[11], lambda: reject(lambda: expect(bytes(corrupt)), "CRC"))
    check(SOURCE_NAMES[12], lambda: reject(lambda: expect(make_zip([(suffix, b"\xff", ordinary)]),
                                                        b"\xff"), "UTF8"))
    def exact_frames():
        literal = ('x' * (PART_BYTES - 1) + '中😀' + '{"quote":"\\\\\\\"","Unicode":"中😀","line":"\\n"}\n' + "\t\0" + "x" * 40000).encode("utf-8")
        stream, facts = build_frames(literal, dict(SOURCE_fixture=True), "0123456789abcdef0123456789abcdef")
        parts = [decode(line[len(MARKER):]) for line in stream.decode("ascii").splitlines()
                 if line.startswith(MARKER)]
        need(parts[0]["kind"] == "begin" and parts[-1]["kind"] == "end"
             and parts[0]["identity"] == parts[-1]["identity"] == identity(literal), "SOURCE_FRAME_WHOLE_HEADERS")
        joined, at = bytearray(), 0
        for ordinal, part in enumerate(parts[1:-1]):
            chunk = part["utf8"].encode("utf-8")
            need(part["kind"] == "part" and part["ordinal"] == ordinal and part["offset"] == at
                 and identity(chunk) == part["identity"], "SOURCE_FRAME_FULL_PART")
            joined.extend(chunk)
            at += len(chunk)
        need(bytes(joined) == literal and at == len(literal), "SOURCE_FRAME_FULL_RECONSTRUCTION")
        return facts
    check(SOURCE_NAMES[13], exact_frames)
    check(SOURCE_NAMES[14], lambda: reject(lambda: build_frames(b"\0" * 4096, {},
          "0123456789abcdef0123456789abcdef", budget=4096, reserve=512), "CONSOLE_BUDGET"))
    def redirect_control():
        req, host = storage_request("https://fixture.blob.core.windows.net/one.zip?sig=SOURCE_ONLY",
                                    request["policy"])
        need(req.get_header("Authorization") is None and req.get_header("Cookie") is None,
             "SOURCE_REDIRECT_CREDENTIALS")
        rejects = [reject(lambda u=u: storage_request(u, request["policy"]), "REDIRECT")
                   for u in ("http://fixture.blob.core.windows.net/a",
                             "https://user:password@fixture.blob.core.windows.net/a",
                             "https://unapproved.invalid/a",
                             "https://fixture.blob.core.windows.net:444/a")]
        return dict(allowed_host=host, Authorization_present=False, rejected=rejects,
                    actual_network=False)
    check(SOURCE_NAMES[15], redirect_control)
    def redirects_disabled():
        value = NoRedirect().redirect_request(None, None, 302, "Found", {},
                                              "https://fixture.blob.core.windows.net/a")
        need(value is None, "SOURCE_AUTOMATIC_REDIRECT_NOT_DISABLED")
        return dict(returned_None=True, actual_network=False)
    check(SOURCE_NAMES[16], redirects_disabled)
    check(SOURCE_NAMES[17], lambda: reject(lambda: fresh_output(output, Path.cwd().resolve()),
                                          "OUTPUT_NOT_FRESH"))
    need(len(rows) == len(SOURCE_NAMES) == 18 and all(r["status"] == "PASS" for r in rows),
         "ALL_SOURCE_CONTROLS_REQUIRED")
    report = dict(schema="heptatorch.fixed-artifact.reader-source.v1",
        status="PASS_18_OFFLINE_READER_SOURCE_CONTROLS", request=REQUEST_PIN,
        program_identity=program_identity, checks=rows, actual_CPython=True,
        actual_network=False, actual_archive_session=False, API_requests=0, storage_requests=0,
        production_artifact_bytes_read=0, actual_native=False, actual_Torch=False)
    save(output / "source-report.json", report)
    print(json.dumps(dict(status=report["status"], checks=18, actual_network=False),
                     sort_keys=True), flush=True)


def checked_exact_members(archive, targets):
    infos = archive.infolist()
    need(0 < len(infos) <= MAX_ENTRIES, "ZIP_MEMBER_COUNT_BOUND")
    names = [target["member"] for target in targets]
    need(len(names) == len(set(names)) == 4, "EXACT_FOUR_DISTINCT_TARGET_NAMES")
    seen, selected, rows = set(), {}, []
    for item in infos:
        name = item.orig_filename
        need(type(name) is str and name and name == item.filename
             and "\0" not in name and "\\" not in name
             and not any(ord(c) < 32 for c in name)
             and len(name.encode("utf-8")) <= 4096, "ZIP_MEMBER_NAME_INVALID")
        canonical = name[:-1] if name.endswith("/") else name
        path = PurePosixPath(canonical)
        need(canonical and not path.is_absolute() and str(path) == canonical
             and all(part not in ("", ".", "..") for part in path.parts)
             and ":" not in path.parts[0], "ZIP_MEMBER_PATH_INVALID")
        need(canonical not in seen, "ZIP_DUPLICATE_MEMBER_PATH")
        seen.add(canonical)
        mode = (item.external_attr >> 16) & 0xffff
        kind = stat.S_IFMT(mode)
        need(kind != stat.S_IFLNK and kind in (0, stat.S_IFREG, stat.S_IFDIR),
             "ZIP_SYMLINK_OR_SPECIAL_MEMBER")
        need((kind != stat.S_IFDIR or item.is_dir())
             and (kind != stat.S_IFREG or not item.is_dir()), "ZIP_MEMBER_TYPE_DISAGREES")
        need(not item.flag_bits & 1, "ZIP_ENCRYPTED_MEMBER")
        if not item.is_dir() and canonical in names:
            need(name == canonical, "ZIP_EXACT_TARGET_REGULAR_NAME")
            selected[canonical] = item
        rows.append(dict(name=name, bytes=item.file_size, compressed_bytes=item.compress_size,
                         compression=item.compress_type, CRC32=item.CRC, mode=mode,
                         flags=item.flag_bits, header_offset=item.header_offset))
    need(set(selected) == set(names), "ZIP_ALL_EXACT_TARGET_MEMBERS_REQUIRED")
    return selected, rows



def unpack_exact_targets(raw, zip_expected, targets):
    need(len(raw) <= MAX_ARCHIVE and identity(raw)["bytes"] == zip_expected["bytes"]
         and identity(raw)["sha256"] == zip_expected["sha256"], "WHOLE_ARCHIVE_IDENTITY_MISMATCH")
    need([row["role"] for row in targets] == EXACT_MEMBER_ROLES
         and [row["member"] for row in targets] == EXACT_MEMBER_NAMES,
         "EXACT_TARGET_ROLE_AND_MEMBER_ORDER")
    reports, selected_rows, total = [], [], 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            selected, members = checked_exact_members(archive, targets)
            for target in targets:
                item, expected = selected[target["member"]], target["identity"]
                limit = EXACT_MEMBER_LIMITS[target["role"]]
                need(item.filename == target["member"] and item.file_size == expected["bytes"]
                     and type(item.file_size) is int and 0 <= item.file_size <= limit
                     and 0 <= item.compress_size <= len(raw)
                     and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                     "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION")
                with archive.open(item, "r") as stream:
                    report, eof = stream.read(limit + 1), stream.read(1)
                need(eof == b"" and len(report) == item.file_size <= limit,
                     "ZIP_TARGET_COMPLETE_EOF_REQUIRED")
                need((binascii.crc32(report) & 0xffffffff) == item.CRC, "ZIP_TARGET_CRC_MISMATCH")
                need(identity(report) == expected, "WHOLE_TARGET_IDENTITY_MISMATCH")
                try:
                    text = report.decode("utf-8", errors="strict")
                except UnicodeDecodeError:
                    raise ReaderError("TARGET_NOT_STRICT_UTF8") from None
                need(text.encode("utf-8") == report, "TARGET_UTF8_ROUNDTRIP_FAILED")
                total += len(report)
                need(total <= MAX_TARGET_TOTAL, "FOUR_TARGET_TOTAL_BYTE_BOUND")
                reports.append(report)
                selected_rows.append(dict(role=target["role"], name=item.filename,
                    identity=identity(report), CRC32=item.CRC, complete_EOF=True))
    except ReaderError:
        raise
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError):
        raise ReaderError("ZIP_EXACT_TARGET_READ_OR_CRC_FAILED") from None
    need(len(reports) == len(selected_rows) == 4
         and total == sum(x["identity"]["bytes"] for x in targets),
         "EXACT_FOUR_COMPLETE_TARGET_BODIES")
    return reports, selected_rows, members


def split_blob_parts(raw):
    raw.decode("utf-8", errors="strict")
    parts, offset = [], 0
    while offset < len(raw):
        end = min(len(raw), offset + BLOB_PART_BYTES)
        while end < len(raw) and raw[end] & 0xc0 == 0x80:
            end -= 1
        need(end > offset, "UTF8_BLOB_PART_BOUNDARY")
        body = raw[offset:end]
        need(body.decode("utf-8").encode("utf-8") == body, "WHOLE_BLOB_PART_UTF8_IDENTITY")
        parts.append(dict(ordinal=len(parts), offset=offset, identity=identity(body), raw=body))
        offset = end
    need(parts and b"".join(x["raw"] for x in parts) == raw and offset == len(raw),
         "WHOLE_BLOB_PARTS_RECONSTRUCT_ORIGINAL")
    return parts


def blob_api_request(method, token, expected_sha=None, body=None):
    need(type(token) is str and token, "IMMUTABLE_BLOB_TOKEN_REQUIRED")
    if method == "POST":
        need(expected_sha is None and type(body) is bytes and len(body) <= BLOB_API_BYTES,
             "FIXED_BLOB_POST_BODY")
        url = BLOB_API_ROOT
    else:
        need(method == "GET" and body is None and type(expected_sha) is str
             and len(expected_sha) == 40 and all(c in "0123456789abcdef" for c in expected_sha),
             "FIXED_BLOB_GET_OBJECT")
        url = BLOB_API_ROOT + "/" + expected_sha
    request = urllib.request.Request(url, data=body, method=method, headers={
        "Accept": "application/vnd.github+json", "Content-Type": "application/json",
        "Accept-Encoding": "identity", "X-GitHub-Api-Version": "2022-11-28",
        "Authorization": "Bearer " + token, "User-Agent": "HeptaTorch fixed immutable report-parts writer"})
    need(urllib.parse.urlsplit(request.full_url).scheme == "https"
         and urllib.parse.urlsplit(request.full_url).netloc == "api.github.com"
         and request.get_header("Cookie") is None,
         "ONLY_FIXED_GITHUB_API_BLOB_REQUESTS")
    return request


def blob_api_response(opener, request, expected_status, deadline):
    need(time.monotonic() < deadline, "BLOB_NETWORK_WALL_DEADLINE")
    response = None
    try:
        try:
            response = opener.open(request, timeout=min(30, max(0.1, deadline-time.monotonic())))
        except urllib.error.HTTPError as error:
            status = int(error.code)
            error.close()
            raise ReaderError("BLOB_" + request.method + "_HTTP_STATUS_" + str(status)) from None
        need(int(response.status) == expected_status, "BLOB_HTTP_STATUS_MISMATCH")
        need(response.headers.get("Content-Encoding") in (None, "identity"), "BLOB_HTTP_CONTENT_ENCODING")
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and 0 <= int(declared) <= BLOB_API_BYTES,
                 "BLOB_HTTP_DECLARED_BYTE_BOUND")
        chunks, count = [], 0
        while True:
            need(time.monotonic() < deadline, "BLOB_NETWORK_WALL_DEADLINE")
            part = response.read(min(65536, BLOB_API_BYTES + 1 - count))
            if not part:
                break
            chunks.append(part)
            count += len(part)
            need(count <= BLOB_API_BYTES, "BLOB_HTTP_REPLY_BYTE_BOUND")
        need(response.read(1) == b"" and time.monotonic() < deadline,
             "BLOB_HTTP_COMPLETE_EOF_AND_DEADLINE")
        raw = b"".join(chunks)
        need(declared is None or len(raw) == int(declared), "BLOB_HTTP_CONTENT_LENGTH_MISMATCH")
        return decode(raw)
    finally:
        if response is not None:
            response.close()


def immutable_blob_roundtrip(raw, token, opener, receipt, deadline):
    expected = identity(raw)
    need(0 < len(raw) <= BLOB_PART_BYTES and raw.decode("utf-8").encode("utf-8") == raw,
         "ONLY_BOUNDED_ORIGINAL_UTF8_PART")
    need(type(receipt["blob_requests_per_method_max"]) is int
         and 1 <= receipt["blob_requests_per_method_max"] <= MAX_BLOB_PARTS
         and receipt["blob_POSTs"] < receipt["blob_requests_per_method_max"],
         "BLOB_POST_BUDGET_NO_RETRY")
    body = encoded(dict(content=base64.b64encode(raw).decode("ascii"), encoding="base64"))
    post = blob_api_request("POST", token, body=body)
    receipt["blob_POSTs"] += 1
    created = blob_api_response(opener, post, 201, deadline)
    need(type(created) is dict and created.get("sha") == expected["blob_sha"],
         "BLOB_CREATE_WHOLE_OBJECT_IDENTITY")
    need(receipt["blob_GETs"] < receipt["blob_requests_per_method_max"], "BLOB_GET_BUDGET_NO_RETRY")
    get = blob_api_request("GET", token, expected_sha=expected["blob_sha"])
    receipt["blob_GETs"] += 1
    fetched = blob_api_response(opener, get, 200, deadline)
    need(type(fetched) is dict and fetched.get("sha") == expected["blob_sha"]
         and type(fetched.get("size")) is int and fetched["size"] == expected["bytes"]
         and fetched.get("encoding") == "base64" and type(fetched.get("content")) is str,
         "BLOB_GET_COMPLETE_METADATA")
    content = fetched["content"]
    need(all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=\n" for c in content),
         "BLOB_GET_BASE64_ALPHABET")
    compact = content.replace("\n", "")
    try:
        recovered = base64.b64decode(compact.encode("ascii"), validate=True)
    except (ValueError, binascii.Error):
        raise ReaderError("BLOB_GET_BASE64_INVALID") from None
    need(base64.b64encode(recovered).decode("ascii") == compact, "BLOB_GET_BASE64_CANONICAL")
    need(recovered == raw and identity(recovered) == expected
         and recovered.decode("utf-8", errors="strict").encode("utf-8") == recovered,
         "BLOB_GET_WHOLE_ORIGINAL_BYTES_AND_THREE_IDENTITIES")
    return dict(identity=expected, POST_status=201, GET_status=200,
        complete_GET_readback=True, complete_UTF8_roundtrip=True,
        original_bytes_not_JSON_reserialized=True, fixed_repository="TrillionniumFoundation/HeptaTorch",
        immutable_blob_only=True, refs_or_trees_or_commits_written=False)

def manifest_frames(raw, context, token, budget=CONSOLE_BYTES, reserve=CONSOLE_RESERVE):
    need(type(token) is str and 16 <= len(token) <= 128
         and all(c in "0123456789abcdef" for c in token), "COMMAND_TOKEN_FORMAT")
    raw.decode("utf-8", errors="strict")
    parts, offset = [], 0
    while offset < len(raw):
        end = min(len(raw), offset + PART_BYTES)
        while end < len(raw) and raw[end] & 0xc0 == 0x80:
            end -= 1
        need(end > offset, "UTF8_PART_BOUNDARY")
        body = raw[offset:end]
        text = body.decode("utf-8", errors="strict")
        need(text.encode("utf-8") == body, "WHOLE_PART_UTF8_IDENTITY")
        parts.append(dict(kind="part", role="immutable-report-parts-manifest", ordinal=len(parts),
                          offset=offset, identity=identity(body), utf8=text))
        offset = end
    fact = identity(raw)
    frames = [packet(dict(kind="begin", role="immutable-report-parts-manifest", identity=fact,
                          part_count=len(parts), context=context))]
    frames.extend(packet(part) for part in parts)
    frames.append(packet(dict(kind="end", role="immutable-report-parts-manifest", identity=fact,
                              part_count=len(parts), complete_EOF=True)))
    data = b"".join(frames)
    need(token.encode("ascii") not in data, "COMMAND_TOKEN_OCCURS_IN_DATA")
    stream = b"::stop-commands::" + token.encode("ascii") + b"\n" + data + b"::" + token.encode("ascii") + b"::\n"
    need(len(stream) + reserve <= budget, "COMPLETE_FRAME_STREAM_EXCEEDS_CONSOLE_BUDGET")
    return stream, dict(identity=fact, part_count=len(parts), part_bytes=PART_BYTES,
                        rendered_bytes=len(stream), reserved_bytes=reserve, budget=budget,
                        whole_stream_precomputed_before_any_part=True,
                        original_report_not_JSON_reserialized=True)



def report_parts_plan(request, reports, selected, members, archive_identity):
    need(len(reports) == len(selected) == len(request["targets"]) == 4, "FOUR_REPORT_PLAN_REQUIRED")
    report_rows, pending, expected_receipts = [], [], []
    for target, raw, member in zip(request["targets"], reports, selected):
        need(identity(raw) == target["identity"] and member["name"] == target["member"]
             and member["role"] == target["role"] and member["identity"] == target["identity"],
             "PLAN_WHOLE_EXACT_TARGET_IDENTITY")
        chunks = split_blob_parts(raw)
        need(len(chunks) == target["expected_parts"], "FIXED_PART_COUNT_PER_ORIGINAL_REPORT")
        parts = []
        for chunk in chunks:
            path = request["retained_parts_prefix"] + target["role"] + "/part-%03d.txt" % chunk["ordinal"]
            pin = dict(path=path, **chunk["identity"])
            row = dict(ordinal=chunk["ordinal"], offset=chunk["offset"], pin=pin)
            parts.append(row)
            pending.append(dict(raw=chunk["raw"], pin=pin, role=target["role"],
                                ordinal=chunk["ordinal"], offset=chunk["offset"]))
            expected_receipts.append(dict(role=target["role"], ordinal=chunk["ordinal"], offset=chunk["offset"],
                pin=pin, identity=chunk["identity"], POST_status=201, GET_status=200,
                complete_GET_readback=True, complete_UTF8_roundtrip=True,
                original_bytes_not_JSON_reserialized=True,
                fixed_repository="TrillionniumFoundation/HeptaTorch", immutable_blob_only=True,
                refs_or_trees_or_commits_written=False))
        report_rows.append(dict(role=target["role"], member=target["member"], identity=target["identity"],
                                part_count=len(parts), parts=parts))
    need(len(pending) == len(expected_receipts) == MAX_BLOB_PARTS, "EXACT_TWENTYNINE_ORIGINAL_PARTS")
    manifest = dict(schema="heptatorch.common131.original-report-immutable-parts.v1",
        status="CANDIDATE_PART_PLAN_NOT_YET_UPLOADED", session_id=request["session_id"],
        repository=request["repository"], request=REQUEST_PIN,
        source_run_id=request["source_run_id"], source_job_id=request["source_job_id"],
        source_head=request["source_head"], artifact=request["artifact"],
        archive_identity=archive_identity, exact_target_members=selected,
        complete_ZIP_member_count=len(members), complete_ZIP_member_headers=members,
        reports=report_rows, original_report_bytes=sum(len(raw) for raw in reports),
        original_reports_JSON_reserialized=False, blob_part_bytes=BLOB_PART_BYTES,
        blob_part_count=len(pending), immutable_blob_only=True,
        refs_or_trees_or_commits_written=False, old_archives_or_logs_reopened=False,
        actual_native=False, actual_Torch=False, numerical_qualification=False)
    return manifest, pending, expected_receipts


def completed_manifest(plan, verified, receipt):
    need(len(verified) == MAX_BLOB_PARTS and receipt["blob_POSTs"] == receipt["blob_GETs"] == MAX_BLOB_PARTS
         and receipt["API_requests"] == receipt["storage_requests"] == 1
         and receipt["retries"] == 0, "COMPLETE_FIXED_SESSION_AND_ALL_PART_ROUNDTRIPS")
    result = dict(plan)
    result.update(status="PASS_WHOLE_FIXED_ARCHIVE_FOUR_ORIGINAL_REPORTS_AND_ALL_IMMUTABLE_PARTS",
        API_requests=1, storage_requests=1, blob_POSTs=MAX_BLOB_PARTS, blob_GETs=MAX_BLOB_PARTS,
        retries=0, all_parts_complete_GET_verified=True, part_receipts=verified)
    return result


def source_all_controls(request, output, program_identity):
    need(not os.environ.get("HEPTA_ARTIFACT_BLOB_TOKEN") and not os.environ.get("GITHUB_TOKEN"),
         "NO_CREDENTIAL_EXPOSED_TO_OFFLINE_SOURCE")
    original = output / "original18"
    original.mkdir(exist_ok=False)
    source_controls(request, original, program_identity)
    original_raw, original_fact = whole(original / "source-report.json", 1048576)
    original_report = decode(original_raw)
    need(original_report["status"] == "PASS_18_OFFLINE_READER_SOURCE_CONTROLS"
         and [x["name"] for x in original_report["checks"]] == list(SOURCE_NAMES)
         and all(x["status"] == "PASS" for x in original_report["checks"]),
         "ORIGINAL_EIGHTEEN_COMPLETE_SOURCE_CONTROLS_REQUIRED")
    rows = []
    ordinary = stat.S_IFREG | 0o600
    dummy = "SOURCE_ONLY_NEVER_A_REAL_CREDENTIAL"
    signed = "https://fixture.blob.core.windows.net/one.zip?sig=SOURCE_SECRET_QUERY"
    def reject(action, fragment):
        try:
            action()
        except ReaderError as error:
            need(fragment in str(error), "NEW_SOURCE_REFUSAL_BOUNDARY_MISMATCH")
            return dict(error=safe_error(error))
        raise ReaderError("NEW_SOURCE_REQUIRED_REFUSAL_MISSING")
    def check(name, action):
        need(name == NEW_SOURCE_NAMES[len(rows)], "NEW_SOURCE_CONTROL_ORDER")
        row = dict(name=name, status="ENTERED")
        rows.append(row)
        try:
            row["details"] = action()
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["error"] = safe_error(error)
            save(output / ("new-control-%02d.json" % (len(rows)-1)), row)
            raise ReaderError("NEW_SOURCE_CONTROL_FAILED_" + name + "_" +
                              row["error"].get("code", row["error"]["type"])) from None
        save(output / ("new-control-%02d.json" % (len(rows)-1)), row)
    def fixtures(values):
        return [dict(role=role, member=name, identity=identity(raw), expected_parts=count)
                for role, name, raw, count in zip(EXACT_MEMBER_ROLES, EXACT_MEMBER_NAMES, values, (4, 7, 4, 14))]
    def zexpect(raw, values, targets=None):
        got = identity(raw)
        return unpack_exact_targets(raw, {k:got[k] for k in ("bytes", "sha256")},
                                    fixtures(values) if targets is None else targets)
    small = [('{"SOURCE":"' + role + '"}\n').encode("ascii") for role in EXACT_MEMBER_ROLES]
    small_entries = [(name, raw, ordinary) for name, raw in zip(EXACT_MEMBER_NAMES, small)]
    small_zip = make_zip(small_entries)
    opened_names = []
    def exact_and_shadow():
        raw = make_zip(small_entries + [("shadow/controls/source-report.json", b"\xff", ordinary)])
        original_open = zipfile.ZipFile.open
        def spying_open(archive, name, *args, **kwargs):
            opened_names.append(name.filename if type(name) is zipfile.ZipInfo else name)
            return original_open(archive, name, *args, **kwargs)
        zipfile.ZipFile.open = spying_open
        try:
            bodies, selected, members = zexpect(raw, small)
        finally:
            zipfile.ZipFile.open = original_open
        need(bodies == small and opened_names == EXACT_MEMBER_NAMES and len(members) == 5,
             "ONLY_FOUR_EXACT_BODIES_DECOMPRESSED")
        return dict(opened_names=opened_names, complete_header_count=len(members),
                    unrelated_invalid_UTF8_body_not_decompressed=True)
    check(NEW_SOURCE_NAMES[0], exact_and_shadow)
    def each_suffix_lookalike():
        return [reject(lambda index=index: zexpect(make_zip([
            (("shadow/" + name) if i == index else name, raw, ordinary)
            for i, (name, raw) in enumerate(zip(EXACT_MEMBER_NAMES, small))]), small),
            "ALL_EXACT_TARGET") for index in range(4)]
    check(NEW_SOURCE_NAMES[1], each_suffix_lookalike)
    check(NEW_SOURCE_NAMES[2], lambda: [
        reject(lambda index=index: zexpect(make_zip(small_entries + [small_entries[index]]), small),
               "DUPLICATE") for index in range(4)])
    def unsafe_headers():
        cases = [("../escape", ordinary, "PATH"), ("/absolute", ordinary, "PATH"),
                 ("back\\slash", ordinary, "NAME"), ("link", stat.S_IFLNK | 0o777, "SYMLINK")]
        return [reject(lambda n=n, m=m: zexpect(make_zip(small_entries+[(n, b"x", m)]), small), code)
                for n, m, code in cases]
    check(NEW_SOURCE_NAMES[3], unsafe_headers)
    def role_bounds():
        results = []
        for index, role in enumerate(EXACT_MEMBER_ROLES):
            values = list(small)
            values[index] = b"x" * (EXACT_MEMBER_LIMITS[role]+1)
            raw = make_zip([(name, value, ordinary) for name, value in zip(EXACT_MEMBER_NAMES, values)], True)
            results.append(reject(lambda raw=raw, values=values: zexpect(raw, values), "SIZE_OR_COMPRESSION"))
        return results
    check(NEW_SOURCE_NAMES[4], role_bounds)
    def each_target_CRC():
        results = []
        for index in range(4):
            corrupt = bytearray(small_zip)
            corrupt[small_zip.index(small[index])] ^= 1
            results.append(reject(lambda raw=bytes(corrupt): zexpect(raw, small), "CRC"))
        return results
    check(NEW_SOURCE_NAMES[5], each_target_CRC)
    def each_target_identity():
        results = []
        for index in range(4):
            for key in ("blob_sha", "bytes", "sha256"):
                targets = fixtures(small)
                target = targets[index]
                changed = dict(target["identity"])
                changed[key] = changed[key] + 1 if key == "bytes" else "0" * len(changed[key])
                targets[index] = dict(target, identity=changed)
                code = "SIZE_OR_COMPRESSION" if key == "bytes" else "TARGET_IDENTITY"
                results.append(reject(lambda targets=targets: zexpect(small_zip, small, targets), code))
        return results
    check(NEW_SOURCE_NAMES[6], each_target_identity)
    def each_target_UTF8():
        results = []
        for index in range(4):
            invalid = list(small)
            invalid[index] = b"\xff"
            raw = make_zip([(name, body, ordinary) for name, body in zip(EXACT_MEMBER_NAMES, invalid)])
            results.append(reject(lambda raw=raw, invalid=invalid: zexpect(raw, invalid), "UTF8"))
        return results
    check(NEW_SOURCE_NAMES[7], each_target_UTF8)
    def exact_body(size, label):
        beginning = ('{"SOURCE_fixture":"' + label + ':').encode("ascii")
        ending = b'"}\n'
        return beginning + b"x" * (size-len(beginning)-len(ending)) + ending
    large_values = [exact_body(EXACT_MEMBER_LIMITS[role], role) for role in EXACT_MEMBER_ROLES]
    large_zip = make_zip([(name, raw, ordinary) for name, raw in zip(EXACT_MEMBER_NAMES, large_values)], True)
    fixture_request = dict(request, targets=fixtures(large_values))
    plan_state = {}
    def twentynine_parts():
        bodies, selected, members = zexpect(large_zip, large_values)
        need(len(bodies[1]) > MAX_MEMBER and len(bodies[3]) > MAX_MEMBER
             and [len(raw) for raw in bodies] == [EXACT_MEMBER_LIMITS[role] for role in EXACT_MEMBER_ROLES]
             and sum(map(len, bodies)) == MAX_TARGET_TOTAL,
             "REAL_NEW_CONTRACT_SIZE_FIXTURES")
        plan, pending, expected = report_parts_plan(fixture_request, bodies, selected, members, identity(large_zip))
        for target, body in zip(fixture_request["targets"], bodies):
            parts = [x for x in pending if x["role"] == target["role"]]
            need(len(parts) == target["expected_parts"] and b"".join(x["raw"] for x in parts) == body,
                 "ALL_PARTS_RECONSTRUCT_EACH_ORIGINAL")
        need(len(pending) == MAX_BLOB_PARTS == 29 and all(0 < len(x["raw"]) <= BLOB_PART_BYTES for x in pending),
             "EXACT_TWENTYNINE_BOUNDED_PARTS")
        plan_state.update(plan=plan, pending=pending, expected=expected)
        return dict(originals=[identity(x) for x in bodies], counts=[4, 7, 4, 14],
                    total_original_bytes=sum(map(len, bodies)), all_parts_whole_joined=True)
    check(NEW_SOURCE_NAMES[8], twentynine_parts)
    def utf8_boundaries():
        raw = ("x"*(BLOB_PART_BYTES-1) + "中😀" + "y"*(BLOB_PART_BYTES-3) + "é😀").encode("utf-8")
        parts = split_blob_parts(raw)
        need(b"".join(x["raw"] for x in parts) == raw and parts[0]["identity"]["bytes"] == BLOB_PART_BYTES-1
             and all(x["raw"].decode("utf-8").encode("utf-8") == x["raw"] for x in parts),
             "CODEPOINT_BOUNDARY_EXACT_RECONSTRUCTION")
        return dict(identity=identity(raw), parts=[{k:x[k] for k in ("ordinal","offset","identity")} for x in parts])
    check(NEW_SOURCE_NAMES[9], utf8_boundaries)
    class FakeResponse(io.BytesIO):
        def __init__(self, raw, status, headers=None):
            super().__init__(raw)
            self.status = status
            self.headers = {"Content-Length":str(len(raw))} if headers is None else headers
    class FakeOpener:
        def __init__(self, raw, mode="good"):
            self.raw, self.mode, self.calls = raw, mode, []
        def open(self, req, timeout):
            need(req.full_url in (BLOB_API_ROOT, BLOB_API_ROOT+"/"+identity(self.raw)["blob_sha"])
                 and req.get_header("Authorization") == "Bearer "+dummy
                 and req.get_header("Cookie") is None and 0 < timeout <= 30,
                 "SOURCE_ONLY_FIXED_BLOB_REQUEST")
            self.calls.append(dict(method=req.method, url=req.full_url))
            if self.mode == "redirect":
                raise urllib.error.HTTPError(req.full_url, 302, "Found", {"Location":signed}, io.BytesIO(b""))
            if self.mode == "oversized":
                return FakeResponse(b"x"*(BLOB_API_BYTES+1), 201, {})
            if req.method == "POST":
                body = decode(req.data)
                need(body["encoding"] == "base64" and base64.b64decode(body["content"], validate=True) == self.raw,
                     "SOURCE_POST_CARRIES_ORIGINAL_PART_BYTES")
                sha = "0"*40 if self.mode == "bad_POST" else identity(self.raw)["blob_sha"]
                return FakeResponse(encoded(dict(sha=sha)), 201)
            need(req.method == "GET" and req.data is None, "SOURCE_FIXED_GET_HAS_NO_BODY")
            raw = self.raw if self.mode != "bad_body" else self.raw+b"x"
            content = base64.b64encode(raw).decode("ascii")
            content = "\n".join(content[i:i+60] for i in range(0, len(content), 60))+"\n"
            if self.mode == "bad_base64":
                content = "!"+content
            value = dict(sha=identity(self.raw)["blob_sha"], size=len(self.raw)+(self.mode=="bad_size"),
                         encoding="base64", content=content)
            return FakeResponse(encoded(value), 200)
    def fresh_receipt(maximum=1):
        return dict(blob_POSTs=0, blob_GETs=0, blob_requests_per_method_max=maximum)
    sample = ('{"SOURCE":"中😀 ::error:: raw bytes"}\n').encode("utf-8")
    def fake_roundtrip(mode="good", raw=sample):
        opener, receipt = FakeOpener(raw, mode), fresh_receipt()
        result = immutable_blob_roundtrip(raw, dummy, opener, receipt, time.monotonic()+10)
        return result, opener, receipt
    def successful_blob():
        largest = plan_state["pending"][0]["raw"]
        result, opener, receipt = fake_roundtrip(raw=largest)
        need(result["identity"] == identity(largest) and result["complete_GET_readback"] is True
             and receipt["blob_POSTs"] == receipt["blob_GETs"] == 1
             and [x["method"] for x in opener.calls] == ["POST", "GET"],
             "REAL_COMPLETE_POST_GET_FUNCTIONS_EXECUTED_OFFLINE")
        return dict(result=result, calls=opener.calls, counts=receipt, actual_network=False)
    check(NEW_SOURCE_NAMES[10], successful_blob)
    check(NEW_SOURCE_NAMES[11], lambda: reject(lambda: fake_roundtrip("bad_POST"), "CREATE_WHOLE_OBJECT"))
    check(NEW_SOURCE_NAMES[12], lambda: reject(lambda: fake_roundtrip("bad_body"), "WHOLE_ORIGINAL_BYTES"))
    check(NEW_SOURCE_NAMES[13], lambda: reject(lambda: fake_roundtrip("bad_size"), "COMPLETE_METADATA"))
    check(NEW_SOURCE_NAMES[14], lambda: reject(lambda: fake_roundtrip("bad_base64"), "BASE64"))
    def no_follow():
        opener, receipt = FakeOpener(sample, "redirect"), fresh_receipt()
        failure = reject(lambda: immutable_blob_roundtrip(sample, dummy, opener, receipt,
                                                          time.monotonic()+10), "HTTP_STATUS_302")
        need(len(opener.calls) == receipt["blob_POSTs"] == 1 and receipt["blob_GETs"] == 0,
             "NO_REDIRECT_FOLLOW_OR_GET_AFTER_POST_FAILURE")
        return dict(failure=failure, counts=receipt, calls=opener.calls, retries=0)
    check(NEW_SOURCE_NAMES[15], no_follow)
    check(NEW_SOURCE_NAMES[16], lambda: reject(lambda: fake_roundtrip("oversized"), "REPLY_BYTE_BOUND"))
    def no_secret_retained():
        result, opener, receipt = fake_roundtrip()
        error = urllib.error.HTTPError(BLOB_API_ROOT, 302, dummy+" "+signed, {"Location":signed}, io.BytesIO(b""))
        record = safe_error(error)
        error.close()
        arbitrary = safe_error(RuntimeError(dummy+" "+signed))
        material = encoded(dict(result=result, calls=opener.calls, receipt=receipt,
                                error=record, arbitrary_error=arbitrary))
        need(dummy.encode() not in material and signed.encode() not in material
             and b"SOURCE_SECRET_QUERY" not in material and b"Authorization" not in material,
             "NO_CREDENTIAL_OR_SIGNED_QUERY_IN_SAVED_RECEIPTS")
        return dict(checked_full_receipt_bytes=len(material), raw_exception_text_retained=False)
    check(NEW_SOURCE_NAMES[17], no_secret_retained)
    def budget_stop():
        result, opener, receipt = fake_roundtrip()
        failure = reject(lambda: immutable_blob_roundtrip(sample, dummy, opener, receipt,
                                                          time.monotonic()+10), "POST_BUDGET")
        need(len(opener.calls) == 2 and receipt["blob_POSTs"] == receipt["blob_GETs"] == 1,
             "BUDGET_REFUSAL_BEFORE_THIRD_CALL")
        return dict(failure=failure, calls=len(opener.calls), counts=receipt, retries=0)
    check(NEW_SOURCE_NAMES[18], budget_stop)
    check(NEW_SOURCE_NAMES[19], lambda: reject(lambda: manifest_frames(b"\0"*4096, {},
        "0123456789abcdef0123456789abcdef", budget=4096, reserve=512), "CONSOLE_BUDGET"))
    def full_manifest_frames():
        counts = dict(API_requests=1, storage_requests=1, blob_POSTs=0, blob_GETs=0, retries=0,
                      blob_requests_per_method_max=MAX_BLOB_PARTS)
        verified, requests = [], []
        for part, expected in zip(plan_state["pending"], plan_state["expected"]):
            opener = FakeOpener(part["raw"])
            actual = immutable_blob_roundtrip(part["raw"], dummy, opener, counts, time.monotonic()+10)
            actual.update(role=part["role"], ordinal=part["ordinal"], offset=part["offset"], pin=part["pin"])
            need(actual == expected and len(opener.calls) == 2, "ALL_TWENTYNINE_REAL_OFFLINE_ROUNDTRIPS")
            verified.append(actual)
            requests.extend(opener.calls)
        need(len(requests) == 58 and counts["blob_POSTs"] == counts["blob_GETs"] == 29,
             "EXACT_TWENTYNINE_POST_AND_GET_PAIRS")
        value = completed_manifest(plan_state["plan"], verified, counts)
        raw = encoded(value)
        stream, fact = manifest_frames(raw, dict(SOURCE_fixture=True), "0123456789abcdef0123456789abcdef")
        frames = [decode(line[len(MARKER):]) for line in stream.decode("ascii").splitlines()
                  if line.startswith(MARKER)]
        need(frames[0]["kind"] == "begin" and frames[-1]["kind"] == "end"
             and frames[0]["identity"] == frames[-1]["identity"] == identity(raw),
             "MANIFEST_COMPLETE_HEADER_IDENTITIES")
        joined, at = bytearray(), 0
        for ordinal, frame in enumerate(frames[1:-1]):
            body = frame["utf8"].encode("utf-8")
            need(frame["kind"] == "part" and frame["role"] == "immutable-report-parts-manifest"
                 and frame["ordinal"] == ordinal and frame["offset"] == at
                 and identity(body) == frame["identity"], "MANIFEST_WHOLE_ORDERED_PART")
            joined.extend(body)
            at += len(body)
        need(bytes(joined) == raw and decode(bytes(joined)) == value, "MANIFEST_FULL_RECONSTRUCTION")
        return dict(console=fact, complete_original_report_count=4, original_report_part_count=29,
                    fixture_only_no_blob_writes=True)
    check(NEW_SOURCE_NAMES[20], full_manifest_frames)
    def endpoint_and_deadline():
        rejected = [
            reject(lambda: blob_api_request("PUT", dummy), "FIXED_BLOB_GET_OBJECT"),
            reject(lambda: blob_api_request("GET", dummy, expected_sha="../refs/heads/main"), "FIXED_BLOB_GET_OBJECT"),
            reject(lambda: blob_api_request("POST", dummy, body=b"x"*(BLOB_API_BYTES+1)), "FIXED_BLOB_POST_BODY")]
        opener = FakeOpener(sample)
        post = blob_api_request("POST", dummy, body=encoded(dict(content="eA==",encoding="base64")))
        rejected.append(reject(lambda: blob_api_response(opener, post, 201, time.monotonic()-1), "WALL_DEADLINE"))
        need(opener.calls == [], "EXPIRED_DEADLINE_BEFORE_DISPATCH")
        return dict(rejected=rejected, after_expiry_calls=0)
    check(NEW_SOURCE_NAMES[21], endpoint_and_deadline)
    need(len(rows) == len(NEW_SOURCE_NAMES) == 22 and all(x["status"] == "PASS" for x in rows)
         and whole(original/"source-report.json", 1048576) == (original_raw, original_fact),
         "COMPLETE_18_PLUS_22_OFFLINE_SOURCE_AND_STABLE_ORIGINAL_REPORT")
    report = dict(schema="heptatorch.common131.fixed-artifact.reader-source.v1",
        status="PASS_18_PLUS_22_OFFLINE_READER_SOURCE_CONTROLS", request=REQUEST_PIN,
        program_identity=program_identity, original18=original_fact,
        original18_names=list(SOURCE_NAMES), checks=rows, original18_count=18,
        new_control_count=22, total_control_count=40,
        actual_CPython=True, actual_network=False, actual_archive_session=False,
        API_requests=0, storage_requests=0, blob_POSTs=0, blob_GETs=0,
        fake_HTTP_only=True, production_artifact_bytes_read=0,
        actual_native=False, actual_Torch=False, numerical_qualification=False)
    save(output / "source-report.json", report)
    print(json.dumps(dict(status=report["status"], checks=40, actual_network=False, blob_POSTs=0),
                     sort_keys=True), flush=True)

def capture(request, request_raw, request_fact, args, output, program_identity):
    need(os.environ.get("GITHUB_REPOSITORY") == request["repository"]
         and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
         and os.environ.get("GITHUB_EVENT_NAME") == "push"
         and os.environ.get("GITHUB_REF") == "refs/heads/hia/continuation-20261215",
         "FIRST_AUTHORIZED_BRANCH_PUSH_ATTEMPT_ONLY")
    need(args.source_report is not None, "COMPLETE_OFFLINE_SOURCE_REPORT_REQUIRED")
    source_raw, source_fact = whole(args.source_report, 1048576)
    source = decode(source_raw)
    original_path = args.source_report.parent / "original18" / "source-report.json"
    original_raw, original_fact = whole(original_path, 1048576)
    original = decode(original_raw)
    need(source["status"] == "PASS_18_PLUS_22_OFFLINE_READER_SOURCE_CONTROLS"
         and source["request"] == REQUEST_PIN and source["program_identity"] == program_identity
         and source["original18"] == original_fact
         and source["original18_names"] == list(SOURCE_NAMES)
         and source["original18_count"] == 18 and source["new_control_count"] == 22
         and source["total_control_count"] == 40
         and [row["name"] for row in source["checks"]] == list(NEW_SOURCE_NAMES)
         and all(row["status"] == "PASS" for row in source["checks"])
         and source["actual_network"] is False and source["actual_archive_session"] is False
         and source["API_requests"] == source["storage_requests"] == source["blob_POSTs"] == source["blob_GETs"] == 0
         and original["status"] == "PASS_18_OFFLINE_READER_SOURCE_CONTROLS"
         and original["request"] == REQUEST_PIN and original["program_identity"] == program_identity
         and [row["name"] for row in original["checks"]] == list(SOURCE_NAMES)
         and all(row["status"] == "PASS" for row in original["checks"])
         and original["actual_network"] is False and original["actual_archive_session"] is False
         and original["API_requests"] == original["storage_requests"] == 0,
         "ALL40_REAL_OFFLINE_SOURCE_CONTROLS_BEFORE_SESSION")
    receipt = dict(schema="heptatorch.common131.fixed-artifact.single-session.v1", status="OPENED_NO_REQUEST_YET",
        session_id=request["session_id"], request=REQUEST_PIN, source_run_id=request["source_run_id"],
        source_job_id=request["source_job_id"], source_head=request["source_head"],
        artifact=request["artifact"], targets=request["targets"], started_UTC=utc(),
        API_requests=0, storage_requests=0, retries=0, complete_error=None,
        blob_POSTs=0, blob_GETs=0, blob_requests_per_method_max=MAX_BLOB_PARTS,
        verified_part_receipts=[], request_fact=request_fact,
        offline_SOURCE_report=source_fact, original18_SOURCE_report=original_fact,
        program_identity=program_identity, old_R104_session_reopened=False,
        old115_archive_or_log_reopened=False, owner_archive_or_log_reopened=False,
        original123_log_fetched=False, original123_archive_reopened=False,
        original131_log_fetched=False, immutable_blob_only=True, refs_or_trees_or_commits_written=False,
        actual_native=False, actual_Torch=False, numerical_qualification=False,
        signed_URLs_or_credentials_retained=False)
    save(output / "session-opened.json", receipt)
    primary, stream, token = None, None, None
    deadline = time.monotonic() + request["limits"]["network_wall_seconds"]
    try:
        token = os.environ.pop("HEPTA_ARTIFACT_BLOB_TOKEN", "")
        need(type(token) is str and token, "ACTIONS_READ_AND_IMMUTABLE_BLOB_WRITE_TOKEN_REQUIRED")
        raw = download_once(request, output, receipt, token, deadline)
        need(receipt["API_requests"] == receipt["storage_requests"] == 1, "EXACT_ONE_API_AND_STORAGE_REQUEST")
        zexpected = dict(bytes=request["artifact"]["archive_bytes"],
                         sha256=request["artifact"]["archive_sha256"])
        reports, selected, members = unpack_exact_targets(raw, zexpected, request["targets"])
        receipt["archive_identity"] = identity(raw)
        receipt["exact_target_members"] = selected
        receipt["ZIP_member_count"] = len(members)
        receipt["ZIP_members_manifest"] = save(output / "zip-members.json", members)
        receipt["retained_reports"] = []
        for target, report in zip(request["targets"], reports):
            receipt["retained_reports"].append(dict(role=target["role"],
                identity=save(output / (target["role"]+"-original-source-report.json"), report)))
        need(whole(args.source_report, 1048576) == (source_raw, source_fact)
             and whole(original_path, 1048576) == (original_raw, original_fact)
             and request_input(args.repository, args.request)[1:] == (request_raw, request_fact),
             "COMPLETE_READER_SOURCE_INPUTS_UNCHANGED")
        plan, pending, expected_receipts = report_parts_plan(request, reports, selected, members, identity(raw))
        plan["reader_SOURCE"] = dict(program_identity=program_identity, total_control_count=40,
            combined40=dict(identity=identity(source_raw), utf8=source_raw.decode("utf-8", errors="strict")),
            original18=dict(identity=identity(original_raw), utf8=original_raw.decode("utf-8", errors="strict")),
            complete_original_UTF8_report_bytes=True, source_report_JSON_reserialized=False,
            all_source_controls_before_archive_API=True)
        context = dict(session_id=request["session_id"], source_run_id=request["source_run_id"],
            source_job_id=request["source_job_id"], source_head=request["source_head"],
            artifact_id=17715734938, archive_identity=identity(raw), ZIP_member_count=len(members),
            exact_member_names=EXACT_MEMBER_NAMES, exact_target_identities=[identity(report) for report in reports],
            API_requests=1, storage_requests=1, blob_POSTs=MAX_BLOB_PARTS, blob_GETs=MAX_BLOB_PARTS,
            whole_ZIP_verified=True, exactly_four_members_decompressed=True,
            all_original_part_blobs_complete_GET_verified=True, no_numerical_qualification_claim=True)
        prospective_counts = dict(API_requests=1, storage_requests=1, blob_POSTs=MAX_BLOB_PARTS,
                                  blob_GETs=MAX_BLOB_PARTS, retries=0)
        prospective = completed_manifest(plan, expected_receipts, prospective_counts)
        prospective_raw = encoded(prospective)
        command_token = secrets.token_hex(32)
        prospective_stream, prospective_facts = manifest_frames(prospective_raw, context, command_token)
        receipt["console_preflight_before_any_blob_POST"] = dict(
            manifest_identity=identity(prospective_raw), prospective_rendered_bytes=len(prospective_stream),
            reserved_bytes=CONSOLE_RESERVE, budget=CONSOLE_BYTES, emitted=False)
        save(output / "part-plan.json", plan)
        save(output / "console-preflight.json", receipt["console_preflight_before_any_blob_POST"])
        parts_dir = output / "original-parts"
        parts_dir.mkdir(exist_ok=False)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        for part, expected_receipt in zip(pending, expected_receipts):
            need(time.monotonic() < deadline, "COMPLETE_SESSION_WALL_DEADLINE")
            name = part["role"]+"-part-%03d" % part["ordinal"]
            retained = save(parts_dir / (name+".txt"), part["raw"])
            need(retained == {key:part["pin"][key] for key in ("blob_sha", "bytes", "sha256")},
                 "LOCAL_ORIGINAL_PART_RETENTION")
            checked = immutable_blob_roundtrip(part["raw"], token, opener, receipt, deadline)
            checked.update(role=part["role"], ordinal=part["ordinal"], offset=part["offset"], pin=part["pin"])
            need(checked == expected_receipt, "COMPLETE_PART_RECEIPT_MATCHES_PREFLIGHT")
            receipt["verified_part_receipts"].append(checked)
            save(parts_dir / (name+"-complete-GET-receipt.json"), checked)
        manifest = completed_manifest(plan, receipt["verified_part_receipts"], receipt)
        manifest_raw = encoded(manifest)
        need(manifest_raw == prospective_raw, "ALL_REAL_ROUNDTRIPS_MATCH_COMPLETE_PREFLIGHT_MANIFEST")
        need(whole(args.source_report, 1048576) == (source_raw, source_fact)
             and whole(original_path, 1048576) == (original_raw, original_fact)
             and request_input(args.repository, args.request)[1:] == (request_raw, request_fact),
             "FINAL_COMPLETE_READER_SOURCE_INPUTS_UNCHANGED")
        stream, facts = manifest_frames(manifest_raw, context, command_token)
        need(stream == prospective_stream and facts == prospective_facts
             and time.monotonic() < deadline, "COMPLETE_MANIFEST_BYTES_BUDGET_AND_WALL_DEADLINE")
        receipt["complete_manifest"] = save(output / "complete-original-parts-manifest.json", manifest_raw)
        receipt["console"] = facts
        receipt["emitted_stream"] = save(output / "complete-frames.stdout", stream)
        receipt["status"] = "CLOSED_PASS_WHOLE_FIXED_ARTIFACT_FOUR_REPORTS_AND_TWENTYNINE_VERIFIED_BLOBS"
    except BaseException as error:
        primary = error
        receipt["complete_error"] = safe_error(error)
        receipt["status"] = "CLOSED_FAILED_NO_RETRY"
    finally:
        token = None
        os.environ.pop("HEPTA_ARTIFACT_BLOB_TOKEN", None)
    receipt["finished_UTC"] = utc()
    save(output / "session-result.json", receipt)
    if primary is not None:
        sys.stdout.buffer.write(packet(dict(kind="failure", session_id=request["session_id"],
            error=receipt["complete_error"], API_requests=receipt["API_requests"],
            storage_requests=receipt["storage_requests"], blob_POSTs=receipt["blob_POSTs"],
            blob_GETs=receipt["blob_GETs"], verified_parts=len(receipt["verified_part_receipts"]),
            complete_original_report_manifest_emitted=False, retry_permitted=False)))
        sys.stdout.buffer.flush()
        return 1
    need(stream is not None and len(stream)+CONSOLE_RESERVE <= CONSOLE_BYTES,
         "WHOLE_BUDGET_BEFORE_FIRST_MANIFEST_PART")
    sys.stdout.buffer.write(stream)
    sys.stdout.buffer.flush()
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=("source", "capture"))
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--source-report", type=Path)
    args = parser.parse_args()
    output = None
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "ISOLATED_UNOPTIMIZED_CPYTHON312_REQUIRED")
        repository = args.repository.resolve(strict=True)
        request, raw, fact = request_input(repository, args.request)
        program_raw, _ = whole(Path(__file__).resolve(), 1048576)
        program_identity = identity(program_raw)
        output = fresh_output(args.output, repository)
        if args.mode == "source":
            source_all_controls(request, output, program_identity)
            return 0
        return capture(request, raw, fact, args, output, program_identity)
    except BaseException as error:
        record = dict(schema="heptatorch.fixed-artifact.reader-entry-failure.v1", status="FAIL",
                      error=safe_error(error), no_automatic_retry=True,
                      sensitive_exception_text_retained=False)
        if output is not None and not (output / "entry-failure.json").exists():
            save(output / "entry-failure.json", record)
        sys.stdout.buffer.write(packet(dict(kind="entry-failure", **record)))
        sys.stdout.buffer.flush()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
