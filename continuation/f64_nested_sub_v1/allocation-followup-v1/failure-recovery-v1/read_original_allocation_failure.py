#!/usr/bin/env python3
"""Read exact failed allocation reports through bounded HTTP ranges; never extract the archive."""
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
        need(length <= self.limits["max_single_range_bytes"]
             and self.transferred + length <= self.limits["max_transferred_bytes"]
             and len(self.ranges) < self.limits["max_requests"], "range resource budget exhausted")
        raw = self.fetch(left, right - 1)
        need(type(raw) is bytes and len(raw) == length, "complete requested range body")
        self.transferred += length
        self.ranges.append(dict(start=left, end_exclusive=right, identity=identity(raw)))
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
    rows, used, total = [], set(), 0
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
            row = dict(fact)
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
            if total + info.file_size > limits["max_selected_bytes"]:
                row.update(status="NOT_READ_TOTAL_SELECTED_BOUND", complete_member_read=False)
                continue
            try:
                with archive.open(info, "r") as stream:
                    raw = stream.read(info.file_size + 1)
                need(len(raw) == info.file_size, "whole selected member read")
                total += len(raw)
                retained = save(output / (selector["role"] + (".json" if selector["json"] else ".bin")), raw)
                row.update(status="COMPLETE_ORIGINAL_MEMBER", complete_member_read=True,
                           retained=retained)
                if selector["json"]:
                    value = json.loads(raw)
                    need(type(value) is dict, "original report object")
                    row["complete_top_level_keys"] = list(value.keys())
                    row["diagnostic_projection"] = {key:value[key] for key in selector["fields"] if key in value}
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
        dict(role="first", suffix="fixed/first.json", json=True, fields=["status"]),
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
        checks.append(dict(case="oversized-between-complete-diagnostics", status="PASS",
                           selected_original_bytes=observed["complete_selected_bytes"]))
    return dict(schema="heptatorch.allocation-artifact-range-controls.v1", status="PASS",
                actual_CPython=True, actual_HTTP=False, actual_native=False, checks=checks)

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
    report = dict(schema="heptatorch.original-allocation-failure-range-recovery.v1",
        status="FAIL_RECOVERY", actual_native_executed=False, actual_Torch=False,
        original_native_reexecuted=False, original_archive_complete_digest_verified=False,
        original_qualification_granted=False, error=None)
    failure = None
    try:
        raw = args.input.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed recovery input")
        config = json.loads(raw)
        need(identity(Path(__file__).read_bytes()) == config["program_identity"], "whole executing recovery source")
        need(config["repository"] == "TrillionniumFoundation/HeptaTorch"
             and config["original_run"] == 51152276160 and config["original_artifact"] == 17605379747,
             "one fixed original run and artifact")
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
             "exact completed original failed workflow")
        need(artifact["id"] == config["original_artifact"]
             and artifact["name"] == config["original_artifact_name"]
             and artifact["size_in_bytes"] == config["original_artifact_bytes"]
             and artifact["digest"] == config["original_artifact_declared_digest"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == config["original_run"]
             and artifact["workflow_run"]["head_sha"] == config["original_head"],
             "exact unexpired original artifact metadata")
        url = signed_artifact_url(config["repository"], config["original_artifact"], token)
        reader = RangeFile(config["original_artifact_bytes"],
                           actual_fetch(url, config["original_artifact_bytes"]), config["limits"])
        try:
            selected = selected_members(reader, config["selectors"], config["limits"], output)
        finally:
            report["complete_HTTP_range_receipts"] = reader.ranges
            report["actual_archive_bytes_transferred"] = reader.transferred
        report.update(selected)
        present = {row["role"] for row in selected["members"] if row["status"] == "COMPLETE_ORIGINAL_MEMBER"}
        need(set(config["required_roles"]) <= present, "missing required original outer report or join")
        report["missing_requested_roles"] = [row["role"] for row in selected["members"]
                                            if row["status"] == "ABSENT_IN_ORIGINAL_ARCHIVE"]
        report["unread_requested_roles"] = [row["role"] for row in selected["members"]
                                            if row["status"] != "COMPLETE_ORIGINAL_MEMBER"]
        report["archive_declared_digest"] = artifact["digest"]
        report["scope"] = "Complete required original reports and available bounded diagnostic members. Every unread role retains original ZIP metadata and its explicit refusal or absence. No unread member identity, complete6.4GB archive digest or native qualification is claimed."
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
                for key in ("error", "final_retention_or_identity_error", "retention_errors"):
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
