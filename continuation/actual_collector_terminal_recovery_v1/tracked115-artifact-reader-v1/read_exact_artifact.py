#!/usr/bin/env python3
"""One exact tracked115 artifact session. SOURCE mode performs no network IO."""
import argparse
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

REQUEST_PIN = json.loads(r'''{"path":"continuation/actual_collector_terminal_recovery_v1/tracked115-artifact-reader-v1/session-request.json","blob_sha":"37db93cc93da5f7f5ca3fde28a973952ac180b0c","bytes":1863,"sha256":"858cf334471b103cfadd2e931c538461c8763ffa05fee61260990ca55e076faf"}''')
MAX_ARCHIVE = 2097152
MAX_MEMBER = 2097152
MAX_ENTRIES = 8192
PART_BYTES = 16384
CONSOLE_BYTES = 2097152
CONSOLE_RESERVE = 65536
MARKER = "TRACKED115-ARTIFACT-REPORT "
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
    need(value["repository"] == "TrillionniumFoundation/HeptaTorch"
         and value["artifact"]["id"] == 17700487853
         and value["source_run_id"] == 51423955406
         and value["source_job_id"] == 158899378244
         and value["limits"]["archive_bytes"] == MAX_ARCHIVE
         and value["limits"]["target_member_bytes"] == MAX_MEMBER
         and value["limits"]["zip_entries"] == MAX_ENTRIES
         and value["limits"]["part_bytes"] == PART_BYTES
         and value["limits"]["console_rendered_bytes"] == CONSOLE_BYTES,
         "FIXED_SESSION_AND_LIMITS_REQUIRED")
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


def download_once(request, output, receipt):
    token = os.environ.pop("HEPTA_ARTIFACT_READ_TOKEN", "")
    need(type(token) is str and len(token) > 0, "READ_ONLY_ACTIONS_TOKEN_REQUIRED")
    url = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/17700487853/zip"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    api = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "Authorization": "Bearer " + token,
        "User-Agent": "HeptaTorch fixed single-session artifact reader"}, method="GET")
    deadline = time.monotonic() + request["limits"]["network_wall_seconds"]
    timeout = request["limits"]["network_socket_seconds"]
    receipt["API_request_started_UTC"] = utc()
    receipt["API_endpoint"] = url
    save(output / "API-request-intent.json", dict(session_id=request["session_id"],
         artifact_id=17700487853, fixed_endpoint=url, method="GET", started_UTC=receipt["API_request_started_UTC"],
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


def capture(request, request_raw, request_fact, args, output, program_identity):
    need(os.environ.get("GITHUB_REPOSITORY") == request["repository"]
         and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
         and os.environ.get("GITHUB_EVENT_NAME") == "push"
         and os.environ.get("GITHUB_REF") == "refs/heads/hia/continuation-20261215",
         "FIRST_AUTHORIZED_BRANCH_PUSH_ATTEMPT_ONLY")
    need(args.source_report is not None, "COMPLETE_OFFLINE_SOURCE_REPORT_REQUIRED")
    source_raw, source_fact = whole(args.source_report, 1048576)
    source = decode(source_raw)
    need(source["status"] == "PASS_18_OFFLINE_READER_SOURCE_CONTROLS"
         and source["request"] == REQUEST_PIN and source["program_identity"] == program_identity
         and [r["name"] for r in source["checks"]] == list(SOURCE_NAMES)
         and all(r["status"] == "PASS" for r in source["checks"])
         and source["actual_network"] is False and source["actual_archive_session"] is False
         and source["API_requests"] == source["storage_requests"] == 0,
         "ALL18_REAL_OFFLINE_SOURCE_CONTROLS_BEFORE_SESSION")
    receipt = dict(schema="heptatorch.fixed-artifact.single-session.v1", status="OPENED_NO_REQUEST_YET",
        session_id=request["session_id"], request=REQUEST_PIN, source_run_id=request["source_run_id"],
        source_job_id=request["source_job_id"], source_head=request["source_head"],
        artifact=request["artifact"], target=request["target"], started_UTC=utc(),
        API_requests=0, storage_requests=0, retries=0, complete_error=None,
        request_fact=request_fact, offline_SOURCE_report=source_fact, program_identity=program_identity,
        old_R104_session_reopened=False, original115_log_fetched=False,
        repository_writes=False, actual_native=False, actual_Torch=False,
        numerical_qualification=False, signed_URLs_or_credentials_retained=False)
    save(output / "session-opened.json", receipt)
    primary, stream = None, None
    try:
        raw = download_once(request, output, receipt)
        zexpected = dict(bytes=request["artifact"]["archive_bytes"],
                         sha256=request["artifact"]["archive_sha256"])
        report, member, members = unpack_zip(raw, zexpected, request["target"]["identity"],
                                             request["target"]["unique_member_suffix"])
        receipt["archive_identity"] = identity(raw)
        receipt["report_identity"] = identity(report)
        receipt["matched_member"] = member
        receipt["ZIP_member_count"] = len(members)
        receipt["ZIP_members_manifest"] = save(output / "zip-members.json", members)
        receipt["retained_report"] = save(output / "source-report.json", report)
        need(whole(args.source_report, 1048576) == (source_raw, source_fact)
             and request_input(args.repository, args.request)[1:] == (request_raw, request_fact),
             "COMPLETE_READER_SOURCE_INPUTS_UNCHANGED")
        context = dict(session_id=request["session_id"], source_run_id=request["source_run_id"],
                       source_job_id=request["source_job_id"], source_head=request["source_head"],
                       artifact_id=17700487853, archive_identity=identity(raw),
                       matched_member=member, ZIP_member_count=len(members),
                       API_requests=receipt["API_requests"], storage_requests=receipt["storage_requests"],
                       whole_ZIP_verified=True, exactly_one_member_decompressed=True,
                       no_numerical_qualification_claim=True)
        token = secrets.token_hex(32)
        stream, facts = build_frames(report, context, token)
        receipt["console"] = facts
        receipt["emitted_stream"] = save(output / "complete-frames.stdout", stream)
        receipt["status"] = "CLOSED_PASS_WHOLE_FIXED_ARTIFACT_AND_REPORT_BYTES_ONLY"
    except BaseException as error:
        primary = error
        receipt["complete_error"] = safe_error(error)
        receipt["status"] = "CLOSED_FAILED_NO_RETRY"
    receipt["finished_UTC"] = utc()
    save(output / "session-result.json", receipt)
    if primary is not None:
        sys.stdout.buffer.write(packet(dict(kind="failure", session_id=request["session_id"],
            error=receipt["complete_error"], API_requests=receipt["API_requests"],
            storage_requests=receipt["storage_requests"], no_report_parts_emitted=True,
            retry_permitted=False)))
        sys.stdout.buffer.flush()
        return 1
    need(stream is not None and len(stream) + CONSOLE_RESERVE <= CONSOLE_BYTES,
         "WHOLE_BUDGET_BEFORE_FIRST_PART")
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
            source_controls(request, output, program_identity)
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
