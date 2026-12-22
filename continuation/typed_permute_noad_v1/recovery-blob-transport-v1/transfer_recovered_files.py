#!/usr/bin/env python3
"""Transfer fixed recovered Typed diagnostic files into same-repository immutable Git blobs."""
import argparse
import ast
import base64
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
MARKER = "HEPTATORCH_TYPED_RECOVERY_IMMUTABLE_MANIFEST_V1 "
PART_BYTES = 600000
MAX_METADATA = 4 << 20
MAX_ARCHIVE = 32 << 20
MAX_MEMBER = 64 << 20
MAX_SELECTED_TOTAL = 128 << 20
MAX_ENTRIES = 5000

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


def member_bytes(archive, by_name, name, manifest):
    safe_name(name)
    need(name in by_name, "fixed recovered file exists: " + name)
    entry = by_name[name]
    observation = dict(member=name, declared_bytes=entry.file_size,
                       compressed_bytes=entry.compress_size, maximum_selected_member_bytes=MAX_MEMBER,
                       within_original_selected_member_budget=0 <= entry.file_size <= MAX_MEMBER)
    manifest["selected_member_budget_observations"].append(observation)
    need(observation["within_original_selected_member_budget"],
         "selected member byte budget; actual declared bytes retained in manifest")
    need(not entry.is_dir() and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
         "fixed selected recovered regular file")
    with archive.open(entry, "r") as source:
        raw = source.read(MAX_MEMBER + 1)
        need(source.read(1) == b"", "selected recovery file full EOF and CRC")
    need(len(raw) == entry.file_size and len(raw) <= MAX_MEMBER, "selected recovery file exact size")
    raw.decode("utf-8", "strict")
    return raw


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


def verify_source_helpers(root, I):
    original = read_source(root, I["basis"]["original_recovery_reader"])
    this = read_source(root, I["program"])
    need((root / I["program"]["path"]).resolve(strict=True) == Path(__file__).resolve(strict=True),
         "executing exact fixed transport program")
    source, candidate = original.decode("utf-8"), this.decode("utf-8")
    original_nodes = {node.name:node for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    new_nodes = {node.name:node for node in ast.parse(candidate).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    for name in I["unchanged_helpers"]:
        need(ast.get_source_segment(source, original_nodes[name]) == ast.get_source_segment(candidate, new_nodes[name]),
             "entire original authenticated-download helper preserved: " + name)
    before_input = decode(read_source(root, I["basis"]["original_recovery_input"]))
    workflow = read_source(root, I["basis"]["original_recovery_workflow"])
    need(before_input["schema"] == "heptatorch.typed-permute-original-failure-input.v1"
         and before_input["selected_members"] == I["original_selected_members"]
         and before_input["program"] == I["basis"]["original_recovery_reader"],
         "all twenty original exact selectors and original reader remain fixed")
    need((b'name: typed-permute-original-recovery-17589518428-' + bytes([36]) + b'{{ github.run_id }}') in workflow
         and (b'path: ' + bytes([36]) + b'{{ runner.temp }}/typed-permute-original-recovery/') in workflow,
         "exact successful recovery artifact writer scope")
    return before_input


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


def transfer_archive(archive, I, original_input, output, manifest, client):
    inventory = directory_inventory(archive)
    by_name = {entry.filename:entry for entry in archive.infolist()}
    expanded = sum(row["bytes"] for row in inventory)
    manifest["archive_inventory_budget_observation"] = dict(entry_count=len(inventory),
        declared_expanded_bytes=expanded, maximum_complete_expanded_bytes=MAX_SELECTED_TOTAL,
        largest_declared_member_bytes=max(row["bytes"] for row in inventory),
        maximum_selected_member_bytes=MAX_MEMBER,
        within_original_complete_expanded_budget=expanded <= MAX_SELECTED_TOTAL)
    publish_file(client, output, manifest, "complete-recovery-ZIP-inventory",
                 "complete-recovery-ZIP-inventory.json", json_bytes(inventory))
    need(manifest["archive_inventory_budget_observation"]["within_original_complete_expanded_budget"],
         "complete recovery ZIP expanded byte budget; whole inventory and actual bytes already retained")
    report_name = "complete-diagnostic-report.json"
    report_raw = member_bytes(archive, by_name, report_name, manifest)
    publish_file(client, output, manifest, "complete-original-recovery-report",
                 report_name, report_raw, report_name)
    report = decode(report_raw)
    manifest["original_recovery_report_status"] = report.get("status")
    need(report["schema"] == "heptatorch.typed-permute-original-failure-recovery.v1"
         and report["status"] == "COMPLETE_ORIGINAL_TYPED_PERMUTE_DIAGNOSTICS_RECOVERED_ONLY"
         and report["original_run_id"] == original_input["run_id"]
         and report["original_job_id"] == original_input["job_id"]
         and report["original_head"] == original_input["original_head"]
         and report["original_outcome"] == "failure", "exact original recovery report and preserved failure")
    # JSON serialization is not used to reconstruct the archived input bytes.
    bind_identity(report["input_identity"], I["basis"]["original_recovery_input"],
                  "original recovery actually used the exact complete input file")
    need(report["archive_identity"]["bytes"] == original_input["artifact"]["bytes"]
         and report["archive_identity"]["sha256"] == original_input["artifact"]["sha256"],
         "preserve original whole-archive identity from the complete prior recovery")
    for key in ("new_Torch_execution", "new_native_execution", "original_files_modified",
                "original_exit_codes_reclassified", "qualification_granted"):
        need(report[key] is False, "original recovery did not alter the experiment")
    need(report["original_terminal_log_requests"] == 0 and not report["member_errors"],
         "original recovery complete present-member handling")
    index_fact = report["complete_original_scope_member_index"]
    need(index_fact["path"] == "complete-original-scope-index.json", "one exact original scope inventory")
    index_raw = member_bytes(archive, by_name, index_fact["path"], manifest)
    publish_file(client, output, manifest, "complete-original-scope-index", index_fact["path"],
                 index_raw, index_fact["path"], index_fact["identity"])
    original_index = decode(index_raw)
    need(type(original_index) is list and len({row["name"] for row in original_index}) == len(original_index),
         "complete original scope index remains whole and unique")
    original_names = {row["name"] for row in original_index}
    members, absent = report["members"], report["absent_original_members"]
    need(type(members) is list and type(absent) is list, "complete member and absence lists")
    present_by_role = {row["role"]:row for row in members}
    absent_by_role = {row["role"]:row for row in absent}
    fixed_roles = {row["role"] for row in I["original_selected_members"]}
    need(len(present_by_role) == len(members) and len(absent_by_role) == len(absent)
         and not set(present_by_role).intersection(absent_by_role)
         and set(present_by_role).union(absent_by_role) == fixed_roles and len(fixed_roles) == 20,
         "every one of twenty fixed original selectors is present or explicitly absent")
    for fixed in I["original_selected_members"]:
        role = fixed["role"]
        original_member = original_input["member_prefix"] + fixed["relative"]
        local_member = "members/" + role
        if role in absent_by_role:
            row = absent_by_role[role]
            need(row["original_member"] == original_member
                 and row["observed_absent_from_complete_directory"] is True
                 and row["never_inferred_success"] is True
                 and original_member not in original_names and local_member not in by_name,
                 "absence remains exact, never a success")
            manifest["absent_original_members"].append(row)
            continue
        row = present_by_role[role]
        need(row["original_member"] == original_member and original_member in original_names
             and row["complete_file"]["path"] == local_member
             and row["selected_member_CRC_verified"] is True, "original complete member custody")
        raw = member_bytes(archive, by_name, local_member, manifest)
        result = publish_file(client, output, manifest, role, local_member, raw,
                              local_member, row["complete_file"]["identity"])
        result["original_member"] = original_member
        result["original_ZIP_CRC32"] = row["ZIP_CRC32"]
        result["recovery_ZIP_CRC32"] = by_name[local_member].CRC
        result["recovery_ZIP_CRC_verified"] = True
    metadata = report["metadata"]
    need(type(metadata) is list and len(metadata) == 3 and {row["role"] for row in metadata} == {"run", "job", "artifact"},
         "exact three original recovery metadata files")
    for row in metadata:
        name = "metadata/" + row["role"] + ".json"
        need(row["complete_file"]["path"] == name, "original metadata path")
        raw = member_bytes(archive, by_name, name, manifest)
        publish_file(client, output, manifest, "original-" + row["role"] + "-metadata", name,
                     raw, name, row["complete_file"]["identity"])
    manifest["selected_original_member_count"] = len(present_by_role)
    manifest["absent_original_member_count"] = len(absent_by_role)
    manifest["original_twenty_selector_population_complete"] = True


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
    need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "entire fixed transfer input")
    I = decode(input_raw)
    need(I["schema"] == "heptatorch.typed-recovery.immutable-blob-transfer-input.v1"
         and I["repository"] == REPOSITORY and I["artifact"]["id"] == 17601325164
         and I["artifact"]["bytes"] == 21062979
         and I["artifact"]["sha256"] == "b694eb5cf21eb5cfe6082be6eb9eec435c306e1edc0f68212df8beedd273a41b"
         and I["recovery_run"]["id"] == 51174117926
         and I["recovery_job"]["id"] == 158051321378
         and I["recovery_run"]["head_sha"] == "74fa994da9a3602d25fa9fb968b489ba4539201f"
         and I["part_bytes"] == PART_BYTES, "only the fixed successful recovery ZIP and part scope")
    root = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    original_input = verify_source_helpers(root, I)
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh canonical transfer output")
    output.mkdir()
    controls = parser_controls()
    save(output, "parser-controls.json", json_bytes(dict(status="PASS_ACTUAL_BYTE_AND_PATH_CONTROLS",
         complete_checks=controls, actual_network=False, actual_native=False, actual_Torch=False)))
    if args.self_test:
        need(args.archive is None and "GH_TOKEN" not in os.environ, "source preflight has no token and no archive request")
        print(json.dumps(dict(status="PASS_ACTUAL_BYTE_AND_PATH_CONTROLS", checks=len(controls),
            actual_network=False, actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
        return 0
    need(args.archive is not None, "explicit fixed archive destination")
    archive_path = args.archive.absolute()
    need(archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and not archive_path.is_symlink(), "fresh canonical ZIP destination")
    manifest = dict(schema="heptatorch.typed-recovery.immutable-blob-transfer-manifest.v1", status="ENTERED",
        repository=REPOSITORY, input_identity=identity(input_raw), fixed_input=I,
        part_bytes_bound=PART_BYTES, original_failure_preserved=True,
        suggested_publication_prefix=I["suggested_publication_prefix"], files=[], absent_original_members=[],
        recovery_metadata={}, archive_identity=None, archive_inventory_budget_observation=None,
        selected_member_budget_observations=[], original_native_reexecuted=False, new_Torch_execution=False,
        original_terminal_log_requests=0, recovery_terminal_log_requests=0,
        old_2921948655_byte_archive_redownloaded=False, ref_or_commit_or_tree_mutations=0,
        immutable_blob_creation_authorized=True, qualification_granted=False)
    token = location = client = None
    primary = None
    try:
        token = os.environ.pop("GH_TOKEN", None)
        need(type(token) is str and token, "authorized same-repository Git blobs and Actions token")
        opener = urllib.request.build_opener(NoRedirect())
        base = "/repos/" + REPOSITORY + "/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/51174117926"), ("job", "jobs/158051321378"),
                               ("artifact", "artifacts/17601325164")):
            raw, value = api_read(opener, base + endpoint, token)
            save(output, "recovery-metadata/" + role + ".json", raw)
            manifest["recovery_metadata"][role] = dict(identity=identity(raw), complete=value)
            metadata[role] = value
        run, job, artifact = metadata["run"], metadata["job"], metadata["artifact"]
        need(run["id"] == I["recovery_run"]["id"] and run["head_sha"] == I["recovery_run"]["head_sha"]
             and run["path"] == I["recovery_run"]["path"] and run["run_attempt"] == 1
             and run["status"] == "completed" and run["conclusion"] == "success",
             "exact successful recovery run metadata")
        need(job["id"] == I["recovery_job"]["id"] and job["run_id"] == run["id"]
             and job["head_sha"] == run["head_sha"] and job["status"] == "completed"
             and job["conclusion"] == "success", "exact successful recovery job")
        need(artifact["id"] == I["artifact"]["id"] and artifact["name"] == I["artifact"]["name"]
             and artifact["size_in_bytes"] == I["artifact"]["bytes"]
             and artifact["digest"] == "sha256:" + I["artifact"]["sha256"]
             and artifact["expired"] is False and artifact["workflow_run"]["id"] == run["id"]
             and artifact["workflow_run"]["head_sha"] == run["head_sha"],
             "exact recovery artifact and original whole ZIP SHA256")
        location = artifact_location(opener, base + "artifacts/17601325164/zip", token)
        manifest["archive_identity"] = download_archive(location, archive_path, I["artifact"])
        location = None
        bind_identity(file_identity(archive_path), manifest["archive_identity"], "independent complete new ZIP disk readback")
        client = ImmutableBlobs(token, output, time.monotonic() + 900)
        token = None
        with zipfile.ZipFile(archive_path, "r", allowZip64=True) as archive:
            transfer_archive(archive, I, original_input, output, manifest, client)
        manifest["status"] = "PASS_COMPLETE_FIXED_RECOVERY_FILES_TRANSFERRED_AS_IMMUTABLE_BLOBS"
    except BaseException as error:
        primary = error
        manifest["status"] = "FAIL_FIXED_RECOVERY_FILE_TRANSFER"
        manifest["complete_failure"] = traceback.format_exc()
        raise
    finally:
        os.environ.pop("GH_TOKEN", None)
        token = location = None
        final_failure = None
        manifest_pin = None
        publication_requests = []
        if client is not None:
            manifest["api_requests"] = json.loads(json.dumps(client.requests))
        raw = json_bytes(manifest)
        try:
            save(output, "complete-transfer-manifest.json", raw)
            if client is not None:
                start = len(client.requests)
                manifest_pin = client.put(raw)
                publication_requests = client.requests[start:]
        except BaseException as error:
            final_failure = dict(type=type(error).__name__, message=str(error),
                                 complete_traceback=traceback.format_exc())
            if primary is not None:
                primary.add_note("Complete transfer manifest retention failed: " + type(error).__name__)
        finally:
            if client is not None:
                client.token = None
            envelope = dict(event="COMPLETE_MANIFEST", complete_manifest=manifest,
                manifest_identity=identity(raw), immutable_manifest_blob=manifest_pin,
                complete_manifest_publication_requests=publication_requests,
                manifest_retention_failure=final_failure)
            try:
                print(MARKER + json.dumps(envelope, sort_keys=True, ensure_ascii=True, allow_nan=False), flush=True)
            except BaseException as error:
                if primary is not None:
                    primary.add_note("Manifest console transport failed: " + type(error).__name__)
                else:
                    raise
        if final_failure is not None and primary is None:
            raise RuntimeError("complete immutable transfer manifest retention failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
