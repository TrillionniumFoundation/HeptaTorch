#!/usr/bin/env python3
"""One fixed stopped mean reader artifact, complete original bytes to immutable Git blobs only."""
import argparse
import base64
import binascii
import copy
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
import types
import urllib.error
import urllib.parse
import urllib.request
import warnings
import zipfile

PREFIX = "continuation/actual_collector_terminal_recovery_v1/mean-comparison-reader-immutable-parts-v1/"
FIXED_CONTRACT = json.loads(r'''{"schema":"heptatorch.mean-comparisons.reader-output-immutable-parts.contract.v1","session_id":"mean-reader515040-artifact17740057012-independent-v1","repository":"TrillionniumFoundation/HeptaTorch","branch":"refs/heads/hia/continuation-20261215","reader_origin":{"run_id":51504012083,"job_id":159169199157,"head":"80ea1f181c855659bd6ff5d582ec37bffa4e719c","run_attempt":1,"workflow":{"path":".github/workflows/hia-stopped-seven-native-comparison-readback.yml","blob_sha":"8d2be79e5ad5c7d242ac3c4f684b219f85ae5405","bytes":4224,"sha256":"f4d08e0e83681edbb8890240365bd8795e206519f2e3bef8b052399f41d53a93"},"run_conclusion":"success","job_conclusion":"success"},"artifact":{"id":17740057012,"name":"complete-stopped-seven-comparison-readback-51504012083-1","archive_bytes":3887557,"archive_sha256":"5d3c77492a27c35ec11c8b2295035ce6ef64ade3ad5f3f1f740c033fe0f51fbe"},"prior_input":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-probe-scheduled-native/0474cc56945840343ce6b40d37126d2cf7c31725/comparison-readback-v1/readback-input.json","blob_sha":"637a545c5d127914e5d6c64702b99023b4578bce","bytes":4768,"sha256":"6857cd6f32afa2415985c3f3bcba10c3b6eee49d48a89d08abf31be8c41d43e2"},"prior_program":{"path":"continuation/actual_collector_terminal_recovery_v1/f64-probe-scheduled-native/0474cc56945840343ce6b40d37126d2cf7c31725/comparison-readback-v1/read_complete_comparisons.py","blob_sha":"42bfcef4dfbc741e8b355ce19439a5f4e4297510","bytes":16871,"sha256":"c84335f1c217ee2ca65876314edbdb9aaae155edb1e0621f6a5a7216e43576e8"},"targets":[{"role":"core-mean-a","member":"core-mean-a.json","identity":null,"limit":16777216},{"role":"core-mean-b","member":"core-mean-b.json","identity":null,"limit":16777216},{"role":"public-mean-tensor-a","member":"public-mean-tensor-a.json","identity":{"blob_sha":"cda48e0d5dfb770065ff6e84f4011cd5e5bc893f","bytes":2758494,"sha256":"031f4c108ac5d64bad0360ef42b98f47ae24d7a2d5a745a6f415a090641a206f"},"limit":2758494},{"role":"public-mean-tensor-b","member":"public-mean-tensor-b.json","identity":{"blob_sha":"cda48e0d5dfb770065ff6e84f4011cd5e5bc893f","bytes":2758494,"sha256":"031f4c108ac5d64bad0360ef42b98f47ae24d7a2d5a745a6f415a090641a206f"},"limit":2758494},{"role":"public-mean-functional-a","member":"public-mean-functional-a.json","identity":null,"limit":16777216},{"role":"public-mean-functional-b","member":"public-mean-functional-b.json","identity":null,"limit":16777216},{"role":"readback","member":"readback.json","identity":null,"limit":1048576},{"role":"archive-manifest","member":"original-archive-manifest.json","identity":null,"limit":16777216},{"role":"archive-sums","member":"original-archive-SHA256SUMS.txt","identity":null,"limit":8192},{"role":"archive-report","member":"original-archive-report.json","identity":null,"limit":16777216}],"limits":{"archive_bytes":3887557,"zip_entries":10,"target_total_bytes":67108864,"part_bytes":400000,"blob_parts_max":180,"blob_API_reply_bytes":800000,"network_socket_seconds":30,"network_wall_seconds":900,"console_rendered_bytes":2097152,"console_reserve_bytes":65536},"policy":{"api_requests_max":1,"storage_redirect_requests_max":1,"automatic_retries":0,"require_one_storage_redirect":true,"HTTPS_only":true,"cross_host_Authorization":false,"allowed_storage_hostname_suffixes":[".blob.core.windows.net",".actions.githubusercontent.com"],"allowed_storage_exact_hostnames":["objects.githubusercontent.com"],"immutable_blob_POSTs_max":180,"immutable_blob_GETs_max":180,"refs_or_trees_or_commits_written":false,"source_artifact_data_executed":false,"old_log_and_archive_budgets_reopened":false},"retained_parts_prefix":"continuation/actual_collector_terminal_recovery_v1/f64-probe-scheduled-native/0474cc56945840343ce6b40d37126d2cf7c31725/complete-reader-output-v1/","limit_basis":{"known_two":"exact original3ID for public-mean-tensor-a/b, including duplicated whole original bytes","comparisons":"original16MiB each; all six complete nonempty UTF8 bodies retained as data","readback":"independent1MiB cap","manifest_and_archive_report":"independent16MiB each, stricter than original128MiB","total":"independent64MiB aggregate/180parts maximum","ZIP":"exact observed3887557B+SHA256; one excess byte only for overflow refusal"},"qualification":false,"source_names":["exact-ten-original-files-and-all-joins","all-original-source-identity-pins","zero-byte-generic-part-roundtrip","multibyte-UTF8-boundaries-and-whole-reconstruction","immutable-blob-complete-POST-GET","duplicate-ZIP-name-rejected","unsafe-ZIP-path-rejected","extra-ZIP-member-rejected","missing-ZIP-member-rejected","symlink-ZIP-member-rejected","whole-ZIP-digest-rejected","ZIP-CRC-rejected","per-member-limit-rejected","total-byte-limit-rejected","non-UTF8-original-rejected","selected-original-identity-rejected","readback-selected-member-rejected","readback-selected-role-duplicate-rejected","manifest-selected-identity-rejected","two-prior-INDEX-identities-rejected","original-checksums-rejected","original-archive-report-rejected","prior-reader-input-identity-rejected","retention-errors-rejected","blob-POST-identity-rejected","blob-GET-content-rejected","blob-GET-size-rejected","blob-GET-base64-rejected","blob-HTTP-redirect-rejected","no-retries-after-budget-rejected","token-free-storage-request","complete-console-budget-preflight"]}''')
MAX_ARCHIVE = 3887557
MAX_ENTRIES = 10
MAX_TARGET_TOTAL = 67108864
BLOB_PART_BYTES = 400000
MAX_BLOB_PARTS = 180
BLOB_API_BYTES = 800000
BLOB_API_ROOT = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs"
PART_BYTES = 16384
CONSOLE_BYTES = 2097152
CONSOLE_RESERVE = 65536
MARKER = "MEAN-COMPARISONS-IMMUTABLE-PARTS "
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")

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


def packet(value):
    return (MARKER + json.dumps(value, sort_keys=True, separators=(",", ":"),
                              ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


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



def download_once(request, output, receipt, token, deadline):
    need(type(token) is str and len(token) > 0, "ACTIONS_READ_AND_IMMUTABLE_BLOB_WRITE_TOKEN_REQUIRED")
    url = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17740057012/zip"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    api = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "Authorization": "Bearer " + token,
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    timeout = request["limits"]["network_socket_seconds"]
    receipt["API_request_started_UTC"] = utc()
    receipt["API_endpoint"] = url
    save(output / "API-request-intent.json", dict(session_id=request["session_id"],
         artifact_id=17740057012, fixed_endpoint=url, method="GET", started_UTC=receipt["API_request_started_UTC"],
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


def split_blob_parts(raw):
    raw.decode("utf-8", errors="strict")
    if raw == b"":
        return [dict(ordinal=0, offset=0, identity=identity(raw), raw=raw)]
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


def immutable_blob_roundtrip(raw, token, opener, receipt, deadline):
    expected = identity(raw)
    need(0 <= len(raw) <= BLOB_PART_BYTES and raw.decode("utf-8").encode("utf-8") == raw,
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

def checked_exact_members(archive, targets):
    infos = archive.infolist()
    need(0 < len(infos) <= MAX_ENTRIES, "ZIP_MEMBER_COUNT_BOUND")
    names = [target["member"] for target in targets]
    need(len(names) == len(set(names)) == 10, "EXACT_TEN_DISTINCT_TARGET_NAMES")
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
    need(set(selected) == set(names) and len(infos) == 10
         and set(seen) == set(names), "ZIP_CLOSED_EXACT_TEN_MEMBERS_REQUIRED")
    return selected, rows




def same_value(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(same_value(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    return left == right


def zip_target_diagnostic(item, limit, target, ordinal, accumulated):
    """Record the original guard's short-circuit facts; never change its verdict."""
    expressions = (
        ("type(limit) is int", lambda: type(limit) is int),
        ("limit >= 0", lambda: limit >= 0),
        ("type(item.file_size) is int", lambda: type(item.file_size) is int),
        ("0 <= item.file_size <= limit", lambda: 0 <= item.file_size <= limit),
        ("0 <= item.compress_size <= archive_bytes",
         lambda: 0 <= item.compress_size <= target["_diagnostic_archive_bytes"]),
        ("item.compress_type in (ZIP_STORED, ZIP_DEFLATED)",
         lambda: item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)),
    )
    predicates, active, first_failed, evaluation_exception = [], True, None, None
    for expression, evaluate in expressions:
        passed, evaluated = None, active
        if active:
            try:
                passed = bool(evaluate())
            except Exception as error:
                evaluation_exception = type(error).__name__
                active = False
            else:
                if not passed:
                    first_failed, active = expression, False
        predicates.append(dict(expression=expression, evaluated=evaluated, passed=passed))
    return dict(
        ordinal=ordinal, role=target["role"], member=target["member"], limit=limit,
        header=dict(name=item.orig_filename, bytes=item.file_size,
            compressed_bytes=item.compress_size, compression=item.compress_type,
            CRC32=item.CRC, flags=item.flag_bits, header_offset=item.header_offset),
        size_or_compression_guard=dict(code="ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION",
            state="about-to-execute-original-unchanged-expression",
            predicates=predicates, first_failed_predicate=first_failed,
            predicate_evaluation_exception=evaluation_exception),
        total_guard=dict(code="TEN_TARGET_TOTAL_BYTE_BOUND",
            state="not-reached-for-current-target", accumulated_before=accumulated,
            candidate_total_bytes=None, limit=MAX_TARGET_TOTAL))


def unpack_bundle(raw, expected, targets, diagnostics=None):
    if diagnostics is not None:
        diagnostics.clear()
        diagnostics.update(schema="heptatorch.mean-parts.zip-diagnostics.v1",
            stage="whole-archive-and-target-order", complete_central_directory_headers=None,
            completed_targets=0, current_target=None, failure=None)
    need(type(raw) is bytes and len(raw) <= MAX_ARCHIVE
         and identity(raw)["bytes"] == expected["bytes"]
         and identity(raw)["sha256"] == expected["sha256"], "WHOLE_ARCHIVE_IDENTITY_MISMATCH")
    need([row["role"] for row in targets] == [row["role"] for row in FIXED_CONTRACT["targets"]]
         and [row["member"] for row in targets] == [row["member"] for row in FIXED_CONTRACT["targets"]],
         "EXACT_TEN_TARGET_ORDER")
    bodies, selected_rows, total = {}, [], 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            selected, members = checked_exact_members(archive, targets)
            if diagnostics is not None:
                diagnostics["complete_central_directory_headers"] = members
                diagnostics["stage"] = "checked-exact-ten-central-directory-headers"
            for target in targets:
                item, limit = selected[target["member"]], target["limit"]
                if diagnostics is not None:
                    diagnostics["stage"] = "target-size-or-compression-guard"
                    diagnostics["current_target"] = zip_target_diagnostic(
                        item, limit, dict(target, _diagnostic_archive_bytes=len(raw)),
                        len(selected_rows), total)
                need(type(limit) is int and limit >= 0 and type(item.file_size) is int
                     and 0 <= item.file_size <= limit and 0 <= item.compress_size <= len(raw)
                     and item.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
                     "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION")
                if diagnostics is not None:
                    diagnostics["current_target"]["size_or_compression_guard"]["state"] = "passed"
                    diagnostics["stage"] = "complete-member-read-CRC-identity-UTF8-before-total"
                with archive.open(item, "r") as stream:
                    body, eof = stream.read(limit + 1), stream.read(1)
                need(eof == b"" and len(body) == item.file_size <= limit, "ZIP_TARGET_COMPLETE_EOF")
                need((binascii.crc32(body) & 0xffffffff) == item.CRC, "ZIP_TARGET_CRC_MISMATCH")
                fact = identity(body)
                if target["identity"] is not None:
                    need(same_value(fact, target["identity"]), "WHOLE_TARGET_IDENTITY_MISMATCH")
                try:
                    text = body.decode("utf-8", "strict")
                except UnicodeDecodeError:
                    raise ReaderError("TARGET_NOT_STRICT_UTF8") from None
                need(text.encode("utf-8") == body, "TARGET_UTF8_ROUNDTRIP")
                total += len(body)
                if diagnostics is not None:
                    diagnostics["stage"] = "current-target-total-byte-guard"
                    diagnostics["current_target"]["total_guard"].update(
                        state="about-to-execute-original-unchanged-expression",
                        candidate_total_bytes=total, predicate_passed=total <= MAX_TARGET_TOTAL)
                need(total <= MAX_TARGET_TOTAL, "TEN_TARGET_TOTAL_BYTE_BOUND")
                if diagnostics is not None:
                    diagnostics["current_target"]["total_guard"]["state"] = "passed"
                bodies[target["role"]] = body
                selected_rows.append(dict(role=target["role"], member=item.filename,
                    identity=fact, CRC32=item.CRC, complete_EOF=True))
                if diagnostics is not None:
                    diagnostics["completed_targets"] = len(selected_rows)
    except ReaderError as error:
        if diagnostics is not None:
            diagnostics["failure"] = dict(type="ReaderError", code=str(error),
                stage=diagnostics["stage"])
            current = diagnostics["current_target"]
            if current is not None and str(error) == "ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION":
                current["size_or_compression_guard"]["state"] = "failed-original-guard"
            if current is not None and str(error) == "TEN_TARGET_TOTAL_BYTE_BOUND":
                current["total_guard"]["state"] = "failed-original-guard"
        raise
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError):
        raise ReaderError("ZIP_EXACT_TARGET_READ_OR_CRC_FAILED") from None
    need(len(bodies) == len(selected_rows) == len(members) == 10, "ALL_TEN_COMPLETE_BODIES")
    if diagnostics is not None:
        diagnostics["stage"] = "all-ten-original-bodies-complete"
    return bodies, selected_rows, members


def fixed_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["path"]) is str and str(PurePosixPath(pin["path"])) == pin["path"]
         and not PurePosixPath(pin["path"]).is_absolute()
         and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
         and type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["blob_sha"]) is str and len(pin["blob_sha"]) == 40
         and type(pin["sha256"]) is str and len(pin["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in pin["blob_sha"] + pin["sha256"]),
         "FIXED_COMPLETE_FOUR_FIELD_PIN")
    return pin


def read_fixed(root, pin):
    fixed_pin(pin)
    raw, fact = whole(root / pin["path"], max(pin["bytes"], 1))
    need(same_value(identity(raw), {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
         "COMPLETE_FIXED_SOURCE_IDENTITY")
    return raw, dict(pin=pin, **fact)


def input_contract(root, request_path, request_sha256):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root == Path.cwd()
         and root == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True),
         "EXACT_REPOSITORY_AND_CWD")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "EXACT_CPYTHON312_ISOLATED_ASSERTIONS")
    need(os.environ["GITHUB_REPOSITORY"] == FIXED_CONTRACT["repository"]
         and os.environ["GITHUB_REF"] == FIXED_CONTRACT["branch"]
         and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "EXACT_REPOSITORY_BRANCH_FIRST_ATTEMPT")
    need(request_path == root / PREFIX / "session-request.json", "FIXED_CURRENT_REQUEST_PATH")
    raw, fact = whole(request_path, 1 << 20)
    need(identity(raw)["sha256"] == request_sha256, "COMPLETE_CURRENT_REQUEST_SHA256")
    I = decode(raw)
    need(type(I) is dict and set(I) == {"schema", "contract", "sources"}
         and I["schema"] == "heptatorch.mean-comparisons.reader-output-parts.input.v1"
         and same_value(I["contract"], FIXED_CONTRACT)
         and set(I["sources"]) == {"program", "controls", "prior_input", "prior_program", "prior_workflow"},
         "EXACT_CLOSED_CURRENT_INPUT")
    need(I["sources"]["program"]["path"] == PREFIX + "read_complete_parts.py"
         and I["sources"]["controls"]["path"] == PREFIX + "source_controls.py"
         and root / I["sources"]["program"]["path"] == Path(__file__).resolve(strict=True),
         "ACTUAL_FIXED_CURRENT_PROGRAM")
    need(same_value(I["sources"]["prior_input"], FIXED_CONTRACT["prior_input"])
         and same_value(I["sources"]["prior_program"], FIXED_CONTRACT["prior_program"])
         and same_value(I["sources"]["prior_workflow"], FIXED_CONTRACT["reader_origin"]["workflow"]),
         "ALL_ORIGINAL_PRODUCER_SOURCE_PINS")
    bodies, facts = {}, {}
    for role, pin in I["sources"].items():
        bodies[role], facts[role] = read_fixed(root, pin)
    prior = decode(bodies["prior_input"])
    need(same_value(prior["program"], FIXED_CONTRACT["prior_program"]), "PRIOR_INPUT_EXACT_PRODUCER")
    return I, prior, dict(path=PREFIX + "session-request.json", **identity(raw)), dict(
        request=fact, sources=facts), bodies


def validate_original_records(bodies, prior):
    need(set(bodies) == {row["role"] for row in FIXED_CONTRACT["targets"]}, "CLOSED_TEN_ORIGINAL_FILES")
    report = decode(bodies["readback"])
    manifest = decode(bodies["archive-manifest"])
    original_archive = decode(bodies["archive-report"])
    need(type(report) is dict and report["schema"] == "heptatorch.stopped-seven-comparison-readback.v1"
         and report["status"] == "PASS_COMPLETE_SIX_STOPPED_COMPARISON_READBACK"
         and "primary" not in report and report["retention_errors"] == []
         and report["original_failed_run_reclassified"] is False
         and report["actual_native"] is False and report["actual_Torch"] is False
         and report["qualification_granted"] is False and report["full_PyTorch_qualification"] is False
         and report["native_requests_sent"] == 0 and type(report["native_requests_sent"]) is int,
         "WHOLE_ORIGINAL_SUCCESSFUL_READER_NOT_NATIVE_QUALIFICATION")
    need(type(report["original_run"]) is int and report["original_run"] == prior["run"]
         and type(report["original_job"]) is int and report["original_job"] == prior["job"]
         and report["original_head"] == prior["head"], "COMPLETE_ORIGINAL_FAILED_RUN_ORIGIN")
    run, job = report["original_run_state"], report["original_job_state"]
    need(run["id"] == prior["run"] and run["head_sha"] == prior["head"]
         and run["path"] == prior["workflow_path"] and run["status"] == "completed"
         and run["conclusion"] == "failure" and run["run_attempt"] == prior["run_attempt"]
         and job["id"] == prior["job"] and job["run_id"] == prior["run"]
         and job["head_sha"] == prior["head"] and job["status"] == "completed"
         and job["conclusion"] == "failure", "ORIGINAL_FAILED_STATES_REMAIN_FAILURE")
    for key in ("id", "name", "size_in_bytes", "digest"):
        need(same_value(report["complete_API_artifact"][key], prior["artifact"][key]),
             "ORIGINAL_PAX_ARTIFACT_METADATA")
    need(report["complete_API_artifact"]["expired"] is False
         and report["complete_API_artifact"]["workflow_run"]["id"] == prior["run"]
         and report["complete_API_artifact"]["workflow_run"]["head_sha"] == prior["head"],
         "ORIGINAL_PAX_ARTIFACT_ORIGIN")
    source, program = report["source_input"], report["program"]
    for fact, pin in ((source, FIXED_CONTRACT["prior_input"]), (program, FIXED_CONTRACT["prior_program"])):
        need(type(fact) is dict and set(fact) == {"path", "identity"}
             and type(fact["path"]) is str and PurePosixPath(fact["path"]).is_absolute()
             and fact["path"].endswith("/" + pin["path"])
             and same_value(fact["identity"], {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}),
             "PRIOR_READER_SOURCE_WHOLE_IDENTITY")
    source_root = source["path"][:-len(FIXED_CONTRACT["prior_input"]["path"])]
    need(program["path"] == source_root + FIXED_CONTRACT["prior_program"]["path"]
         and report["complete_fixed_inputs_unchanged"] is True
         and same_value(report["complete_fixed_inputs_after"], [source, program]),
         "ALL_ORIGINAL_READER_SOURCES_UNCHANGED")
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == [],
         "WHOLE_ORIGINAL_ARCHIVE_MANIFEST")
    archive = manifest["archive"]
    need(archive["path"] == "native-evidence.tar" and type(archive["size"]) is int
         and 0 < archive["size"] <= prior["archive_limit"]
         and same_value(report["complete_PAX"], dict(bytes=archive["size"], sha256=archive["sha256"])),
         "ORIGINAL_FULL_PAX_IDENTITY_JOIN")
    sums = archive["sha256"] + "  native-evidence.tar\n" + identity(bodies["archive-manifest"])["sha256"] + "  manifest.json\n"
    need(bodies["archive-sums"] == sums.encode("ascii"), "EXACT_ORIGINAL_TWO_CHECKSUM_LINES")
    need(original_archive["schema"] == "heptatorch.public4019-unified-native.complete-archive.v1"
         and original_archive["status"] == "PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK"
         and same_value(original_archive["complete_archive"], archive)
         and original_archive["complete_readback"]["archive_sha256"] == archive["sha256"],
         "ORIGINAL_ARCHIVE_REPORT_COMPLETE_JOIN")
    for role, field, filename, directory in (
            ("archive-manifest", "original_manifest", "manifest.json", prior["bundle_directory"]),
            ("archive-sums", "original_checksum_file", "SHA256SUMS", prior["bundle_directory"]),
            ("archive-report", "original_archive_readback", "archive-report.json", prior["status_directory"])):
        fact = report[field]
        path = PurePosixPath(fact["path"])
        need(path.is_absolute() and path.name == filename and path.parent.name == directory
             and same_value(fact["identity"], identity(bodies[role])), "ORIGINAL_CONTROL_FILE_FULL_IDENTITY")
    members = manifest["members"]
    need(type(members) is list and len({row["path"] for row in members}) == len(members),
         "UNIQUE_COMPLETE_ORIGINAL_MANIFEST_MEMBERS")
    for row in members:
        name = row["path"]
        path = PurePosixPath(name)
        need(type(name) is str and name and not path.is_absolute() and str(path) == name
             and all(part not in ("", ".", "..") for part in name.split("/")),
             "ORIGINAL_MANIFEST_CANONICAL_MEMBER")
    by_path = {row["path"]: row for row in members}
    requests = prior["requests"]
    need(len(requests) == 6 and len({row["role"] for row in requests}) == 6
         and len({row["member"] for row in requests}) == 6
         and [row["role"] for row in requests] == [row["role"] for row in FIXED_CONTRACT["targets"][:6]]
         and sum(row["expected_identity"] is not None for row in requests) == 2,
         "SIX_EXACT_ORIGINAL_REQUESTS")
    expected = {row["role"]: row for row in requests}
    rows = report["selected_complete_records"]
    need(type(rows) is list and len(rows) == 6 and len({row["role"] for row in rows}) == 6
         and {row["role"] for row in rows} == set(expected), "SIX_UNIQUE_SELECTED_REPORT_ROWS")
    selected_names = {row["member"] for row in requests}
    need([row["member"] for row in rows] == [row["path"] for row in members if row["path"] in selected_names],
         "ENTIRE_SELECTED_ORDER_MATCHES_ORIGINAL_MANIFEST")
    unique, joined, total = {}, [], 0
    for row in rows:
        role, request = row["role"], expected[row["role"]]
        need(row["member"] == request["member"] and request["member"] in by_path,
             "SELECTED_ROLE_AND_ORIGINAL_MEMBER_JOIN")
        member, body = by_path[request["member"]], bodies[role]
        fact = identity(body)
        need(same_value(row["original_member"], member) and member["kind"] == "file"
             and type(member["size"]) is int and 0 < member["size"] == len(body)
             and member["sha256"] == fact["sha256"] and same_value(row["identity"], fact)
             and row["whole_original_read_independently"] is True and row["complete_file_saved"] is True,
             "SELECTED_WHOLE_BODY_IDENTITY_AND_MANIFEST_JOIN")
        if request["expected_identity"] is not None:
            need(same_value(fact, request["expected_identity"]), "TWO_ORIGINAL_INDEX_IDENTITIES")
        key = (fact["blob_sha"], fact["bytes"], fact["sha256"])
        if key not in unique:
            unique[key] = "comparison-body-" + str(len(unique))
        need(row["body_role"] == unique[key], "EXACT_ORIGINAL_DEDUPLICATED_BODY_ROLE")
        total += len(body)
        joined.append(dict(role=role, original_member=request["member"], complete_identity=fact,
            previous_INDEX_identity_checked=request["expected_identity"] is not None,
            original_manifest_member=member, whole_saved_body_read=True))
    need(type(report["complete_archive_headers"]) is int
         and report["complete_archive_headers"] == len(members)
         and type(report["complete_selected_files"]) is int and report["complete_selected_files"] == 6
         and type(report["complete_selected_bytes"]) is int and report["complete_selected_bytes"] == total
         and type(report["complete_unique_bodies"]) is int and report["complete_unique_bodies"] == len(unique)
         and report["complete_original_body_roles"] == list(unique.values()),
         "ALL_ORIGINAL_COMPLETE_COUNTS_AND_BODY_ROLES")
    return dict(status="PASS_TEN_ORIGINAL_FILES_AND_ALL_COMPLETE_IDENTITY_JOINS",
        original_failed_run=prior["run"], original_failed_job=prior["job"], original_failed_head=prior["head"],
        reader_origin=FIXED_CONTRACT["reader_origin"], whole_reader_report=identity(bodies["readback"]),
        whole_original_manifest=identity(bodies["archive-manifest"]),
        whole_original_archive_report=identity(bodies["archive-report"]),
        whole_original_checksum_file=identity(bodies["archive-sums"]), complete_selected_files=joined,
        original_selected_bytes=total, original_archive_headers=len(members),
        original_failed_run_reclassified=False, old_archive_reopened=False,
        original_files_JSON_reserialized=False, actual_native=False, qualification=False)



def plan_parts(request_pin, bodies, selected, headers, archive_identity, joined):
    records, pending, expected = [], [], []
    for target in FIXED_CONTRACT["targets"]:
        raw = bodies[target["role"]]
        parts = []
        for chunk in split_blob_parts(raw):
            pin = dict(path=FIXED_CONTRACT["retained_parts_prefix"] + target["role"]
                       + "/part-%03d.txt" % chunk["ordinal"], **chunk["identity"])
            row = dict(ordinal=chunk["ordinal"], offset=chunk["offset"], pin=pin)
            parts.append(row)
            pending.append(dict(role=target["role"], ordinal=chunk["ordinal"],
                offset=chunk["offset"], pin=pin, raw=chunk["raw"]))
            expected.append(dict(role=target["role"], ordinal=chunk["ordinal"],
                offset=chunk["offset"], pin=pin, identity=chunk["identity"],
                POST_status=201, GET_status=200, complete_GET_readback=True,
                complete_UTF8_roundtrip=True, original_bytes_not_JSON_reserialized=True,
                fixed_repository=FIXED_CONTRACT["repository"], immutable_blob_only=True,
                refs_or_trees_or_commits_written=False))
        records.append(dict(role=target["role"], exact_member=target["member"],
            identity=identity(raw), part_count=len(parts), parts=parts,
            zero_byte_original_preserved=len(raw) == 0))
    need(len(records) == 10 and 10 <= len(pending) <= MAX_BLOB_PARTS
         and sum(len(x["raw"]) for x in pending) == sum(len(x) for x in bodies.values()),
         "COMPLETE_TEN_PART_PLAN_AND_FIXED_BUDGET")
    plan = dict(schema="heptatorch.mean-comparisons.complete-reader-output-immutable-parts.v1",
        status="COMPLETE_ORIGINAL_BYTE_PLAN_NOT_YET_UPLOADED",
        session_id=FIXED_CONTRACT["session_id"], repository=FIXED_CONTRACT["repository"],
        request=request_pin, reader_origin=FIXED_CONTRACT["reader_origin"],
        source_artifact=FIXED_CONTRACT["artifact"], archive_identity=archive_identity,
        complete_ZIP_member_headers=headers, complete_selected_member_identities=selected,
        complete_original_identity_joins=joined, files=records,
        original_file_count=10, original_total_bytes=sum(len(x) for x in bodies.values()),
        part_bytes=BLOB_PART_BYTES, exact_part_count=len(pending),
        original_files_JSON_reserialized=False, source_data_executed=False,
        old_archive_or_log_budget_reopened=False, refs_or_trees_or_commits_written=False,
        actual_native=False, qualification=False)
    return plan, pending, expected


def finish_manifest(plan, verified, receipt):
    count = plan["exact_part_count"]
    need(type(count) is int and 10 <= count <= MAX_BLOB_PARTS
         and len(verified) == receipt["blob_POSTs"] == receipt["blob_GETs"] == count
         and receipt["API_requests"] == receipt["storage_requests"] == 1
         and receipt["retries"] == 0, "ALL_PARTS_AND_EXACT_SINGLE_SESSION_BUDGET")
    out = dict(plan)
    out.update(status="PASS_ALL_TEN_ORIGINAL_FILES_AND_COMPLETE_IMMUTABLE_PARTS",
        all_complete_GET_verified=True, part_receipts=verified,
        network_budget=dict(API_requests=1, storage_requests=1,
            blob_POSTs=count, blob_GETs=count, automatic_retries=0))
    return out


def loaded_module(root, pin, name):
    raw, unused = read_fixed(root, pin)
    module = types.ModuleType(name)
    module.__file__ = str(root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def capture(args):
    token = os.environ.pop("HEPTA_IMMUTABLE_PART_TOKEN", None)
    root = Path(args.repository).absolute()
    I, prior, request_pin, fixed_before, unused_bodies = input_contract(
        root, Path(args.request).absolute(), args.request_sha256)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = Path(args.output).absolute()
    need(runner in output.parents, "CAPTURE_OUTPUT_IN_REAL_RUNNER_TEMP")
    output = fresh_output(output, root)
    receipt = dict(schema="heptatorch.mean-comparisons.immutable-parts-network-receipt.v1",
        status="ENTERED_NOT_DISPATCHED", session_id=FIXED_CONTRACT["session_id"],
        API_requests=0, storage_requests=0, blob_POSTs=0, blob_GETs=0, retries=0,
        blob_requests_per_method_max=MAX_BLOB_PARTS, fixed_sources=fixed_before,
        token_value_retained=False, signed_URL_retained=False,
        refs_or_trees_or_commits_written=False, old_archive_or_logs_reopened=False)
    plan, verified, failure = None, [], None
    zip_diagnostics = {}
    command_token = secrets.token_hex(24)
    try:
        source = loaded_module(root, I["sources"]["controls"], "fixed_complete_parts_source_reader")
        source_proof = source.read_complete_source(
            sys.modules[__name__], root, I, Path(args.source_report).absolute(), request_pin, fixed_before)
        save(output / "complete-source-readback.json", source_proof)
        need(type(token) is str and token, "ACTIONS_READ_CONTENTS_WRITE_TOKEN_REQUIRED")
        deadline = time.monotonic() + FIXED_CONTRACT["limits"]["network_wall_seconds"]
        raw = download_once(FIXED_CONTRACT, output, receipt, token, deadline)
        expected_zip = dict(bytes=FIXED_CONTRACT["artifact"]["archive_bytes"],
                            sha256=FIXED_CONTRACT["artifact"]["archive_sha256"])
        bodies, selected, headers = unpack_bundle(raw, expected_zip, FIXED_CONTRACT["targets"],
                                                  diagnostics=zip_diagnostics)
        records = output / "complete-originals"
        records.mkdir()
        for target in FIXED_CONTRACT["targets"]:
            body = bodies[target["role"]]
            with (records / target["member"]).open("xb") as stream:
                need(stream.write(body) == len(body), "COMPLETE_ORIGINAL_LOCAL_WRITE")
            actual, unused = whole(records / target["member"], max(len(body), 1))
            need(actual == body, "COMPLETE_ORIGINAL_LOCAL_READBACK")
        joined = validate_original_records(bodies, prior)
        plan, pending, expected_receipts = plan_parts(request_pin, bodies, selected, headers, identity(raw), joined)
        plan["complete_offline_SOURCE_readback"] = source_proof
        receipt["blob_requests_per_method_max"] = len(pending)
        save(output / "complete-upload-plan.json", plan)
        expected_counts = dict(receipt, API_requests=1, storage_requests=1,
            blob_POSTs=len(pending), blob_GETs=len(pending))
        predicted = finish_manifest(plan, expected_receipts, expected_counts)
        predicted_stream, predicted_frame = manifest_frames(encoded(predicted),
            dict(session_id=FIXED_CONTRACT["session_id"], reader_run=51504012083,
                 artifact_id=17740057012), command_token)
        need(token.encode("utf-8") not in predicted_stream, "TOKEN_ABSENT_FROM_ALL_PUBLIC_MANIFEST_BYTES")
        save(output / "complete-console-preflight.json", dict(
            status="COMPLETE_FINAL_MANIFEST_SIZE_PREFLIGHT_BEFORE_ANY_POST",
            predicted_frame=predicted_frame, exact_parts=len(pending),
            immutable_blob_POSTs_started=0, immutable_blob_GETs_started=0))
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        for ordinal, chunk in enumerate(pending):
            intent = {key: chunk[key] for key in ("role", "ordinal", "offset", "pin")}
            save(output / ("part-intent-%03d.json" % ordinal), intent)
            verified_one = immutable_blob_roundtrip(chunk["raw"], token, opener, receipt, deadline)
            row = dict(intent, **verified_one)
            need(same_value(row, expected_receipts[ordinal]), "COMPLETE_EXACT_PART_RECEIPT")
            verified.append(row)
            save(output / ("part-receipt-%03d.json" % ordinal), row)
        result = finish_manifest(plan, verified, receipt)
        receipt["status"] = "PASS_ALL_FIXED_NETWORK_OPERATIONS_COMPLETE"
        del token
        token = None
        unused_I, unused_prior, after_pin, after_facts, unused_bodies = input_contract(
            root, Path(args.request).absolute(), args.request_sha256)
        need(same_value(after_pin, request_pin) and same_value(after_facts, fixed_before),
             "ALL_CURRENT_READER_SOURCES_PHYSICALLY_UNCHANGED")
        for target in FIXED_CONTRACT["targets"]:
            body, unused = whole(records / target["member"], max(len(bodies[target["role"]]), 1))
            need(body == bodies[target["role"]], "ALL_TEN_LOCAL_ORIGINALS_RECHECKED")
        save(output / "complete-fixed-sources-after.json", after_facts)
    except BaseException as error:
        failure = safe_error(error)
        receipt["status"] = "FAIL_CLOSED_NO_RETRY"
        receipt["failure"] = failure
        result = dict(schema="heptatorch.mean-comparisons.complete-reader-output-immutable-parts.failure.v1",
            status="FAIL_CLOSED_ORIGINALS_OR_IMMUTABLE_PART_TRANSPORT",
            session_id=FIXED_CONTRACT["session_id"], request=request_pin,
            reader_origin=FIXED_CONTRACT["reader_origin"], source_artifact=FIXED_CONTRACT["artifact"],
            failure=failure, complete_plan=plan, complete_verified_part_receipts=verified,
            complete_ZIP_diagnostics=zip_diagnostics,
            network_receipt=receipt, original_failed_run_reclassified=False,
            old_archive_or_logs_reopened=False, automatic_retry=False,
            refs_or_trees_or_commits_written=False, actual_native=False, qualification=False)
    finally:
        token = None
    save(output / "network-receipt.json", receipt)
    save(output / "immutable-parts-manifest.json", result)
    stream, frame = manifest_frames(encoded(result),
        dict(session_id=FIXED_CONTRACT["session_id"], reader_run=51504012083,
             artifact_id=17740057012), command_token)
    save(output / "console-frame-receipt.json", frame)
    sys.stdout.buffer.write(stream)
    sys.stdout.buffer.flush()
    return 1 if failure is not None else 0


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--request", required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--source-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        return capture(args)
    except BaseException as error:
        # Only sanitized fixed codes are emitted before a fresh receipt directory exists.
        print(json.dumps(dict(status="FAIL_BEFORE_NETWORK_OR_OUTPUT", error=safe_error(error)),
                         sort_keys=True, allow_nan=False), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
