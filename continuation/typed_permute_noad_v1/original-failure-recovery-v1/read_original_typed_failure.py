#!/usr/bin/env python3
"""Read the exact original failed typed-permute artifact; preserve original bytes and failures."""
import argparse
import ast
import base64
import gc
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import time
import traceback
import types
import urllib.error
import urllib.parse
import urllib.request
import zipfile

MARKER = "HEPTATORCH_TYPED_PERMUTE_ORIGINAL_ARTIFACT_V1 "
PART_BYTES = 32768
MAX_METADATA = 4 << 20
MAX_MEMBER = 64 << 20
MAX_SELECTED_TOTAL = 6 << 30
MAX_LARGE_MEMBER = 2 << 30
MAX_ENTRIES = 200000
MAX_ARCHIVE = 16 << 30
MAX_CONSOLE_FILE = 8 << 20
MAX_CONSOLE_TOTAL = 24 << 20
MAX_JSON_DECODE = 512 << 20
CONSOLE_BYTES = 0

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

def emit(role, raw, member=None):
    global CONSOLE_BYTES
    need(len(raw) <= MAX_CONSOLE_FILE and CONSOLE_BYTES + len(raw) <= MAX_CONSOLE_TOTAL,
         "complete console transport byte budget; no partial file")
    CONSOLE_BYTES += len(raw)
    whole = identity(raw)
    count = max(1, (len(raw) + PART_BYTES - 1) // PART_BYTES)
    def line(value):
        print(MARKER + json.dumps(value, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=True, allow_nan=False), flush=True)
    line(dict(event="BEGIN", role=role, original_member=member, identity=whole,
              part_count=count, part_bytes_bound=PART_BYTES))
    for ordinal in range(count):
        offset = ordinal * PART_BYTES
        piece = raw[offset:offset + PART_BYTES]
        line(dict(event="PART", role=role, ordinal=ordinal, offset_bytes=offset,
                  identity=identity(piece), base64=base64.b64encode(piece).decode("ascii")))
    line(dict(event="END", role=role, original_member=member, identity=whole,
              part_count=count, complete_bytes=len(raw)))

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

def selected_member(archive, name, output, role, report, emit_complete=True):
    need(type(name) is str and "\0" not in name and "\\" not in name,
         "plain original ZIP member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts
         and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical original ZIP member path")
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    need(len(matches) == 1, "one exact original member " + role)
    entry = matches[0]
    mode = entry.external_attr >> 16
    need(not entry.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
         and not entry.flag_bits & 1
         and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
         and type(entry.file_size) is int and 0 <= entry.file_size <= MAX_MEMBER
         and 0 <= entry.compress_size <= MAX_MEMBER,
         "bounded unencrypted regular original member " + role)
    need(report["selected_bytes"] + entry.file_size <= MAX_SELECTED_TOTAL,
         "complete selected-member byte budget")
    with archive.open(entry, "r") as stream:
        raw = stream.read(MAX_MEMBER + 1)
        need(stream.read(1) == b"", "complete member EOF")
    need(len(raw) == entry.file_size, "complete original member size")
    # ZipFile verifies the selected member CRC while consuming its complete bytes.
    fact = save(output, "members/" + role, raw)
    row = dict(role=role, original_member=name, complete_file=fact,
               ZIP_CRC32=entry.CRC, compressed_bytes=entry.compress_size,
               selected_member_CRC_verified=True)
    report["members"].append(row)
    report["selected_bytes"] += len(raw)
    if emit_complete:
        emit(role, raw, name)
    return raw, fact["identity"]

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

def checkpoint(output, report, phase):
    report["phases"].append(dict(ordinal=len(report["phases"]), phase=phase,
                                monotonic_seconds=time.monotonic()))
    save(output, "progress/" + str(len(report["phases"]) - 1).zfill(3) + ".json", json_bytes(report))

def stage_large_member(archive, name, output, role, report, expected=None):
    need(type(name) is str and "\0" not in name and "\\" not in name,
         "plain original large ZIP member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.parts and "/".join(path.parts) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical fixed original large ZIP member path")
    matches = [entry for entry in archive.infolist() if entry.filename == name]
    need(len(matches) == 1, "one exact original large member " + role)
    entry = matches[0]
    mode = entry.external_attr >> 16
    need(not entry.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG)
         and not entry.flag_bits & 1
         and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
         and type(entry.file_size) is int and 0 < entry.file_size <= MAX_LARGE_MEMBER
         and 0 <= entry.compress_size <= MAX_ARCHIVE,
         "bounded unencrypted regular original large member " + role)
    need(report["selected_bytes"] + entry.file_size <= MAX_SELECTED_TOTAL,
         "all complete original selected bytes stay within disk scope")
    need("/" not in role and "\\" not in role and role not in ("", ".", ".."),
         "fixed independent large-output role")
    destination = output / "members" / role
    destination.parent.mkdir(exist_ok=True)
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(),
         "fresh original large-member destination")
    available = shutil.disk_usage(destination.parent).free
    report["large_member_space_checks"].append(dict(role=role, bytes=entry.file_size,
        available_bytes=available, required_bytes=entry.file_size + (64 << 20)))
    need(available > entry.file_size + (64 << 20),
         "enough actual disk for this entire original large member and diagnostic")
    digest = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(entry.file_size).encode("ascii") + b"\0")
    count = 0
    with archive.open(entry, "r") as source, destination.open("xb") as target:
        while True:
            block = source.read(1 << 20)
            if not block:
                break
            count += len(block)
            need(count <= entry.file_size, "no original large-member overrun")
            need(target.write(block) == len(block), "complete original large-member chunk written")
            digest.update(block)
            git.update(block)
        need(source.read(1) == b"", "complete original large-member EOF and CRC")
        target.flush()
        os.fsync(target.fileno())
    actual = dict(bytes=count, sha256=digest.hexdigest(), blob_sha=git.hexdigest())
    need(count == entry.file_size and file_identity(destination) == actual,
         "whole original large member streamed and independently read back")
    if expected is not None:
        need(actual["bytes"] == expected["bytes"] and actual["sha256"] == expected["sha256"],
             "entire original report equals previously published terminal identity")
    report["members"].append(dict(role=role, original_member=name,
        complete_file=dict(path="members/" + role, identity=actual),
        ZIP_CRC32=entry.CRC, compressed_bytes=entry.compress_size,
        selected_member_CRC_verified=True, whole_streamed_readback=True,
        terminal_identity_was_available=expected is not None))
    report["selected_bytes"] += count
    return destination, actual


FIXED_MEMBERS = [
    ("collection-report.json", "qualification/collection-report.json", "json"),
    ("qualification.console", "qualification.console", "text"),
] + [
    (name + "-" + file, "qualification/children/" + name + "/"
     + ("native-adapter/" if name != "torch" and file == "suite-progress.json" else "")
     + file, "json")
    for name in ("torch", "native-a", "native-b")
    for file in ("child-report.json", "suite-report.json", "suite-progress.json")
] + [
    (name + "-" + file, "qualification/processes/" + name + "/" + file,
     "json" if file.endswith(".json") else "text")
    for name in ("torch", "native-a", "native-b")
    for file in ("runner.json", "runner.stdout", "runner.stderr")
]
SELECTED_FIELDS = (
    "schema", "status", "backend", "side", "name", "error", "failure",
    "primary_present", "complete_primary", "complete_failure",
    "complete_error", "complete_traceback", "complete_retention_errors",
    "complete_processes", "complete_comparisons", "complete_original_supervisor",
    "complete_worker_terminal_before_validation", "suite_entered", "suite_returned",
    "actual_CPython", "actual_Torch", "actual_native", "native_Runtime_constructor_entered",
    "boundary_begin_returned", "boundary_finish_returned",
    "paired_cases", "native_only_controls", "empty_after_all_paired_cases",
    "returncode", "exit_code", "timed_out", "timeout_seconds",
    "stdout_bytes", "stdout_sha256", "stderr_bytes", "stderr_sha256",
    "Tensor_methods_simulated", "full_PyTorch_qualification",
)
MAX_FIELD_PROJECTION = 1 << 20
MAX_REPORT_PROJECTION = 6 << 20
TEXT_TAIL_BYTES = 256 << 10

def public_transport(role, raw, original_member, projection, value=None):
    actual = identity(raw)
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeError:
        return dict(role=role, emitted=False, reason="not_complete_UTF8", identity=actual)
    if projection.secret(text) or (value is not None and projection.secret(value)):
        return dict(role=role, emitted=False, reason="sensitive_content_marker", identity=actual)
    if len(raw) > MAX_CONSOLE_FILE or CONSOLE_BYTES + len(raw) > MAX_CONSOLE_TOTAL:
        return dict(role=role, emitted=False, reason="whole_console_budget", identity=actual)
    emit(role, raw, original_member)
    return dict(role=role, emitted=True, complete_transport=True, identity=actual)

def project_report(role, path, actual, output, report, projection):
    if actual["bytes"] > MAX_JSON_DECODE:
        report["report_projections"].append(dict(role=role, decoded=False,
            reason="whole_JSON_decode_budget", complete_original=actual))
        return
    raw = path.read_bytes()
    bind_identity(identity(raw), actual, "whole retained JSON identity before decoding")
    try:
        value = decode(raw)
        need(type(value) is dict, "original report JSON object " + role)
    except Exception:
        report["report_projections"].append(dict(role=role, decoded=False,
            reason="original_JSON_not_decodable", complete_original=actual,
            error_type=sys.exc_info()[0].__name__))
        return
    selected = {}
    omitted = []
    projected_bytes = 0
    for key in SELECTED_FIELDS:
        if key not in value:
            continue
        field_raw = json_bytes(value[key])
        if projection.secret(value[key]):
            omitted.append(dict(key=key, reason="sensitive_content_marker",
                                complete_field_identity=identity(field_raw)))
            continue
        if len(field_raw) > MAX_FIELD_PROJECTION or projected_bytes + len(field_raw) > MAX_REPORT_PROJECTION:
            omitted.append(dict(key=key, reason="whole_field_projection_budget",
                                complete_field_identity=identity(field_raw)))
            continue
        selected[key] = value[key]
        projected_bytes += len(field_raw)
    result = dict(schema="heptatorch.original-typed-permute.selected-fields.v1",
        original_role=role, complete_original_file_identity=actual,
        selected_fields=selected, selected_fields_retained_in_full=True,
        omitted_fields=omitted,
        unselected_top_level_fields=[key for key in value if key not in SELECTED_FIELDS],
        original_report_rewritten=False, original_failure_reclassified=False,
        new_experiment_executed=False, qualification_granted=False)
    projected = json_bytes(result)
    fact = save(output, "projections/" + role, projected)
    transport = public_transport("selected-fields-" + role, projected, None, projection, result)
    report["report_projections"].append(dict(role=role, decoded=True,
        complete_original=actual, projection_file=fact, transport=transport))
    del raw, value

def transport_text(role, path, actual, output, report, projection):
    if actual["bytes"] <= MAX_CONSOLE_FILE:
        raw = path.read_bytes()
        bind_identity(identity(raw), actual, "whole original text before console transport")
        transport = public_transport(role, raw, None, projection)
        report["text_transports"].append(transport)
        return
    # A bounded exact byte range is explicitly distinct from the complete retained original.
    start = max(0, actual["bytes"] - TEXT_TAIL_BYTES)
    with path.open("rb") as stream:
        stream.seek(start)
        raw = stream.read(TEXT_TAIL_BYTES)
        need(stream.read(1) == b"", "tail reaches original EOF")
    adjusted = None
    for trim in range(4):
        try:
            raw[trim:].decode("utf-8", "strict")
        except UnicodeError:
            continue
        adjusted = trim
        break
    if adjusted is None:
        report["text_transports"].append(dict(role=role, emitted=False,
            reason="tail_not_complete_UTF8", complete_original=actual))
        return
    raw = raw[adjusted:]
    start += adjusted
    scope = dict(schema="heptatorch.original-typed-permute.exact-text-range.v1",
        role=role, complete_original_file_identity=actual,
        byte_start_inclusive=start, byte_end_exclusive=start+len(raw),
        complete_original_file_transported=False, exact_range_identity=identity(raw))
    text_fact = save(output, "ranges/" + role + ".tail", raw)
    scope_fact = save(output, "ranges/" + role + ".scope.json", json_bytes(scope))
    transport = public_transport(role + ".tail", raw, None, projection)
    scope_transport = public_transport(role + ".tail-scope.json", json_bytes(scope), None, projection, scope)
    report["text_transports"].append(dict(role=role, exact_range=text_fact,
        range_scope=scope_fact, transport=transport, scope_transport=scope_transport))

def recover_members(archive, I, output, report, projection):
    entries = archive.infolist()
    need(0 < len(entries) <= MAX_ENTRIES, "bounded complete ZIP directory")
    names = [entry.filename for entry in entries]
    need(len(names) == len(set(names)), "no duplicate original ZIP member names")
    by_name = {entry.filename: entry for entry in entries}
    prefix = I["member_prefix"]
    index = [dict(name=e.filename, bytes=e.file_size, compressed_bytes=e.compress_size,
                  CRC32=e.CRC, flags=e.flag_bits, external_attr=e.external_attr)
             for e in entries if e.filename.startswith(prefix)]
    need(index, "actual original ZIP contains the exact verified typed scope")
    report["archive_entry_count"] = len(entries)
    report["exact_original_upload_member_prefix"] = prefix
    index_raw = json_bytes(index)
    report["complete_original_scope_member_index"] = save(output, "complete-original-scope-index.json", index_raw)
    report["index_transport"] = public_transport("complete-original-scope-index.json", index_raw, None, projection, index)
    need(I["selected_members"] == [dict(role=r, relative=p, kind=k) for r, p, k in FIXED_MEMBERS],
         "all twenty fixed diagnostic member selectors")
    for role, relative, kind in FIXED_MEMBERS:
        name = prefix + relative
        if name not in by_name:
            report["absent_original_members"].append(dict(role=role, original_member=name,
                observed_absent_from_complete_directory=True, never_inferred_success=True))
            continue
        try:
            entry = by_name[name]
            if entry.file_size <= MAX_MEMBER and entry.compress_size <= MAX_MEMBER:
                raw, actual = selected_member(archive, name, output, role, report, emit_complete=False)
                del raw
                path = output / "members" / role
            else:
                path, actual = stage_large_member(archive, name, output, role, report)
            checkpoint(output, report, "whole-original-member-retained-" + role)
            if kind == "json":
                project_report(role, path, actual, output, report, projection)
            else:
                transport_text(role, path, actual, output, report, projection)
        except Exception:
            report["member_errors"].append(dict(role=role, original_member=name,
                complete_traceback=traceback.format_exc()))
        gc.collect()
    need(report["members"], "at least one exact original diagnostic member retained")
    need(not report["member_errors"], "every present selected original member retained completely")
    checkpoint(output, report, "all-present-selected-original-members-retained")


def verify_helper_custody(root, I, report):
    original_raw = read_source(root, I["reader_helper_donor"]["frozen"])
    bind_identity(identity(original_raw), I["reader_helper_donor"]["original"],
                  "whole original immutable reader donor")
    current_raw = Path(__file__).read_bytes()
    bind_identity(identity(current_raw), I["program"], "whole executing reader")
    original = original_raw.decode("utf-8", "strict")
    current = current_raw.decode("utf-8", "strict")
    expected = ("need", "identity", "decode", "json_bytes", "emit", "save",
                "NoRedirect", "api_read", "artifact_location", "download_archive",
                "selected_member", "bind_identity", "read_source", "file_identity",
                "checkpoint", "stage_large_member")
    need(I["unchanged_reader_helpers"] == list(expected), "sixteen unchanged reader helpers")
    trees = [ast.parse(text) for text in (original, current)]
    nodes = [{node.name: node for node in tree.body
              if isinstance(node, (ast.FunctionDef, ast.ClassDef))} for tree in trees]
    complete = []
    for name in expected:
        need(name in nodes[0] and name in nodes[1], "exact named original helper")
        before = ast.get_source_segment(original, nodes[0][name])
        after = ast.get_source_segment(current, nodes[1][name])
        need(type(before) is str and before == after, "whole original helper body retained " + name)
        complete.append(dict(name=name, complete_source_identity=identity(before.encode("utf-8")),
                             whole_source_equal=True))
    report["unchanged_reader_helper_custody"] = complete


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and not sys.flags.optimize,
         "CPython3.12 without optimization")
    raw = args.input.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "whole fixed input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.typed-permute-original-failure-input.v1"
         and I["repository"] == "TrillionniumFoundation/HeptaTorch"
         and I["run_id"] == 51141379703 and I["job_id"] == 157937716481
         and I["original_head"] == "6d4c71beb718f0dfc7d35b61db9aff89df9d2433"
         and I["artifact"]["id"] == 17589518428
         and I["artifact"]["bytes"] == 2921948655
         and I["artifact"]["sha256"] == "57a1eeeca5a4f9b67481f9d5821928dd5a10739af2ff5a95688d415b687619a6"
         and I["member_prefix"] == "hia-typed-permute-noad-51141379703-1/",
         "one fixed original failed typed-permute execution")
    output = args.output.absolute()
    archive_path = args.archive.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh canonical output directory")
    need(archive_path.parent.resolve(strict=True) == archive_path.parent
         and not archive_path.exists() and not archive_path.is_symlink(), "one fresh ZIP destination")
    output.mkdir()
    report = dict(schema="heptatorch.typed-permute-original-failure-recovery.v1",
        status="ENTERED", input_identity=identity(raw), metadata=[], members=[],
        selected_bytes=0, large_member_space_checks=[], phases=[],
        absent_original_members=[], member_errors=[], report_projections=[], text_transports=[],
        original_run_id=I["run_id"], original_job_id=I["job_id"], original_head=I["original_head"],
        original_outcome="failure", original_terminal_log_requests=0,
        new_Torch_execution=False, new_native_execution=False,
        original_files_modified=False, original_exit_codes_reclassified=False,
        qualification_granted=False)
    token = location = None
    projection = None
    try:
        root = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
        verify_helper_custody(root, I, report)
        projection_raw = read_source(root, I["projection_source"])
        projection = types.ModuleType("fixed_typed_failure_projection")
        exec(compile(projection_raw, I["projection_source"]["path"], "exec",
                     dont_inherit=True, optimize=0), projection.__dict__)
        sources = {}
        for name, row in I["source_snapshots"].items():
            body = read_source(root, row["frozen"])
            bind_identity(identity(body), row["original"], "whole original source " + name)
            sources[name] = body
        need(set(sources) == {"original_workflow", "original_driver", "original_fixture", "original_native_adapter"},
             "all four frozen original writer sources")
        need(b'out/"processes"/name' in sources["original_driver"]
             and b'out/"children"/name' in sources["original_driver"]
             and b'out/"collection-report.json"' in sources["original_driver"]
             and b'out/"child-report.json"' in sources["original_driver"]
             and b'out/"suite-report.json"' in sources["original_driver"]
             and b'"suite-progress.json"' in sources["original_driver"]
             and b'directory/("runner."+channel)' in sources["original_driver"],
             "original driver writes the exact selected paths")
        need(b'native_adapter.NativeAPI(base,out/"native-adapter",runtime,observer)' in sources["original_driver"]
             and b'self.output = Path(output).absolute()' in sources["original_native_adapter"]
             and b'target = self.output / "suite-progress.json"' in sources["original_native_adapter"],
             "native suite progress is written in the original native-adapter subdirectory")
        need(b'2>&1 | tee "$TYPED_PERMUTE_SCOPE/qualification.console"' in sources["original_workflow"]
             and b'--output "$TYPED_PERMUTE_SCOPE/qualification"' in sources["original_workflow"]
             and b'hia-typed-permute-noad-${{ github.run_id }}-${{ github.run_attempt }}' in sources["original_workflow"],
             "original workflow scope and whole original console writer")
        original_fixture = decode(sources["original_fixture"])
        bind_identity(original_fixture["programs"]["driver"], I["source_snapshots"]["original_driver"]["original"],
                      "original fixture pins the whole original driver")
        bind_identity(original_fixture["programs"]["native_adapter"],
                      I["source_snapshots"]["original_native_adapter"]["original"],
                      "original fixture pins the whole original native adapter")
        report["source_snapshots"] = I["source_snapshots"]
        report["projection_source"] = I["projection_source"]
        checkpoint(output, report, "fixed-read-only-source-and-original-writer-bindings")
        token = os.environ.get("GH_TOKEN")
        need(type(token) is str and len(token) > 0, "read-only Actions authentication is available")
        opener = urllib.request.build_opener(NoRedirect())
        base = "/repos/TrillionniumFoundation/HeptaTorch/actions/"
        metadata = {}
        for role, endpoint in (("run", "runs/" + str(I["run_id"])),
                               ("job", "jobs/" + str(I["job_id"])),
                               ("artifact", "artifacts/" + str(I["artifact"]["id"]))):
            body, value = api_read(opener, base + endpoint, token)
            fact = save(output, "metadata/" + role + ".json", body)
            transport = public_transport("metadata-" + role + ".json", body, None, projection, value)
            report["metadata"].append(dict(role=role, complete_file=fact, transport=transport))
            metadata[role] = value
        run, job, artifact = metadata["run"], metadata["job"], metadata["artifact"]
        need(run["id"] == I["run_id"] and run["run_attempt"] == 1
             and run["head_sha"] == I["original_head"] and run["path"] == I["workflow_path"]
             and run["status"] == "completed" and run["conclusion"] == "failure",
             "original terminal run identity and failure")
        need(job["id"] == I["job_id"] and job["run_id"] == I["run_id"]
             and job["head_sha"] == I["original_head"]
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "original terminal job identity and failure")
        failed_step = [s for s in job["steps"] if s["number"] == 47]
        need(len(failed_step) == 1 and failed_step[0]["name"] == I["failed_step"]["name"]
             and failed_step[0]["status"] == "completed" and failed_step[0]["conclusion"] == "failure",
             "original typed execution step failed")
        need(artifact["id"] == I["artifact"]["id"] and artifact["name"] == I["artifact"]["name"]
             and artifact["size_in_bytes"] == I["artifact"]["bytes"]
             and artifact["digest"] == "sha256:" + I["artifact"]["sha256"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == I["run_id"]
             and artifact["workflow_run"]["head_sha"] == I["original_head"],
             "exact original artifact size digest and run binding")
        location = artifact_location(opener, base + "artifacts/" + str(I["artifact"]["id"]) + "/zip", token)
        os.environ.pop("GH_TOKEN", None)
        token = None
        report["archive_identity"] = download_archive(location, archive_path, I["artifact"])
        location = None
        bind_identity(file_identity(archive_path), report["archive_identity"],
                      "independent whole ZIP readback after one download")
        report["archive_transport"] = public_transport("complete-ZIP-identity.json",
            json_bytes(report["archive_identity"]), None, projection, report["archive_identity"])
        checkpoint(output, report, "one-whole-original-ZIP-downloaded-and-independently-verified")
        with zipfile.ZipFile(archive_path, mode="r", allowZip64=True) as archive:
            recover_members(archive, I, output, report, projection)
        report["status"] = "COMPLETE_ORIGINAL_TYPED_PERMUTE_DIAGNOSTICS_RECOVERED_ONLY"
    except BaseException:
        report["status"] = "FAIL_ORIGINAL_TYPED_PERMUTE_DIAGNOSTIC_RECOVERY"
        report["complete_recovery_failure"] = traceback.format_exc()
        raise
    finally:
        os.environ.pop("GH_TOKEN", None)
        token = location = None
        report_raw = json_bytes(report)
        fact = save(output, "complete-diagnostic-report.json", report_raw)
        if projection is not None:
            result = public_transport("complete-diagnostic-report.json", report_raw, None, projection, report)
            if not result["emitted"]:
                emit("diagnostic-report-transport-status.json", json_bytes(
                    dict(status=report["status"], complete_report=fact,
                         emitted=False, reason=result["reason"], qualification_granted=False)))
        else:
            emit("diagnostic-report-unavailable.json", json_bytes(dict(
                status=report["status"], complete_report=fact,
                reason="fixed_projection_not_loaded", qualification_granted=False)))

if __name__ == "__main__":
    main()
