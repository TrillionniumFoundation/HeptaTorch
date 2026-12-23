#!/usr/bin/env python3
"""Read exact failed admitted-optimizer30 reports through one bounded HTTP range session."""
import argparse
import base64
from collections import OrderedDict
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

MARKER = "HEPTATORCH_ALLOCATION_RECOVERY_V1 "
PART = 24576

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete saved bytes changed")
    return dict(path=path.name, **identity(raw))

def safe_host(url):
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").lower()
    need(parsed.scheme == "https" and parsed.username is None and parsed.password is None
         and parsed.port in (None, 443)
         and any(host.endswith(suffix) for suffix in
                 (".blob.core.windows.net", ".amazonaws.com", ".githubusercontent.com")),
         "unexpected signed artifact host")

def response_range(response, start, end, total):
    need(response.status == 206, "server did not honor the exact byte range")
    match = re.fullmatch(r"bytes ([0-9]+)-([0-9]+)/([0-9]+)", response.headers.get("Content-Range", ""))
    need(match is not None and tuple(map(int, match.groups())) == (start, end, total),
         "exact Content-Range mismatch")
    need(response.headers.get("Content-Encoding", "identity") == "identity", "range content encoding")
    declared = response.headers.get("Content-Length")
    need(declared is None or int(declared) == end - start + 1, "range Content-Length mismatch")
    raw = response.read(end - start + 2)
    need(len(raw) == end - start + 1, "short or overlong range response")
    return raw

class RangeFile(io.RawIOBase):
    """zipfile sees one seekable byte sequence; every actual fetch has a strict budget."""
    def __init__(self, size, fetch, limits):
        super().__init__()
        need(type(size) is int and size > 0, "positive archive size")
        self.size, self.fetch, self.limits = size, fetch, limits
        self.position, self.transferred, self.cache_bytes = 0, 0, 0
        self.ranges, self.cache = [], OrderedDict()
        self.requested_bytes, self.reserved_body_bytes = 0, 0
        self.attempts = []

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        need(type(offset) is int and whence in (0, 1, 2), "bounded seek arguments")
        target = offset + (0 if whence == 0 else self.position if whence == 1 else self.size)
        need(0 <= target <= self.size, "seek outside fixed archive")
        self.position = target
        return target

    def read(self, amount=-1):
        need(type(amount) is int and amount >= -1, "integer range read")
        amount = self.size - self.position if amount < 0 else min(amount, self.size - self.position)
        if amount == 0:
            return b""
        need(amount <= self.limits["max_single_range_bytes"], "single read exceeds explicit range bound")
        start, end = self.position, self.position + amount
        for key, raw in list(self.cache.items()):
            left, right = key
            if left <= start and end <= right:
                self.cache.move_to_end(key)
                self.position = end
                return raw[start-left:end-left]
        block = self.limits["cache_block_bytes"]
        left = (start // block) * block if amount <= block else start
        right = min(self.size, max(left + block, end)) if amount <= block else end
        length = right - left
        # response_range reads requested length plus one byte to reject an
        # overlong response. Reserve that entire read bound before attempting
        # I/O; failed requests never refund bytes or request slots.
        reserved = length + 1
        need(not any(row["start"] == left and row["end_exclusive"] == right
                     and row["status"] != "CONFIRMED_COMPLETE_RANGE" for row in self.attempts),
             "failed exact range is not retried")
        need(reserved <= self.limits["max_single_range_bytes"]
             and self.reserved_body_bytes + reserved <= self.limits["max_transferred_bytes"]
             and len(self.attempts) < self.limits["max_requests"], "range resource budget exhausted")
        attempt = dict(start=left, end_exclusive=right, requested_range_bytes=length,
                       reserved_response_read_bytes=reserved, status="RESERVED_BEFORE_FETCH")
        self.requested_bytes += length
        self.reserved_body_bytes += reserved
        self.attempts.append(attempt)
        try:
            raw = self.fetch(left, right - 1)
            if type(raw) is bytes:
                attempt["returned_body_bytes"] = len(raw)
            need(type(raw) is bytes and len(raw) == length, "complete requested range body")
        except Exception:
            attempt["status"] = "FAILED_FETCH_OR_RANGE_VALIDATION"
            attempt["error"] = traceback.format_exc()
            raise
        observed_identity = identity(raw)
        self.transferred += length
        self.ranges.append(dict(start=left, end_exclusive=right, identity=observed_identity))
        attempt.update(status="CONFIRMED_COMPLETE_RANGE", complete_identity=observed_identity)
        if length <= self.limits["max_cache_bytes"]:
            while self.cache and self.cache_bytes + length > self.limits["max_cache_bytes"]:
                _, removed = self.cache.popitem(last=False)
                self.cache_bytes -= len(removed)
            self.cache[(left, right)] = raw
            self.cache_bytes += length
        self.position = end
        return raw[start-left:end-left]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def api_json(repo, relative, token):
    need(relative.startswith("/") and not relative.startswith("//"), "fixed relative API path")
    request = urllib.request.Request("https://api.github.com/repos/" + repo + relative,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "heptatorch-exact-artifact-recovery"})
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as response:
            need(response.status == 200, "GitHub metadata status")
            raw = response.read(2097153)
    except urllib.error.HTTPError as error:
        raise RuntimeError("GitHub metadata HTTP " + str(error.code)) from None
    except urllib.error.URLError:
        raise RuntimeError("GitHub metadata transport failed") from None
    need(len(raw) <= 2097152, "metadata size bound")
    return raw, json.loads(raw)

def signed_artifact_url(repo, artifact, token):
    request = urllib.request.Request(
        "https://api.github.com/repos/" + repo + "/actions/artifacts/" + str(artifact) + "/zip",
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "heptatorch-exact-artifact-recovery"})
    try:
        response = urllib.request.build_opener(NoRedirect).open(request, timeout=30)
    except urllib.error.HTTPError as error:
        if error.code not in (301, 302, 303, 307, 308):
            raise RuntimeError("GitHub artifact redirect HTTP " + str(error.code)) from None
        response = error
    except urllib.error.URLError:
        raise RuntimeError("GitHub artifact redirect transport failed") from None
    try:
        need(response.status in (301, 302, 303, 307, 308), "one explicit artifact redirect required")
        url = response.headers.get("Location", "")
        safe_host(url)
        return url
    finally:
        response.close()

def actual_fetch(url, total):
    def fetch(start, end):
        request = urllib.request.Request(url, headers={
            "Range": "bytes=%d-%d" % (start, end), "Accept-Encoding": "identity",
            "User-Agent": "heptatorch-exact-artifact-recovery"})
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=45) as response:
                safe_host(response.geturl())
                return response_range(response, start, end, total)
        except urllib.error.HTTPError as error:
            raise RuntimeError("Artifact range HTTP " + str(error.code)) from None
        except urllib.error.URLError:
            raise RuntimeError("Artifact range transport failed") from None
    return fetch

def selected_members(source, selectors, limits, output):
    rows, used, total, attempted = [], set(), 0, 0
    with zipfile.ZipFile(source, "r", allowZip64=True) as archive:
        entries = archive.infolist()
        need(len(entries) <= limits["max_archive_members"], "archive member count bound")
        names = [row.filename for row in entries]
        need(len(names) == len(set(names)), "duplicate archive names")
        selected = []
        index = []
        for selector in selectors:
            suffix, role = selector["suffix"], selector["role"]
            matches = [row for row in entries if row.filename == suffix or row.filename.endswith("/" + suffix)]
            need(len(matches) <= 1, "ambiguous exact suffix for " + role)
            info = matches[0] if matches else None
            selected.append((selector, info))
            fact = dict(role=role, requested_suffix=suffix, present=info is not None)
            if info is not None:
                fact.update(archive_path=info.filename, original_bytes=info.file_size,
                    compressed_bytes=info.compress_size, compression_method=info.compress_type,
                    zip_crc32=info.CRC, header_offset=info.header_offset,
                    encrypted=bool(info.flag_bits & 1), is_directory=info.is_dir())
            index.append(fact)
        index_pin = save(output / "selection-index.json", encode(dict(
            schema="heptatorch.allocation-recovery.original-member-index.v1",
            archive_members=len(entries), complete_requested_metadata=index,
            metadata_only=True, selected_member_bytes_verified=False)))
        for (selector, info), fact in zip(selected, index):
            row = dict(fact, attempted_member_read=False, attempted_member_bytes=0,
                       complete_member_read=False, attempted_selected_bytes_before=attempted)
            rows.append(row)
            if info is None:
                row["status"] = "ABSENT_IN_ORIGINAL_ARCHIVE"
                continue
            reasons = []
            if info.is_dir(): reasons.append("directory")
            if info.filename in used: reasons.append("already selected by another role")
            if info.flag_bits & 1: reasons.append("encrypted member")
            if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                reasons.append("unsupported compression method")
            if not (0 <= info.file_size <= limits["max_member_bytes"]):
                reasons.append("original member size outside fixed bound")
            if not (0 <= info.compress_size <= limits["max_member_bytes"]):
                reasons.append("compressed member size outside fixed bound")
            if not (0 <= info.header_offset < source.size):
                reasons.append("header offset outside original artifact")
            used.add(info.filename)
            if reasons:
                row.update(status="NOT_READ_METADATA_BOUND", complete_member_read=False,
                           refusal_reasons=reasons)
                continue
            if attempted + info.file_size > limits["max_selected_bytes"]:
                row.update(status="NOT_READ_TOTAL_SELECTED_BOUND", complete_member_read=False,
                           remaining_selected_budget_bytes=limits["max_selected_bytes"] - attempted)
                continue
            attempted += info.file_size
            row.update(attempted_member_read=True, attempted_member_bytes=info.file_size,
                       attempted_selected_bytes_after=attempted)
            try:
                with archive.open(info, "r") as stream:
                    raw = stream.read(info.file_size + 1)
                need(len(raw) == info.file_size, "whole selected member read")
                retained = save(output / (selector["role"] + (".json" if selector["json"] else ".bin")), raw)
                total += len(raw)
                row.update(status="COMPLETE_ORIGINAL_MEMBER", complete_member_read=True,
                           retained=retained)
                if selector["json"]:
                    value = json.loads(raw)
                    need(type(value) is dict, "original report object")
                    row["complete_top_level_keys"] = list(value.keys())
                    row["diagnostic_projection"] = (value if selector.get("complete_json", False) else
                        {key:value[key] for key in selector["fields"] if key in value})
                elif len(raw) <= limits["max_console_stderr_bytes"]:
                    try:
                        row["complete_utf8"] = raw.decode("utf-8", "strict")
                    except UnicodeDecodeError:
                        row["complete_base64"] = base64.b64encode(raw).decode("ascii")
                else:
                    row["console_text_omitted"] = "Complete original binary retained; exceeds explicit console bound."
            except Exception:
                row["status"] = "FAILED_ORIGINAL_MEMBER_RECOVERY"
                row["error"] = traceback.format_exc()
        return dict(archive_members=len(entries), complete_selected_bytes=total,
                    attempted_selected_bytes=attempted,
                    original_member_index=index_pin, members=rows)

def emit_file(path):
    raw = path.read_bytes()
    full = identity(raw)
    count = (len(raw) + PART - 1) // PART
    print(MARKER + json.dumps(dict(kind="begin", name=path.name, identity=full, part_count=count), sort_keys=True), flush=True)
    for ordinal in range(count):
        part = raw[ordinal*PART:(ordinal+1)*PART]
        print(MARKER + json.dumps(dict(kind="part", name=path.name, ordinal=ordinal,
            offset=ordinal*PART, identity=identity(part), base64=base64.b64encode(part).decode("ascii")), sort_keys=True), flush=True)
    print(MARKER + json.dumps(dict(kind="end", name=path.name, identity=full, part_count=count), sort_keys=True), flush=True)

def selftest(limits):
    checks = []
    for force_zip64 in (False, True):
        buffer = io.BytesIO()
        old_limit = zipfile.ZIP64_LIMIT
        try:
            if force_zip64:
                zipfile.ZIP64_LIMIT = 0
            with zipfile.ZipFile(buffer, "w", allowZip64=True) as archive:
                for name, method, body in [
                    ("prefix/a/report.json", zipfile.ZIP_STORED, b'{"status":"FAIL","error":"original failure"}\n'),
                    ("prefix/b/stderr", zipfile.ZIP_DEFLATED, b"unmodified stderr\n" * 40)]:
                    entry = zipfile.ZipInfo(name)
                    entry.compress_type = method
                    with archive.open(entry, "w", force_zip64=force_zip64) as stream:
                        stream.write(body)
        finally:
            zipfile.ZIP64_LIMIT = old_limit
        raw = buffer.getvalue()
        reader = RangeFile(len(raw), lambda start,end:raw[start:end+1], limits)
        with zipfile.ZipFile(reader, "r", allowZip64=True) as archive:
            need(archive.read("prefix/a/report.json") == b'{"status":"FAIL","error":"original failure"}\n',
                 "original stored JSON bytes")
            need(archive.read("prefix/b/stderr") == b"unmodified stderr\n" * 40,
                 "original deflated stderr bytes")
        need(not force_zip64 or b"PK\x06\x06" in raw, "actual Zip64 end record exercised")
        checks.append(dict(case="zip64" if force_zip64 else "zip32", status="PASS",
                           requested_bytes=reader.transferred, requests=len(reader.ranges)))
    class FakeResponse:
        def __init__(self, status, headers, body):
            self.status, self.headers, self.body = status, headers, body
        def read(self, bound):
            return self.body[:bound]
    need(response_range(FakeResponse(206, {"Content-Range":"bytes 3-5/10","Content-Length":"3"}, b"abc"),
                        3, 5, 10) == b"abc", "exact206 positive control")
    bad = [
        FakeResponse(200, {"Content-Range":"bytes 3-5/10"}, b"abc"),
        FakeResponse(206, {"Content-Range":"bytes 2-4/10"}, b"abc"),
        FakeResponse(206, {"Content-Range":"bytes 3-5/11"}, b"abc"),
        FakeResponse(206, {"Content-Range":"bytes 3-5/10"}, b"ab"),
        FakeResponse(206, {"Content-Range":"bytes 3-5/10"}, b"abcd"),
        FakeResponse(206, {"Content-Range":"bytes 3-5/10","Content-Encoding":"gzip"}, b"abc")]
    for ordinal, response in enumerate(bad):
        try:
            response_range(response, 3, 5, 10)
        except ValueError:
            checks.append(dict(case="invalid-range-%d" % ordinal, status="REJECTED"))
        else:
            raise AssertionError("invalid HTTP range accepted")
    tiny = dict(limits, max_transferred_bytes=2)
    try:
        RangeFile(10, lambda start,end:b"x"*(end-start+1), tiny).read(1)
    except ValueError:
        checks.append(dict(case="network-budget-before-fetch", status="REJECTED"))
    else:
        raise AssertionError("range budget not enforced")
    # This actual ZIP reproduces the observed failure: an oversized optional
    # report between two small diagnostics must not discard the latter.
    import tempfile
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr("fixed/first.json", b'{"status":"FAIL"}' + b"\n")
        archive.writestr("fixed/oversized.json", b"x" * 129)
        archive.writestr("fixed/last.stderr", b"complete original stderr\n")
    blob = data.getvalue()
    selected_limits = dict(limits, max_member_bytes=128, max_selected_bytes=128)
    selectors = [
        dict(role="first", suffix="fixed/first.json", json=True, fields=[], complete_json=True),
        dict(role="oversized", suffix="fixed/oversized.json", json=True, fields=[]),
        dict(role="last", suffix="fixed/last.stderr", json=False)]
    with tempfile.TemporaryDirectory(prefix="hepta-range-selected-") as temporary:
        observed = selected_members(
            RangeFile(len(blob), lambda start,end:blob[start:end+1], selected_limits),
            selectors, selected_limits, Path(temporary))
        need([row["status"] for row in observed["members"]] == [
            "COMPLETE_ORIGINAL_MEMBER", "NOT_READ_METADATA_BOUND", "COMPLETE_ORIGINAL_MEMBER"],
            "bounded oversized member does not prevent later complete diagnostics")
        need((Path(temporary) / "first.json").read_bytes() == b'{"status":"FAIL"}' + b"\n"
             and (Path(temporary) / "last.bin").read_bytes() == b"complete original stderr\n"
             and not (Path(temporary) / "oversized.json").exists(),
             "small members preserved exactly; oversized member not decompressed or saved")
        need(json.loads((Path(temporary) / "selection-index.json").read_bytes())
             ["complete_requested_metadata"][1]["original_bytes"] == 129,
             "whole original metadata saved before member reads")
        need(observed["members"][0]["diagnostic_projection"] == {"status":"FAIL"},
             "explicit complete JSON retains all fields even with an empty projection list")
        checks.append(dict(case="oversized-between-complete-diagnostics", status="PASS",
                           selected_original_bytes=observed["complete_selected_bytes"]))
    # Reserve before a complete read can fail its CRC: the next member must
    # not regain bytes already consumed by the failed attempt.
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("fixed/crc-first.bin", b"A" * 32)
        archive.writestr("fixed/exceeds-remaining.bin", b"B" * 48)
        archive.writestr("fixed/last-small.bin", b"later-raw-bytes\n")
    damaged = bytearray(data.getvalue())
    central = damaged.index(b"PK\x01\x02")
    expected_crc = int.from_bytes(damaged[central+16:central+20], "little")
    damaged[central+16:central+20] = (expected_crc ^ 1).to_bytes(4, "little")
    blob = bytes(damaged)
    selected_limits = dict(limits, max_member_bytes=128, max_selected_bytes=64)
    selectors = [
        dict(role="crc-first", suffix="fixed/crc-first.bin", json=False),
        dict(role="exceeds-remaining", suffix="fixed/exceeds-remaining.bin", json=False),
        dict(role="last-small", suffix="fixed/last-small.bin", json=False)]
    opened = []
    original_open = zipfile.ZipFile.open
    def observed_open(self, name, mode="r", pwd=None, *, force_zip64=False):
        if mode == "r":
            opened.append(name.filename if isinstance(name, zipfile.ZipInfo) else name)
        return original_open(self, name, mode, pwd, force_zip64=force_zip64)
    with tempfile.TemporaryDirectory(prefix="hepta-range-crc-budget-") as temporary:
        zipfile.ZipFile.open = observed_open
        try:
            observed = selected_members(
                RangeFile(len(blob), lambda start,end:blob[start:end+1], selected_limits),
                selectors, selected_limits, Path(temporary))
        finally:
            zipfile.ZipFile.open = original_open
        need([row["status"] for row in observed["members"]] == [
            "FAILED_ORIGINAL_MEMBER_RECOVERY", "NOT_READ_TOTAL_SELECTED_BOUND",
            "COMPLETE_ORIGINAL_MEMBER"], "failed CRC consumes attempted selected budget")
        first, refused, last = observed["members"]
        need("BadZipFile" in first["error"] and "CRC" in first["error"]
             and first["attempted_member_read"] is True
             and first["attempted_member_bytes"] == 32
             and first["complete_member_read"] is False,
             "actual complete decompression ends in original CRC refusal")
        need(refused["attempted_member_read"] is False
             and refused["remaining_selected_budget_bytes"] == 32
             and opened == ["fixed/crc-first.bin", "fixed/last-small.bin"],
             "later oversized remainder is not opened or decompressed")
        need(observed["attempted_selected_bytes"] == 48
             and observed["complete_selected_bytes"] == 16
             and not (Path(temporary) / "crc-first.bin").exists()
             and not (Path(temporary) / "exceeds-remaining.bin").exists()
             and (Path(temporary) / "last-small.bin").read_bytes() == b"later-raw-bytes\n",
             "failed attempt retained as error; later within-budget original bytes saved")
        checks.append(dict(case="bad-crc-reserves-selected-budget-before-next-member",
                           status="PASS", attempted_selected_bytes=48,
                           complete_selected_bytes=16, complete_opened_members=opened))
    # Actual fetch exceptions consume declared read reservations and request
    # slots, even though no successful response body can be asserted.
    calls = []
    def failing_fetch(start, end):
        calls.append((start, end))
        raise OSError("controlled failed HTTP fetch")
    attempt_limits = dict(limits, cache_block_bytes=4, max_single_range_bytes=16,
                          max_transferred_bytes=10, max_requests=3)
    reader = RangeFile(64, failing_fetch, attempt_limits)
    for offset in (0, 4):
        reader.seek(offset)
        try:
            reader.read(4)
        except OSError:
            pass
        else:
            raise AssertionError("controlled fetch failure unexpectedly returned")
    reader.seek(0)
    try:
        reader.read(4)
    except ValueError as error:
        need(str(error) == "failed exact range is not retried", "explicit no-retry refusal")
    else:
        raise AssertionError("failed exact HTTP request was retried")
    reader.seek(8)
    try:
        reader.read(4)
    except ValueError:
        pass
    else:
        raise AssertionError("failed fetch reservations did not exhaust total budget")
    need(calls == [(0, 3), (4, 7)] and reader.requested_bytes == 8
         and reader.reserved_body_bytes == 10 and len(reader.attempts) == 2
         and reader.transferred == 0 and reader.ranges == []
         and all(row["status"] == "FAILED_FETCH_OR_RANGE_VALIDATION" for row in reader.attempts),
         "failed attempts count full length-plus-one reservations without inventing transferred bytes")
    request_calls = []
    def one_failed_fetch(start, end):
        request_calls.append((start, end))
        raise OSError("controlled request-slot failure")
    request_limits = dict(attempt_limits, max_transferred_bytes=64, max_requests=1)
    request_reader = RangeFile(64, one_failed_fetch, request_limits)
    try:
        request_reader.read(4)
    except OSError:
        pass
    else:
        raise AssertionError("controlled first request did not fail")
    request_reader.seek(4)
    try:
        request_reader.read(4)
    except ValueError:
        pass
    else:
        raise AssertionError("failed request slot was refunded")
    probe_calls = []
    def forbidden_probe_fetch(start, end):
        probe_calls.append((start, end))
        return b"x" * (end - start + 1)
    probe_limits = dict(attempt_limits, max_single_range_bytes=4)
    try:
        RangeFile(64, forbidden_probe_fetch, probe_limits).read(4)
    except ValueError:
        pass
    else:
        raise AssertionError("length-plus-one read exceeded the original single-range limit")
    need(request_calls == [(0, 3)] and len(request_reader.attempts) == 1
         and request_reader.reserved_body_bytes == 5
         and request_reader.transferred == 0 and probe_calls == [],
         "failed request slot and overlong-response probe remain inside unchanged limits")
    checks.append(dict(case="failed-fetch-reservations-and-request-slots", status="PASS",
                       successful_bytes=0, requested_bytes=8, reserved_read_bytes=10,
                       complete_failed_attempts=reader.attempts,
                       complete_single_request_attempts=request_reader.attempts))
    return dict(schema="heptatorch.allocation-artifact-range-controls.v1", status="PASS",
                actual_CPython=True, actual_HTTP=False, actual_native=False, checks=checks)

def admit_original(config):
    """Admit one complete failed admitted-optimizer tuple, exact selectors and original caps."""
    expected = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51284183351,"original_job":158418941642,"original_head":"ebdad1538bb040ede9f75b39df7f14b465750037","original_workflow":".github/workflows/hia-optimizer-admitted-generator-observation-native.yml","original_artifact":17648597160,"original_artifact_name":"public-optimizer-admitted-generator-candidate-actual-51284183351-1","original_artifact_bytes":4155385146,"original_artifact_declared_digest":"sha256:6c3a3e4da6626c6873ced156fbecda6c82dd86c9037a9903553e4276d204cc26"}''')
    need(type(config) is dict and all(key in config for key in expected),
         "complete exact failed admitted-optimizer tuple")
    need(all(type(config[key]) is type(value) and config[key] == value
             for key, value in expected.items()),
         "exact run/job/head/workflow/artifact/name/size/digest tuple; no baseline sibling")
    limits = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
    need(config.get("schema") == "heptatorch.optimizer-admitted30.original-artifact-input.v1"
         and type(config.get("limits")) is dict and config["limits"] == limits
         and all(type(config["limits"][key]) is int for key in limits),
         "explicit input schema and every original range/member/request budget unchanged")
    selectors = json.loads(r'''[{"role":"outer-receipt","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/outer-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-error","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/outer-top-level-error.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-progress","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/phase-progress.json","json":true,"complete_json":true,"fields":[]},{"role":"collector-stderr","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/collector.stderr","json":false},{"role":"post-validation-status","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/post-validation-status.json","json":true,"complete_json":false,"fields":["schema","status","phase","error","primary_present","complete_primary","complete_retention_errors","errors","execution","cleanup","seal","timeout_seconds","exit_code","actual_native","actual_Torch","original_failure_status_unchanged"]},{"role":"post-validation-stderr","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/post-validation.stderr","json":false},{"role":"post-validation-stdout","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/post-validation.stdout","json":false},{"role":"reference-runner","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/reference/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"reference-stderr","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/reference/runner.stderr","json":false},{"role":"native-a-runner","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-a/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-a-stderr","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-a/runner.stderr","json":false},{"role":"native-b-runner","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-b/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-b-stderr","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-b/runner.stderr","json":false},{"role":"native-a-to-reference-strict","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-a-to-reference-versioned-strict-result.json","json":true,"complete_json":false,"fields":["status","entered","returned","complete_comparison_error","complete_original_comparison_frames","complete_primary_error_after_retention"]},{"role":"native-b-to-reference-strict","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-b-to-reference-versioned-strict-result.json","json":true,"complete_json":false,"fields":["status","entered","returned","complete_comparison_error","complete_original_comparison_frames","complete_primary_error_after_retention"]},{"role":"native-a-to-native-b-strict","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-a-to-native-b-versioned-strict-result.json","json":true,"complete_json":false,"fields":["status","entered","returned","complete_comparison_error","complete_original_comparison_frames","complete_primary_error_after_retention"]},{"role":"native-a-to-reference-receipt","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-a-to-reference-versioned-observation-receipt.json","json":true,"complete_json":false,"fields":["schema","status","error","complete_primary","complete_retention_errors","complete_original_cases_unchanged","complete_projection_receipts"]},{"role":"native-b-to-reference-receipt","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-b-to-reference-versioned-observation-receipt.json","json":true,"complete_json":false,"fields":["schema","status","error","complete_primary","complete_retention_errors","complete_original_cases_unchanged","complete_projection_receipts"]},{"role":"native-a-to-native-b-receipt","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/comparisons/native-a-to-native-b-versioned-observation-receipt.json","json":true,"complete_json":false,"fields":["schema","status","error","complete_primary","complete_retention_errors","complete_original_cases_unchanged","complete_projection_receipts"]},{"role":"collector-report","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/report.json","json":true,"complete_json":false,"fields":["schema","status","phase","error","primary_present","complete_primary","complete_retention_errors","errors","execution","cleanup","seal","timeout_seconds","exit_code","actual_native","actual_Torch","original_failure_status_unchanged","actual_completed_reference_processes","actual_completed_native_processes","execution_flags_from_complete_child_reports","full_Optimizer_qualified","candidate_installation_admitted","canonical_installation_modified","original_comparator_modified","generic_address_normalization","complete_versioned_original30_comparisons","complete_original_raw_view_inverses"]},{"role":"reference-child","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/children/reference/report.json","json":true,"complete_json":false,"fields":["schema","status","population","backend","side","actual_CPython","actual_native_executed","actual_Torch_executed","primary_present","complete_primary","complete_retention_errors","complete_cleanup","optimizer_candidate_loaded","native_constructor_entered","complete_private_finish"]},{"role":"native-a-child","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/children/native-a/report.json","json":true,"complete_json":false,"fields":["schema","status","population","backend","side","actual_CPython","actual_native_executed","actual_Torch_executed","primary_present","complete_primary","complete_retention_errors","complete_cleanup","optimizer_candidate_loaded","native_constructor_entered","complete_private_finish"]},{"role":"native-b-child","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/children/native-b/report.json","json":true,"complete_json":false,"fields":["schema","status","population","backend","side","actual_CPython","actual_native_executed","actual_Torch_executed","primary_present","complete_primary","complete_retention_errors","complete_cleanup","optimizer_candidate_loaded","native_constructor_entered","complete_private_finish"]},{"role":"reference-readback","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/readbacks/reference.json","json":true,"complete_json":false,"fields":["label","backend","side","status","supervisor_call_returned","complete_supervisor_error","complete_primary","complete_process_retention_errors","readback_storage_error"]},{"role":"native-a-readback","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/readbacks/native-a.json","json":true,"complete_json":false,"fields":["label","backend","side","status","supervisor_call_returned","complete_supervisor_error","complete_primary","complete_process_retention_errors","readback_storage_error"]},{"role":"native-b-readback","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/readbacks/native-b.json","json":true,"complete_json":false,"fields":["label","backend","side","status","supervisor_call_returned","complete_supervisor_error","complete_primary","complete_process_retention_errors","readback_storage_error"]},{"role":"reference-stdout","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/reference/runner.stdout","json":false},{"role":"native-a-stdout","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-a/runner.stdout","json":false},{"role":"native-b-stdout","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/qualification/processes/native-b/runner.stdout","json":false},{"role":"collector-stdout","suffix":"hia-public-optimizer-admitted-generator-candidate-51284183351-1/collector-supervision/collector.stdout","json":false}]''')
    need(type(config.get("selectors")) is list
         and encode(config["selectors"]) == encode(selectors)
         and config.get("required_roles") == ["outer-receipt", "collector-stderr", "collector-report"],
         "fixed source-derived30 members and exact minimum complete error chain")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated CPython3.12")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical recovery output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.optimizer-admitted30.original-artifact-readback.v1",
        status="FAIL_RECOVERY", actual_native_executed=False, actual_Torch=False,
        original_native_reexecuted=False, original_archive_complete_digest_verified=False,
        original_qualification_granted=False, error=None)
    failure = None
    try:
        raw = args.input.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed recovery input")
        config = json.loads(raw)
        need(identity(Path(__file__).read_bytes()) == config["program_identity"], "whole executing recovery source")
        admit_original(config)
        report["input"] = save(output / "complete-input.json", raw)
        controls = selftest(config["limits"])
        report["controls"] = save(output / "source-controls.json", encode(controls))
        token = os.environ.get("GH_TOKEN", "")
        need(bool(token), "read-only GitHub token required")
        run_raw, run = api_json(config["repository"], "/actions/runs/" + str(config["original_run"]), token)
        artifact_raw, artifact = api_json(config["repository"], "/actions/artifacts/" + str(config["original_artifact"]), token)
        report["original_run_metadata"] = save(output / "original-run.json", run_raw)
        report["original_artifact_metadata"] = save(output / "original-artifact.json", artifact_raw)
        need(run["id"] == config["original_run"] and run["head_sha"] == config["original_head"]
             and run["run_attempt"] == 1 and run["status"] == "completed"
             and run["conclusion"] == "failure" and run["path"] == config["original_workflow"],
             "exact completed original failed admitted-optimizer workflow")
        need(artifact["id"] == config["original_artifact"]
             and artifact["name"] == config["original_artifact_name"]
             and artifact["size_in_bytes"] == config["original_artifact_bytes"]
             and artifact["digest"] == config["original_artifact_declared_digest"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == config["original_run"]
             and artifact["workflow_run"]["head_sha"] == config["original_head"],
             "exact unexpired original artifact metadata")
        jobs_raw, jobs = api_json(config["repository"],
            "/actions/runs/" + str(config["original_run"]) + "/jobs?filter=latest&per_page=100", token)
        report["original_jobs_metadata"] = save(output / "original-jobs.json", jobs_raw)
        need(jobs["total_count"] == 1 and len(jobs["jobs"]) == 1, "one original admitted-optimizer job")
        job = jobs["jobs"][0]
        need(job["id"] == config["original_job"] and job["run_id"] == config["original_run"]
             and job["head_sha"] == config["original_head"] and job["run_attempt"] == 1
             and job["status"] == "completed" and job["conclusion"] == "failure"
             and job["name"] == "native", "exact completed original failed optimizer collection job")
        failed = [step for step in job["steps"] if step["number"] == 48]
        need(len(failed) == 1
             and failed[0]["name"] == "Execute all original optimizer30 cases in two native processes and one fixed Torch process"
             and failed[0]["status"] == "completed" and failed[0]["conclusion"] == "failure"
             and [step for step in job["steps"] if step["conclusion"] == "failure"] == failed,
             "exact unique original failed optimizer collection step48")
        url = signed_artifact_url(config["repository"], config["original_artifact"], token)
        reader = RangeFile(config["original_artifact_bytes"],
                           actual_fetch(url, config["original_artifact_bytes"]), config["limits"])
        try:
            selected = selected_members(reader, config["selectors"], config["limits"], output)
        finally:
            report["complete_HTTP_range_receipts"] = reader.ranges
            report["actual_archive_bytes_transferred"] = reader.transferred
            report["complete_HTTP_range_attempts"] = reader.attempts
            report["requested_HTTP_range_bytes"] = reader.requested_bytes
            report["reserved_HTTP_response_read_bytes"] = reader.reserved_body_bytes
            report["HTTP_attempt_count"] = len(reader.attempts)
            report["HTTP_budget_includes_failed_attempts"] = True
            report["transferred_bytes_are_confirmed_successes_only"] = True
        report.update(selected)
        present = {row["role"] for row in selected["members"] if row["status"] == "COMPLETE_ORIGINAL_MEMBER"}
        need(set(config["required_roles"]) <= present, "missing required whole original outer receipt, collector stderr or collector report")
        report["missing_requested_roles"] = [row["role"] for row in selected["members"]
                                            if row["status"] == "ABSENT_IN_ORIGINAL_ARCHIVE"]
        report["unread_requested_roles"] = [row["role"] for row in selected["members"]
                                            if row["status"] != "COMPLETE_ORIGINAL_MEMBER"]
        report["archive_declared_digest"] = artifact["digest"]
        report["scope"] = "Complete required original outer receipt, collector stderr and collector report, plus available requested bounded original child and versioned-comparison reports. Every unread role retains original ZIP metadata and its explicit refusal or absence. The whole original artifact digest is not verified by selected range reads. Original optimizer step48 failure remains a failure. This single new range session neither reexecutes native or Torch nor grants any numeric, comparator, Optimizer or complete PyTorch qualification."
        report["status"] = "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
    except BaseException as error:
        failure = error
        report["error"] = traceback.format_exc()
    finally:
        body = encode(report)
        retained_report = save(output / "diagnostic-report.json", body)
        if len(body) <= 1048576:
            emit_file(output / "diagnostic-report.json")
        else:
            errors = []
            for row in report.get("members", []):
                projection = row.get("diagnostic_projection", {})
                for key in ("error", "final_retention_or_identity_error", "retention_errors",
                            "complete_primary", "complete_validation_errors", "complete_retention_errors"):
                    if key in projection:
                        raw_error = encode(projection[key])
                        item = dict(role=row["role"], field=key, complete_value_identity=identity(raw_error))
                        if len(raw_error) <= 16384:
                            item["complete_value"] = projection[key]
                        else:
                            item["retained_original"] = row["retained"]
                        errors.append(item)
            original_error = encode(report.get("error"))
            index = dict(schema="heptatorch.allocation-recovery.complete-report-console-index.v1",
                status=report["status"], complete_report=retained_report,
                console_is_index_only=True, complete_report_retained=True,
                complete_original_errors=errors, original_qualification_granted=False,
                actual_native_executed=False, primary_error_identity=identity(original_error))
            if len(original_error) <= 16384:
                index["complete_primary_error"] = report.get("error")
            index_raw = encode(index)
            need(len(index_raw) <= 1048576, "bounded complete-report console index")
            save(output / "complete-report-console-index.json", index_raw)
            emit_file(output / "complete-report-console-index.json")
    if failure is not None:
        raise failure

if __name__ == "__main__":
    main()
