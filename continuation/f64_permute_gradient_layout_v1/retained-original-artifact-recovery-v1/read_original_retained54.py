#!/usr/bin/env python3
"""Recover fixed original retained54 evidence into whole-verified immutable Git blob parts."""
import argparse
import ast
import base64
import codecs
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com"
MARKER = "HEPTATORCH_RETAINED54_ORIGINAL_RECOVERY_MANIFEST_V1 "
PART_BYTES = 600000
MAX_METADATA = 4 << 20
MAX_ARCHIVE = 4 << 30
MAX_MEMBER = 2 << 30
MAX_SELECTED_TOTAL = 3 << 30
MAX_ENTRIES = 100000
MAX_PROJECTION = 32 << 20

def need(ok, label):
    if not ok:
        raise AssertionError("original public failure artifact: " + label)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)

def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")

def save(output, relative, raw):
    parts = PurePosixPath(relative).parts
    need(parts and not relative.startswith("/") and "\\" not in relative
         and all(part not in ("", ".", "..") for part in parts)
         and "/".join(parts) == relative, "fixed output relative path")
    destination = output.joinpath(*parts)
    destination.parent.mkdir(parents=True, exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent,
         "no output parent symlink")
    with destination.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(destination.read_bytes() == raw, "complete saved file readback")
    return dict(path=relative, identity=identity(raw))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None

def api_read(opener, path, token):
    need(path.startswith("/repos/TrillionniumFoundation/HeptaTorch/actions/"),
         "one fixed repository Actions API")
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        with opener.open(request, timeout=60) as response:
            need(response.status == 200, "Actions metadata HTTP200")
            raw = response.read(MAX_METADATA + 1)
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Actions metadata transport: " + type(error).__name__) from None
    need(len(raw) <= MAX_METADATA, "complete bounded Actions metadata")
    return raw, decode(raw)

def artifact_location(opener, path, token):
    request = urllib.request.Request("https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Authorization": "Bearer " + token,
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    try:
        response = opener.open(request, timeout=60)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "artifact download redirect")
        location = error.headers.get("Location")
        error.close()
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact redirect transport: " + type(error).__name__) from None
    else:
        response.close()
        raise AssertionError("original artifact API did not redirect")
    need(type(location) is str, "artifact redirect has one URL")
    parsed = urllib.parse.urlsplit(location)
    host = parsed.hostname or ""
    need(parsed.scheme == "https" and parsed.port in (None, 443)
         and parsed.username is None and parsed.password is None
         and (host.endswith(".blob.core.windows.net")
              or host.endswith(".actions.githubusercontent.com")
              or host.endswith(".githubusercontent.com")
              or host.endswith(".amazonaws.com")),
         "HTTPS GitHub artifact storage host")
    return location

def download_archive(location, destination, expected):
    need(type(expected["bytes"]) is int and 0 < expected["bytes"] <= MAX_ARCHIVE,
         "exact original ZIP size in bounded disk budget")
    need(shutil.disk_usage(destination.parent).free > expected["bytes"] + (256 << 20),
         "enough disk for one original ZIP and bounded selected files")
    # This request intentionally carries no GitHub Authorization header.
    request = urllib.request.Request(location,
        headers={"Accept-Encoding": "identity",
                 "User-Agent": "HeptaTorch-original-artifact-diagnostic"})
    opener = urllib.request.build_opener(NoRedirect())
    sha256 = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0")
    count = 0
    deadline = time.monotonic() + 2400
    try:
        with opener.open(request, timeout=60) as response, destination.open("xb") as stream:
            need(response.status == 200
                 and response.headers.get("Content-Encoding", "identity") == "identity",
                 "whole unencoded ZIP response")
            declared = response.headers.get("Content-Length")
            need(declared is None or int(declared) == expected["bytes"],
                 "original ZIP declared content length")
            while True:
                need(time.monotonic() < deadline, "bounded original ZIP download deadline")
                block = response.read(1 << 20)
                if not block:
                    break
                count += len(block)
                need(count <= expected["bytes"], "no ZIP bytes beyond original exact size")
                stream.write(block)
                sha256.update(block)
                git.update(block)
            stream.flush()
            os.fsync(stream.fileno())
    except (urllib.error.URLError, OSError) as error:
        raise RuntimeError("Artifact ZIP transport: " + type(error).__name__) from None
    result = dict(bytes=count, sha256=sha256.hexdigest(), blob_sha=git.hexdigest())
    need(count == expected["bytes"] and result["sha256"] == expected["sha256"],
         "complete original ZIP size and full SHA256")
    need(destination.stat().st_size == count, "whole original ZIP disk size")
    return result

def bind_identity(actual, expected, label):
    need(type(expected) is dict, label + " expected identity object")
    need(all(type(expected.get(key)) is type(actual[key])
             and expected[key] == actual[key]
             for key in ("bytes", "sha256", "blob_sha")), label)

def read_source(root, pin):
    relative = pin["path"]
    parts = PurePosixPath(relative).parts
    need(parts and not relative.startswith("/") and "\\" not in relative
         and "/".join(parts) == relative and all(x not in ("", ".", "..") for x in parts),
         "fixed source canonical relative path")
    path = root.joinpath(*parts)
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and stat.S_ISREG(path.stat().st_mode), "whole fixed regular source")
    raw = path.read_bytes()
    bind_identity(identity(raw), pin, "complete fixed source identity")
    return raw

def file_identity(path):
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and path.resolve(strict=True) == path, "whole independent regular saved file")
    digest = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            digest.update(block)
            git.update(block)
    after = path.stat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(size == before.st_size
         and tuple(getattr(before, key) for key in keys) == tuple(getattr(after, key) for key in keys),
         "whole saved file unchanged during streamed independent readback")
    return dict(bytes=size, sha256=digest.hexdigest(), blob_sha=git.hexdigest())

def safe_name(name, directory=False):
    need(type(name) is str and "\0" not in name and "\\" not in name, "plain ZIP member path")
    if directory:
        need(name.endswith("/"), "directory entry ends in slash")
        name = name[:-1]
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts), "canonical ZIP member path")
    return name


def utf8_parts(raw):
    raw.decode("utf-8", "strict")
    if not raw:
        yield 0, b""
        return
    offset = 0
    while offset < len(raw):
        end = min(len(raw), offset + PART_BYTES)
        if end < len(raw):
            while end > offset and (raw[end] & 0xC0) == 0x80:
                end -= 1
        need(offset < end <= offset + PART_BYTES, "positive bounded UTF-8 part")
        part = raw[offset:end]
        part.decode("utf-8", "strict")
        yield offset, part
        offset = end


def bounded_response(response, maximum):
    raw = response.read(maximum + 1)
    need(len(raw) <= maximum and response.read(1) == b"", "complete bounded API response")
    return raw


class ImmutableBlobs:
    """Only POST /git/blobs and GET /git/blobs/<computed SHA>; never create or update a ref."""
    def __init__(self, token, output, deadline):
        need(type(token) is str and token, "same-repository immutable blob authentication")
        self.token, self.output, self.deadline = token, output, deadline
        self.opener = urllib.request.build_opener(NoRedirect())
        self.requests = []
        self.last_post = None

    def request(self, method, suffix, data=None):
        prefix = "/repos/" + REPOSITORY + "/git/blobs"
        if method == "POST":
            need(suffix == "" and type(data) is bytes, "only immutable Git blob creation")
        else:
            need(method == "GET" and suffix.startswith("/") and len(suffix) == 41
                 and all(c in "0123456789abcdef" for c in suffix[1:]) and data is None,
                 "only computed immutable Git blob readback")
        need(time.monotonic() < self.deadline, "bounded complete blob transfer deadline")
        if method == "POST" and self.last_post is not None:
            wait = 1.0 - (time.monotonic() - self.last_post)
            if wait > 0:
                time.sleep(wait)
        need(time.monotonic() < self.deadline, "bounded blob request start")
        request = urllib.request.Request(API + prefix + suffix, data=data, method=method,
            headers={"Accept": "application/vnd.github+json", "Content-Type": "application/json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "Authorization": "Bearer " + self.token,
                     "User-Agent": "HeptaTorch-fixed-recovery-immutable-blobs"})
        if method == "POST":
            self.last_post = time.monotonic()
        row = dict(ordinal=len(self.requests), method=method, path=prefix + suffix, state="ENTERED")
        self.requests.append(row)
        try:
            with self.opener.open(request, timeout=60) as response:
                row["status_code"] = response.status
                need(response.status == (201 if method == "POST" else 200), "expected immutable blob HTTP status")
                raw = bounded_response(response, MAX_METADATA)
            need(time.monotonic() < self.deadline, "bounded blob request completion")
            value = decode(raw)
            row["state"] = "RETURNED"
            row["response_identity"] = identity(raw)
            save(self.output, "api-receipts/%04d.json" % row["ordinal"], raw)
            return value
        except urllib.error.HTTPError as error:
            row["state"], row["status_code"] = "HTTP_ERROR", error.code
            error.close()
            raise RuntimeError("immutable blob " + method + " HTTP " + str(row["status_code"])) from None
        except (urllib.error.URLError, OSError) as error:
            row["state"], row["exception_type"] = "TRANSPORT_ERROR", type(error).__name__
            raise RuntimeError("immutable blob " + method + " transport " + type(error).__name__) from None
        except BaseException as error:
            row["state"], row["exception_type"] = "FAILED", type(error).__name__
            raise

    def put(self, raw):
        need(type(raw) is bytes and len(raw) <= PART_BYTES, "one immutable UTF-8 blob at most 600000 bytes")
        raw.decode("utf-8", "strict")
        expected = identity(raw)
        body = json_bytes(dict(content=base64.b64encode(raw).decode("ascii"), encoding="base64"))
        created = self.request("POST", "", body)
        need(created.get("sha") == expected["blob_sha"], "Git API created computed blob SHA")
        expected_url = API + "/repos/" + REPOSITORY + "/git/blobs/" + expected["blob_sha"]
        need(created.get("url") == expected_url, "Git API created blob in the fixed repository")
        fetched = self.request("GET", "/" + expected["blob_sha"])
        need(fetched.get("sha") == expected["blob_sha"] and fetched.get("size") == expected["bytes"]
             and fetched.get("encoding") == "base64", "whole immutable Git blob readback declaration")
        content = fetched.get("content")
        need(type(content) is str, "full Git blob content")
        recovered = base64.b64decode(content.replace("\n", ""), validate=True)
        need(recovered == raw and identity(recovered) == expected, "whole immutable Git blob readback bytes and three identities")
        return expected


def directory_inventory(archive):
    entries = archive.infolist()
    need(0 < len(entries) <= MAX_ENTRIES, "bounded complete recovery ZIP inventory")
    need(len({entry.filename for entry in entries}) == len(entries), "unique complete recovery ZIP member names")
    result = []
    for entry in entries:
        safe_name(entry.filename, entry.is_dir())
        need(not entry.flag_bits & 1 and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED),
             "unencoded regular ZIP compression")
        mode = entry.external_attr >> 16
        need(stat.S_IFMT(mode) in (0, stat.S_IFREG, stat.S_IFDIR), "no recovery ZIP symlink or special member")
        need(type(entry.file_size) is int and 0 <= entry.file_size
             and 0 <= entry.compress_size <= MAX_ARCHIVE, "nonnegative recovery ZIP entry and bounded compressed size")
        result.append(dict(name=entry.filename, bytes=entry.file_size, compressed_bytes=entry.compress_size,
                           CRC32=entry.CRC, flag_bits=entry.flag_bits, external_attr=entry.external_attr,
                           is_directory=entry.is_dir()))
    return result


def publish_file(client, output, manifest, role, logical_path, raw, archive_member=None, expected=None):
    safe_name(logical_path)
    if expected is not None:
        bind_identity(identity(raw), expected, "complete original report bytes before splitting")
    local = save(output, "retained/" + logical_path, raw)
    row = dict(role=role, logical_path=logical_path, archive_member=archive_member,
               identity=identity(raw), local_file=local, state="ENTERED", parts=[])
    manifest["files"].append(row)
    offset = 0
    for ordinal, (actual_offset, piece) in enumerate(utf8_parts(raw)):
        need(actual_offset == offset, "complete contiguous original byte intervals")
        part = client.put(piece)
        row["parts"].append(dict(ordinal=ordinal, offset_bytes=offset, **part,
            suggested_path=manifest["suggested_publication_prefix"] + logical_path + ".parts/%04d.txt" % ordinal))
        offset += len(piece)
    need(offset == len(raw) and row["parts"], "all original bytes transferred including empty files")
    row["part_count"], row["state"] = len(row["parts"]), "WHOLE_ORIGINAL_FILE_BLOBS_VERIFIED"
    print(MARKER + json.dumps(dict(event="FILE_TRANSFERRED", role=role, bytes=len(raw),
          part_count=len(row["parts"])), sort_keys=True, allow_nan=False), flush=True)
    return row



def stream_utf8_parts(source):
    """Yield the original byte sequence with at most two part buffers live."""
    pending, offset = b"", 0
    while True:
        block = source.read(PART_BYTES)
        need(type(block) is bytes and len(block) <= PART_BYTES, "bounded binary source read")
        if not block:
            break
        pending += block
        while len(pending) > PART_BYTES:
            cut = PART_BYTES
            while cut > 0 and (pending[cut] & 0xC0) == 0x80:
                cut -= 1
            need(cut > 0, "positive complete UTF-8 stream part")
            piece, pending = pending[:cut], pending[cut:]
            piece.decode("utf-8", "strict")
            yield offset, piece
            offset += len(piece)
    if pending or offset == 0:
        pending.decode("utf-8", "strict")
        yield offset, pending


def streaming_controls():
    rows = []
    examples = (("empty", b""), ("exact-boundary", b"a" * PART_BYTES),
        ("two-boundaries", b"b" * (2 * PART_BYTES + 17)),
        ("unicode-two-byte", b"c" * (PART_BYTES - 1) + "é".encode("utf-8") + b"d"),
        ("unicode-four-byte", b"e" * (PART_BYTES - 2) + "🙂".encode("utf-8") + b"f"),
        ("mixed-three-parts", ("é🙂" * (PART_BYTES // 3)).encode("utf-8")))
    for name, raw in examples:
        pieces = list(stream_utf8_parts(io.BytesIO(raw)))
        need(pieces == list(utf8_parts(raw)) and b"".join(piece for _, piece in pieces) == raw,
             "actual streaming UTF-8 intervals equal the original complete splitter")
        rows.append(dict(name=name, status="PASS", complete_identity=identity(raw),
                         part_identities=[identity(piece) for _, piece in pieces]))
    try:
        list(stream_utf8_parts(io.BytesIO(b"x" * PART_BYTES + b"\xff")))
    except UnicodeDecodeError:
        rows.append(dict(name="invalid-UTF8-stream-refused", status="PASS"))
    else:
        raise AssertionError("invalid UTF-8 streaming input accepted")
    return rows


def publish_document(client, output, relative, raw):
    local = save(output, relative, raw)
    result = dict(identity=identity(raw), local_file=local, parts=[])
    offset = 0
    for ordinal, (start, piece) in enumerate(utf8_parts(raw)):
        need(start == offset, "document original byte intervals")
        pin = client.put(piece)
        result["parts"].append(dict(ordinal=ordinal, offset_bytes=offset, **pin))
        offset += len(piece)
    need(offset == len(raw) and result["parts"], "complete immutable document bytes")
    result["part_count"] = len(result["parts"])
    return result


def original_fact_matches(actual, original, label):
    need(type(original) is dict and type(original.get("identity")) is dict,
         label + " complete original physical file fact")
    claimed = original["identity"]
    need(type(claimed.get("bytes")) is int and type(claimed.get("sha256")) is str
         and actual["bytes"] == claimed["bytes"] and actual["sha256"] == claimed["sha256"],
         label + " original size and SHA256")
    if "blob_sha" in claimed:
        need(actual["blob_sha"] == claimed["blob_sha"], label + " original Git blob identity")
    # Original path/device/inode/time fields are retained verbatim, never rewritten.


def stage_original_member(archive, entry, output, role, manifest):
    need(not entry.is_dir() and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
         "selected original member is a regular file")
    observation = dict(member=entry.filename, declared_bytes=entry.file_size,
        compressed_bytes=entry.compress_size, maximum_selected_member_bytes=MAX_MEMBER,
        within_selected_member_budget=0 <= entry.file_size <= MAX_MEMBER)
    manifest["selected_member_budget_observations"].append(observation)
    need(observation["within_selected_member_budget"],
         "selected member byte limit; complete inventory already published")
    need(shutil.disk_usage(output).free > entry.file_size * 3 + (256 << 20),
         "free disk for original bytes plus complete immutable-API receipts")
    relative = "members/" + role + ".txt"
    safe_name(relative)
    destination = output.joinpath(*PurePosixPath(relative).parts)
    destination.parent.mkdir(parents=True, exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent,
         "selected output has no parent symlink")
    count, sha256 = 0, hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(entry.file_size).encode("ascii") + b"\0")
    decoder = codecs.getincrementaldecoder("utf-8")("strict")
    with archive.open(entry, "r") as source, destination.open("xb") as target:
        while True:
            block = source.read(1 << 20)
            if not block:
                break
            count += len(block)
            need(count <= entry.file_size and count <= MAX_MEMBER, "bounded exact original member stream")
            decoder.decode(block, final=False)
            target.write(block)
            sha256.update(block)
            git.update(block)
        decoder.decode(b"", final=True)
        target.flush()
        os.fsync(target.fileno())
    actual = dict(bytes=count, sha256=sha256.hexdigest(), blob_sha=git.hexdigest())
    need(count == entry.file_size, "original member whole EOF and ZIP CRC verified")
    bind_identity(file_identity(destination), actual, "whole original saved-member independent streamed readback")
    return destination, dict(path=relative, identity=actual)


def publish_original_member(client, archive, entry, output, fixed, manifest):
    role, logical = fixed["role"], fixed["relative"]
    row = dict(role=role, logical_path=logical, original_member=entry.filename,
        original_ZIP_CRC32=entry.CRC, declared_bytes=entry.file_size,
        original_compressed_bytes=entry.compress_size,
        suggested_original_path=manifest["suggested_publication_prefix"] + "original/" + logical,
        state="ENTERED", parts=[])
    ordinal = len(manifest["files"])
    manifest["files"].append(row)
    primary = None
    path = None
    try:
        path, fact = stage_original_member(archive, entry, output, role, manifest)
        row["identity"], row["local_file"] = fact["identity"], fact
        row["original_member_EOF_and_CRC_verified"] = True
        offset = 0
        with path.open("rb") as source:
            for part_ordinal, (start, piece) in enumerate(stream_utf8_parts(source)):
                need(start == offset, "contiguous original member byte intervals")
                need(time.monotonic() + 300 < client.deadline, "reserve time for complete failure manifest publication")
                pin = client.put(piece)
                row["parts"].append(dict(ordinal=part_ordinal, offset_bytes=offset, **pin,
                    suggested_path=manifest["suggested_publication_prefix"] + "original/" + logical
                                   + ".parts/%04d.txt" % part_ordinal))
                offset += len(piece)
        need(offset == row["identity"]["bytes"] and row["parts"], "whole selected member published")
        bind_identity(file_identity(path), row["identity"], "original member unchanged after all blob readbacks")
        row["part_count"] = len(row["parts"])
        row["state"] = "WHOLE_ORIGINAL_FILE_BLOBS_VERIFIED"
    except BaseException as error:
        primary = error
        row["state"], row["complete_failure"] = "FAILED_ORIGINAL_FILE_TRANSFER", traceback.format_exc()
        raise
    finally:
        summary = {key: value for key, value in row.items() if key != "parts"}
        summary["verified_part_count"] = len(row["parts"])
        summary["verified_prefix_bytes"] = sum(part["bytes"] for part in row["parts"])
        try:
            document = publish_document(client, output, "file-manifests/" + role + ".json", json_bytes(row))
            summary["complete_file_manifest"] = document
        except BaseException as error:
            summary["file_manifest_retention_failure"] = dict(type=type(error).__name__,
                message=str(error), complete_traceback=traceback.format_exc())
            # Existing whole-verified part identities remain in the final manifest even if publication fails.
            summary["complete_verified_parts_when_file_manifest_failed"] = row["parts"]
            if primary is not None:
                primary.add_note("Original file manifest publication failed: " + type(error).__name__)
            else:
                raise
        finally:
            manifest["files"][ordinal] = summary
            try:
                save(output, "progress/%03d.json" % ordinal, json_bytes(summary))
            except BaseException as error:
                if primary is not None:
                    primary.add_note("Original-file progress retention failed: " + type(error).__name__)
                else:
                    raise
            print(MARKER + json.dumps(dict(event="ORIGINAL_FILE_STATE", role=role,
                state=summary["state"], complete_file_manifest=summary.get("complete_file_manifest"),
                verified_prefix_bytes=summary["verified_prefix_bytes"]), sort_keys=True, allow_nan=False), flush=True)
    return path, manifest["files"][ordinal]


def exact_differences(left, right, path=()):
    if left == right:
        return []
    if type(left) is dict and type(right) is dict:
        rows = []
        for key in sorted(set(left) | set(right)):
            if key not in left or key not in right:
                rows.append(dict(path=list(path + (key,)), native_present=key in left,
                    Torch_present=key in right, complete_native=left.get(key), complete_Torch=right.get(key)))
            else:
                rows.extend(exact_differences(left[key], right[key], path + (key,)))
        return rows
    if type(left) is list and type(right) is list and len(left) == len(right):
        rows = []
        for index, (a, b) in enumerate(zip(left, right)):
            rows.extend(exact_differences(a, b, path + (index,)))
        return rows
    return [dict(path=list(path), native_present=True, Torch_present=True,
                 complete_native=left, complete_Torch=right)]


def analyze_original54(client, output, manifest, projection_path, projection_row, I):
    need(projection_row["identity"]["bytes"] <= MAX_PROJECTION, "bounded whole original54 JSON analysis")
    raw = projection_path.read_bytes()
    bind_identity(identity(raw), projection_row["identity"], "whole original projection bytes before analysis")
    value = decode(raw)
    need(value["schema"] == "heptatorch.retained-permute.layout.complete-original54-projections.v1"
         and value["fixture"] == I["basis"]["original_fixture"]
         and value["original_diagnostic"] == I["basis"]["original_diagnostic"]
         and value["original_population"] == I["basis"]["original_plan"]
         and value["original_comparison_rules_unchanged"] is True
         and value["no_numeric_normalization"] is True
         and value["full_PyTorch_qualification"] is False, "exact original projection writer and unchanged scope")
    rows = value["complete_projected_checks"]
    names = I["expected_case_names"]
    fields = {"side", "ordinal", "name", "equal", "complete_native", "complete_Torch"}
    need(type(rows) is list and len(rows) == 54 and len(names) == 27,
         "all54 original projections and all27 original names")
    detailed, cold = [], []
    for position, row in enumerate(rows):
        side, ordinal = ("a" if position < 27 else "b"), position % 27
        need(type(row) is dict and set(row) == fields and row["side"] == side
             and type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and row["name"] == names[ordinal] and type(row["equal"]) is bool,
             "exact original six fields, order, side, ordinal and case name")
        actual_equal = row["complete_native"] == row["complete_Torch"]
        need(actual_equal == row["equal"], "original equality flag independently matches whole projected objects")
        differences = exact_differences(row["complete_native"], row["complete_Torch"])
        need(bool(differences) == (not actual_equal), "complete strict projection difference enumeration")
        detailed.append(dict(side=side, ordinal=ordinal, name=row["name"], equal=actual_equal,
            complete_native=row["complete_native"], complete_Torch=row["complete_Torch"],
            complete_differences=differences))
    for ordinal in range(27):
        a, b = rows[ordinal], rows[27 + ordinal]
        cold.append(dict(ordinal=ordinal, name=names[ordinal],
            native_cold_equal=a["complete_native"] == b["complete_native"],
            Torch_repeated_projection_equal=a["complete_Torch"] == b["complete_Torch"],
            complete_native_a=a["complete_native"], complete_native_b=b["complete_native"]))
    unequal = sum(not row["equal"] for row in detailed)
    need(value["status"] == ("MATCH_OBSERVED_DIAGNOSTIC_ONLY" if unequal == 0
                            else "SEMANTIC_DIFFERENCE_OBSERVED"),
         "preserved original diagnostic verdict agrees with all54 original flags")
    result = dict(schema="heptatorch.retained-layout.original54-recovered-analysis.v1",
        status="COMPLETE_ORIGINAL54_FIELD_DIFFERENCES_RECORDED_ONLY",
        original_projected_file=projection_row,
        complete_original_top_level={key: item for key, item in value.items() if key != "complete_projected_checks"},
        original_verdict=value["status"], original_experiment_conclusion="failure",
        equal_count=54-unequal, unequal_count=unequal,
        complete_comparisons=detailed, complete_native_cold_comparisons=cold,
        original_comparator_executed=False, original_rules_modified=False,
        numeric_or_address_normalization=False, original_failure_preserved=True,
        new_native_execution=False, new_Torch_execution=False, qualification_granted=False)
    result_raw = json_bytes(result)
    publish_file(client, output, manifest, "complete-original54-field-differences",
                 "complete-original54-field-differences.json", result_raw)
    manifest["original54_observation"] = dict(available=True, original_verdict=value["status"],
        equal_count=54-unequal, unequal_count=unequal,
        differing_leaf_count=sum(len(row["complete_differences"]) for row in detailed),
        all_native_cold_projections_equal=all(row["native_cold_equal"] for row in cold),
        complete_analysis_identity=identity(result_raw), qualification_granted=False)
    return value


def verify_original_file_joins(collection, projection, recovered, manifest, I):
    results = []
    if collection is not None:
        need(collection["schema"] == "heptatorch.retained-permute.layout.actual-collection.v1"
             and collection["fixture"] == I["basis"]["original_fixture"],
             "exact original retained54 collection writer")
        manifest["original_collection_status"] = collection["status"]
        manifest["original_collection_primary_present"] = collection.get("primary_present")
        manifest["complete_original_collection_primary"] = collection.get("complete_primary")
        for field, role in (("complete_original_comparison", "complete-original-comparison"),
                            ("complete_original_comparison_retention", "complete-original-comparison-retention"),
                            ("complete_projected_comparisons", "complete-original54-projections")):
            fact = collection.get(field)
            if fact is None:
                results.append(dict(field=field, role=role, original_fact_present=False))
                continue
            need(role in recovered, "original collection claims a saved file that is present in the fixed ZIP")
            original_fact_matches(recovered[role][1]["identity"], fact, field)
            results.append(dict(field=field, role=role, original_fact_present=True,
                                complete_original_physical_fact=fact, recovered_identity=recovered[role][1]["identity"]))
        if projection is not None:
            expected = [{key: row[key] for key in ("side", "ordinal", "name", "equal")}
                        for row in projection["complete_projected_checks"]]
            need(collection["complete_comparisons"] == expected,
                 "original four-field collection summaries join the complete original54 projections")
            need(collection["original_comparison_status"] == projection["status"],
                 "collection and complete projection preserve the same original comparator verdict")
    if projection is not None:
        need("complete-original-comparison" in recovered, "original projection comparison raw file exists")
        fact = projection["complete_original_comparison"]
        original_fact_matches(recovered["complete-original-comparison"][1]["identity"], fact,
                              "projection complete original comparison")
        results.append(dict(field="projection.complete_original_comparison",
            complete_original_physical_fact=fact,
            recovered_identity=recovered["complete-original-comparison"][1]["identity"]))
    manifest["complete_original_file_identity_joins"] = results
    manifest["large_comparison_JSON_reparsed"] = False
    manifest["large_comparison_and_retention_observations"] = {
        role: dict(observed_present=role in recovered,
                   whole_original_bytes_verified=(role in recovered and
                       recovered[role][1]["state"] == "WHOLE_ORIGINAL_FILE_BLOBS_VERIFIED"))
        for role in ("complete-original-comparison", "complete-original-comparison-retention")}


def verify_source_helpers(root, I):
    source_bodies = {role: read_source(root, pin) for role, pin in I["basis"].items()}
    this = read_source(root, I["program"])
    need((root / I["program"]["path"]).resolve(strict=True) == Path(__file__).resolve(strict=True),
         "executing the exact fixed original54 recovery program")
    source = source_bodies["immutable_transport"].decode("utf-8")
    original = source_bodies["successful_original_reader"].decode("utf-8")
    candidate = this.decode("utf-8")
    def definitions(text):
        return {node.name: node for node in ast.parse(text).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    donor_nodes, original_nodes, new_nodes = definitions(source), definitions(original), definitions(candidate)
    for name in I["unchanged_transport_helpers"]:
        need(ast.get_source_segment(source, donor_nodes[name]) == ast.get_source_segment(candidate, new_nodes[name]),
             "whole immutable transport helper preserved: " + name)
    for name in I["unchanged_successful_download_helpers"]:
        need(ast.get_source_segment(original, original_nodes[name]) == ast.get_source_segment(candidate, new_nodes[name]),
             "whole successful original-ZIP helper preserved: " + name)
    fixed_basis = decode(source_bodies["original_experiment_basis"])
    need(fixed_basis["selected_members"] == I["selected_members"]
         and fixed_basis["artifact"] == I["artifact"]
         and fixed_basis["original_log_retrieval_stopped"] is True,
         "whole fixed original artifact, selector and stopped-terminal basis")
    fixture = decode(source_bodies["original_fixture"])
    plan = decode(source_bodies["original_plan"])
    need(fixture["programs"]["driver"] == I["basis"]["original_driver"]
         and fixture["programs"]["suite"] == I["basis"]["original_diagnostic"]
         and fixture["plan"] == I["basis"]["original_plan"],
         "complete original fixture binds the original actual driver, diagnostic and plan")
    need(len(plan["cases"]) == 27
         and [row["ordinal"] for row in plan["cases"]] == list(range(27))
         and [row["name"] for row in plan["cases"]] == I["expected_case_names"],
         "all27 original fixed cases, no replacement population")
    driver = source_bodies["original_driver"]
    for token in (b"complete-projected-comparisons.json", b"collection-report.json",
                  b"original-comparison.json", b"original-comparison-retention.json",
                  b"original-reference-readback.json", b"original-wire-readback",
                  b"original_54_comparator_unchanged", b"SEMANTIC_DIFFERENCE_OBSERVED"):
        need(token in driver, "actual original writer contains fixed output " + token.decode("ascii"))
    workflow = source_bodies["original_workflow"]
    need(b"hia-retained-permute-layout-" in workflow
         and b'retained-permute-layout-actual-' in workflow
         and b'RETAINED_PERMUTE_SCOPE/qualification' in workflow,
         "original upload scope and actual qualification output are fixed")
    need(len(I["selected_members"]) == 28
         and len({row["role"] for row in I["selected_members"]}) == 28
         and len({row["relative"] for row in I["selected_members"]}) == 28
         and I["member_prefix"] == "hia-retained-permute-layout-51169997646-1/",
         "28 distinct source-bound selectors in the exact original scope")
    for fixed in I["selected_members"]:
        safe_name(fixed["relative"])
        safe_name(fixed["role"])
        need(fixed["kind"] in ("json", "text"), "only original UTF-8 diagnostic files")
    return fixture


def parser_controls():
    results = []
    for name, raw in (("empty", b""), ("ascii-boundary", b"a" * (PART_BYTES + 3)),
                      ("two-byte-boundary", b"a" * (PART_BYTES - 1) + "é".encode() + b"x"),
                      ("four-byte-boundary", b"a" * (PART_BYTES - 2) + "🙂".encode() + b"z")):
        rows = list(utf8_parts(raw))
        need(b"".join(piece for unused, piece in rows) == raw
             and all(len(piece) <= PART_BYTES for unused, piece in rows), "actual UTF-8 splitting control")
        need([offset for offset, unused in rows] == [sum(len(p) for unused, p in rows[:i]) for i in range(len(rows))],
             "actual UTF-8 control offsets")
        results.append(dict(name=name, status="PASS", complete_identity=identity(raw),
                            part_identities=[identity(piece) for unused, piece in rows]))
    try:
        list(utf8_parts(b"\xff"))
    except UnicodeDecodeError:
        results.append(dict(name="non-UTF8-refused", status="PASS"))
    else:
        raise AssertionError("invalid UTF-8 accepted")
    for name in ("../escape", "/absolute", "double//slash", "a\\b", "a/./b"):
        try:
            safe_name(name)
        except AssertionError:
            results.append(dict(name="path-refused:" + name, status="PASS"))
        else:
            raise AssertionError("noncanonical member accepted")
    return results


def transfer_archive(archive, I, original_fixture, output, manifest, client):
    inventory = directory_inventory(archive)
    by_name = {entry.filename: entry for entry in archive.infolist()}
    prefix = I["member_prefix"]
    selected_names = [prefix + row["relative"] for row in I["selected_members"]]
    present_entries = [by_name[name] for name in selected_names if name in by_name]
    declared_selected = sum(entry.file_size for entry in present_entries)
    manifest["archive_inventory_budget_observation"] = dict(entry_count=len(inventory),
        declared_complete_expanded_bytes=sum(row["bytes"] for row in inventory),
        declared_selected_bytes=declared_selected,
        largest_selected_member_bytes=max((entry.file_size for entry in present_entries), default=0),
        maximum_selected_total_bytes=MAX_SELECTED_TOTAL, maximum_selected_member_bytes=MAX_MEMBER,
        within_selected_total_budget=declared_selected <= MAX_SELECTED_TOTAL,
        every_selected_member_within_budget=all(entry.file_size <= MAX_MEMBER for entry in present_entries),
        archive_nonselected_members_not_extracted=True)
    publish_file(client, output, manifest, "complete-original-ZIP-inventory",
                 "complete-original-ZIP-inventory.json", json_bytes(inventory))
    original_scope = [row for row in inventory if row["name"].startswith(prefix)]
    publish_file(client, output, manifest, "complete-original-scope-inventory",
                 "complete-original-scope-inventory.json", json_bytes(original_scope))
    # Inventory is already an independently verified immutable blob before any selected-size refusal.
    need(manifest["archive_inventory_budget_observation"]["within_selected_total_budget"]
         and manifest["archive_inventory_budget_observation"]["every_selected_member_within_budget"],
         "fixed selected budgets; complete ZIP inventory and actual declared bytes already published")
    recovered, projection, collection = {}, None, None
    for fixed in I["selected_members"]:
        name, role = prefix + fixed["relative"], fixed["role"]
        if name not in by_name:
            manifest["absent_original_members"].append(dict(role=role, original_member=name,
                observed_absent_from_complete_directory=True, never_inferred_success=True))
            continue
        path, row = publish_original_member(client, archive, by_name[name], output, fixed, manifest)
        recovered[role] = (path, row)
        if role == "complete-original54-projections":
            projection = analyze_original54(client, output, manifest, path, row, I)
        elif role == "complete-original-collection-report":
            if row["identity"]["bytes"] <= MAX_PROJECTION:
                raw = path.read_bytes()
                bind_identity(identity(raw), row["identity"], "whole original collection bytes before decoding")
                collection = decode(raw)
            else:
                manifest["original_collection_JSON_parse_skipped"] = dict(
                    reason="over independent bounded metadata parse budget",
                    actual_bytes=row["identity"]["bytes"], maximum_bytes=MAX_PROJECTION,
                    entire_raw_file_preserved=True)
    need(len(recovered) + len(manifest["absent_original_members"]) == 28,
         "all28 fixed original selectors present or explicitly absent")
    manifest["present_original_member_count"] = len(recovered)
    manifest["absent_original_member_count"] = len(manifest["absent_original_members"])
    manifest["original_fixed_selector_population_complete"] = True
    verify_original_file_joins(collection, projection, recovered, manifest, I)
    if projection is None:
        manifest["original54_observation"] = dict(available=False,
            reason="complete original projection file absent from the observed ZIP directory",
            qualification_granted=False)
    need(original_fixture["programs"]["driver"] == I["basis"]["original_driver"],
         "original writer identity remains bound after recovery")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and not sys.flags.optimize, "CPython3.12 without optimization")
    input_raw = args.input.read_bytes()
    need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "entire fixed original54 recovery input")
    I = decode(input_raw)
    need(I["schema"] == "heptatorch.retained54.original-immutable-recovery-input.v1"
         and I["repository"] == REPOSITORY and I["artifact"]["id"] == 17602205856
         and I["artifact"]["bytes"] == 2886010796
         and I["artifact"]["sha256"] == "c1a5c01c5fbfdd53970d4250894fe3f194c85fc33ad2809422335ed049b34662"
         and I["original_run"]["id"] == 51169997646
         and I["original_job"]["id"] == 158037060834
         and I["original_run"]["head_sha"] == "02a987d24512529204e826da37b507927642925a"
         and I["part_bytes"] == PART_BYTES, "only the exact original failed retained54 artifact")
    limits = I["transport_limits"]
    need(limits["maximum_archive_bytes"] == MAX_ARCHIVE
         and limits["maximum_selected_total_bytes"] == MAX_SELECTED_TOTAL
         and limits["maximum_member_bytes"] == MAX_MEMBER
         and limits["maximum_entries"] == MAX_ENTRIES
         and limits["maximum_projection_parse_bytes"] == MAX_PROJECTION
         and limits["blob_transfer_deadline_seconds"] == 14400
         and limits["automatic_API_retries"] == 0 and limits["archive_download_attempts"] == 1,
         "exact independently declared recovery budgets")
    root = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    original_fixture = verify_source_helpers(root, I)
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh canonical original54 recovery output")
    output.mkdir()
    controls = parser_controls() + streaming_controls()
    save(output, "parser-controls.json", json_bytes(dict(status="PASS_ACTUAL_BYTE_AND_PATH_CONTROLS",
         complete_checks=controls, actual_network=False, actual_native=False, actual_Torch=False)))
    if args.self_test:
        need(args.archive is None and "GH_TOKEN" not in os.environ, "source preflight has no token and no ZIP request")
        print(json.dumps(dict(status="PASS_ACTUAL_BYTE_AND_PATH_CONTROLS", checks=len(controls),
            actual_network=False, actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
        return 0
    need(args.archive is not None, "explicit fixed original ZIP destination")
    archive_path = args.archive.absolute()
    need(archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and not archive_path.is_symlink(), "fresh canonical ZIP destination")
    manifest = dict(schema="heptatorch.retained54.original-immutable-recovery-manifest.v1", status="ENTERED",
        repository=REPOSITORY, input_identity=identity(input_raw), fixed_input=I,
        part_bytes_bound=PART_BYTES, original_failure_preserved=True,
        original_experiment_conclusion="failure",
        suggested_publication_prefix=I["suggested_publication_prefix"], files=[], absent_original_members=[],
        original_metadata={}, archive_identity=None, archive_inventory_budget_observation=None,
        selected_member_budget_observations=[], original_native_reexecuted=False, new_Torch_execution=False,
        original_terminal_log_requests=0, ref_or_commit_or_tree_mutations=0,
        immutable_blob_creation_authorized=True, qualification_granted=False,
        original54_observation=dict(available=False, reason="not yet reached", qualification_granted=False))
    token = location = client = None
    primary = None
    try:
        token = os.environ.pop("GH_TOKEN", None)
        need(type(token) is str and token, "authorized same-repository immutable blobs and Actions token")
        client = ImmutableBlobs(token, output, time.monotonic() + 16800)
        opener = urllib.request.build_opener(NoRedirect())
        base = "/repos/" + REPOSITORY + "/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/51169997646"), ("job", "jobs/158037060834"),
                               ("artifact", "artifacts/17602205856")):
            raw, value = api_read(opener, base + endpoint, token)
            publish_file(client, output, manifest, "original-" + role + "-metadata",
                         "original-metadata/" + role + ".json", raw)
            manifest["original_metadata"][role] = dict(identity=identity(raw), complete=value)
            metadata[role] = value
        run, job, artifact = metadata["run"], metadata["job"], metadata["artifact"]
        need(run["id"] == I["original_run"]["id"] and run["head_sha"] == I["original_run"]["head_sha"]
             and run["path"] == I["original_run"]["path"] and run["run_attempt"] == 1
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "exact failed original retained54 run")
        need(job["id"] == I["original_job"]["id"] and job["run_id"] == run["id"]
             and job["head_sha"] == run["head_sha"] and job["status"] == "completed"
             and job["conclusion"] == "failure", "exact failed original retained54 job")
        need(artifact["id"] == I["artifact"]["id"] and artifact["name"] == I["artifact"]["name"]
             and artifact["size_in_bytes"] == I["artifact"]["bytes"]
             and artifact["digest"] == "sha256:" + I["artifact"]["sha256"]
             and artifact["expired"] is False and artifact["workflow_run"]["id"] == run["id"]
             and artifact["workflow_run"]["head_sha"] == run["head_sha"],
             "exact original artifact, source head and whole ZIP SHA256")
        location = artifact_location(opener, base + "artifacts/17602205856/zip", token)
        manifest["archive_identity"] = download_archive(location, archive_path, I["artifact"])
        token = location = None
        bind_identity(file_identity(archive_path), manifest["archive_identity"],
                      "independent complete original ZIP disk readback")
        client.deadline = time.monotonic() + 14400
        with zipfile.ZipFile(archive_path, "r", allowZip64=True) as archive:
            transfer_archive(archive, I, original_fixture, output, manifest, client)
        manifest["status"] = "COMPLETE_FIXED_ORIGINAL_SCOPE_TRANSFERRED_AS_IMMUTABLE_BLOBS_ONLY"
    except BaseException as error:
        primary = error
        manifest["status"] = "FAIL_FIXED_ORIGINAL_SCOPE_TRANSFER"
        manifest["complete_failure"] = traceback.format_exc()
        raise
    finally:
        os.environ.pop("GH_TOKEN", None)
        token = location = None
        retention_errors, index_pin, index = [], None, None
        if client is not None:
            # Separate immutable ledger keeps the final manifest bounded even for thousands of part requests.
            ledger = json_bytes(dict(schema="heptatorch.original54.immutable-api-ledger.v1",
                scope="All requests preceding publication of this ledger and final manifest index",
                complete_requests=json.loads(json.dumps(client.requests))))
            try:
                manifest["complete_immutable_API_request_ledger"] = publish_document(
                    client, output, "complete-api-request-ledger.json", ledger)
            except BaseException as error:
                retention_errors.append(dict(stage="api-ledger", type=type(error).__name__,
                    message=str(error), complete_traceback=traceback.format_exc()))
        manifest["complete_retention_errors"] = retention_errors
        raw = json_bytes(manifest)
        try:
            if client is not None:
                document = publish_document(client, output, "complete-transfer-manifest.json", raw)
                index = dict(schema="heptatorch.original54.immutable-manifest-index.v1",
                    status=manifest["status"], complete_transfer_manifest=document,
                    original_run_id=51169997646, original_job_id=158037060834, artifact_id=17602205856,
                    original_failure_preserved=True, qualification_granted=False)
                index_raw = json_bytes(index)
                save(output, "immutable-manifest-index.json", index_raw)
                index_pin = client.put(index_raw)
            else:
                save(output, "complete-transfer-manifest.json", raw)
        except BaseException as error:
            retention_errors.append(dict(stage="manifest-index", type=type(error).__name__,
                message=str(error), complete_traceback=traceback.format_exc()))
            if primary is not None:
                primary.add_note("Original54 complete immutable manifest publication failed: " + type(error).__name__)
        finally:
            if client is not None:
                client.token = None
            envelope = dict(event="COMPLETE_MANIFEST", immutable_manifest_blob=index_pin,
                complete_manifest_index=index, complete_manifest_identity=identity(raw),
                complete_retention_errors=retention_errors, original_failure_preserved=True,
                qualification_granted=False)
            print(MARKER + json.dumps(envelope, sort_keys=True, ensure_ascii=True, allow_nan=False), flush=True)
        if retention_errors and primary is None:
            raise RuntimeError("complete original54 immutable evidence retention failed")
    return 0



if __name__ == "__main__":
    raise SystemExit(main())
