#!/usr/bin/env python3
"""Verify one fixed completed ZIP and print its full directory and46 exact original environment files."""
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import resource
import signal
import stat
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
ORIGINAL_COMMIT = "cb661b85b272759dbcaa3fcb9b25cdaf10d0ee8b"
ORIGINAL_BRANCH = "codex/hia-native-20261210-closure"
ORIGINAL_WORKFLOW = ".github/workflows/own1565-ci-source-cold-v3.yml"
ORIGINAL_RUN = 49344264769
ORIGINAL_ATTEMPT = 1
ARTIFACT = 16785514437
ARTIFACT_NAME = "own1565-ci-source-cold-v3-49344264769-1"
ZIP_BYTES = 42445567
ZIP_SHA256 = "43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268"
CHUNK_BYTES = 8192
API = "https://api.github.com/repos/" + REPOSITORY
PREFIX = "HT_OWN1565_ENVIRONMENT_DIAGNOSTIC_V1 "
MAX_METADATA = 65536
STAGE = "startup"

class InvariantError(RuntimeError):
    pass

def need(value, message):
    if not value:
        raise InvariantError(message)

def timeout(_signum, _frame):
    raise TimeoutError("fixed300-second artifact transport bound")

def emit(value):
    print(PREFIX + json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pairs(items):
    value = {}
    for key, item in items:
        need(key not in value, "duplicate metadata JSON key")
        value[key] = item
    return value

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda _x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

OPENER = urllib.request.build_opener(NoRedirect())

def open_bounded(url, headers, maximum, redirects=False):
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        response = OPENER.open(request, timeout=30)
    except urllib.error.HTTPError as exc:
        if redirects and exc.code in (301, 302, 303, 307, 308):
            location = exc.headers.get("Location")
            exc.close()
            need(isinstance(location, str) and location, "explicit artifact redirect")
            return None, location
        raise
    with response:
        need(response.status == 200, "exact successful read response")
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and int(declared) <= maximum, "bounded declared read length")
        raw = response.read(maximum + 1)
        need(len(raw) <= maximum, "read exceeds fixed complete byte bound")
        if declared is not None:
            need(len(raw) == int(declared), "complete declared read length")
        return raw, None

def approved_download_location(location):
    url = urllib.parse.urlsplit(location)
    need(url.scheme == "https" and url.username is None and url.password is None
         and url.port in (None, 443) and not url.fragment, "HTTPS artifact location")
    host = (url.hostname or "").lower()
    approved = (host == "github.com" or host == "objects.githubusercontent.com"
                or host.endswith(".blob.core.windows.net")
                or host.endswith(".actions.githubusercontent.com")
                or host.endswith(".githubusercontent.com")
                or host.endswith(".s3.amazonaws.com")
                or (".s3." in host and host.endswith(".amazonaws.com")))
    need(approved, "artifact redirect host is outside fixed GitHub cloud storage scope")
    return host

def parts(role, raw):
    count = 0
    for offset in range(0, len(raw), CHUNK_BYTES):
        chunk = raw[offset:offset + CHUNK_BYTES]
        emit(dict(kind="part", role=role, index=count, offset=offset,
                  bytes=len(chunk), sha256=hashlib.sha256(chunk).hexdigest(),
                  base64=base64.b64encode(chunk).decode("ascii")))
        count += 1
    return count

MAX_MEMBERS = 20000
MAX_TOTAL_UNCOMPRESSED = 34359738368
MAX_MEMBER_UNCOMPRESSED = 2147483648
MAX_DIAGNOSTIC_FILE = 2097152
MAX_DIAGNOSTIC_TOTAL = 8388608
MAX_DIRECTORY_BYTES = 4194304

def diagnostic_paths():
    return {
        "pipeline/artifact/original/after-launch.json",
        "pipeline/artifact/original/after-launch.stderr",
        "pipeline/artifact/original/after-launch.stdout",
        "pipeline/artifact/original/after/cpuinfo.txt",
        "pipeline/artifact/original/after/initial.json",
        "pipeline/artifact/original/after/meminfo.txt",
        "pipeline/artifact/original/after/python-process-maps.txt",
        "pipeline/artifact/original/after/python-stdlib.json",
        "pipeline/artifact/original/after/result.json",
        "pipeline/artifact/original/after/self-cgroup.txt",
        "pipeline/artifact/original/before-launch.json",
        "pipeline/artifact/original/before-launch.stderr",
        "pipeline/artifact/original/before-launch.stdout",
        "pipeline/artifact/original/before/cpuinfo.txt",
        "pipeline/artifact/original/before/initial.json",
        "pipeline/artifact/original/before/meminfo.txt",
        "pipeline/artifact/original/before/python-process-maps.txt",
        "pipeline/artifact/original/before/python-stdlib.json",
        "pipeline/artifact/original/before/result.json",
        "pipeline/artifact/original/before/self-cgroup.txt",
        "pipeline/artifact/original/scope.txt",
        "pipeline/artifact/result-install.json",
        "pipeline/derivation/actual-environment.json",
        "pipeline/derivation/actual-python-stdlib.json",
        "pipeline/derivation/derivation.json",
        "pipeline/execution/finish-environment/fresh-environment-launcher.json",
        "pipeline/execution/finish-environment/fresh-environment.stderr",
        "pipeline/execution/finish-environment/fresh-environment.stdout",
        "pipeline/execution/finish-environment/fresh-environment/cpuinfo.txt",
        "pipeline/execution/finish-environment/fresh-environment/initial.json",
        "pipeline/execution/finish-environment/fresh-environment/meminfo.txt",
        "pipeline/execution/finish-environment/fresh-environment/python-process-maps.txt",
        "pipeline/execution/finish-environment/fresh-environment/python-stdlib.json",
        "pipeline/execution/finish-environment/fresh-environment/result.json",
        "pipeline/execution/finish-environment/fresh-environment/self-cgroup.txt",
        "pipeline/execution/fresh-environment-launcher.json",
        "pipeline/execution/fresh-environment.stderr",
        "pipeline/execution/fresh-environment.stdout",
        "pipeline/execution/fresh-environment/cpuinfo.txt",
        "pipeline/execution/fresh-environment/initial.json",
        "pipeline/execution/fresh-environment/meminfo.txt",
        "pipeline/execution/fresh-environment/python-process-maps.txt",
        "pipeline/execution/fresh-environment/python-stdlib.json",
        "pipeline/execution/fresh-environment/result.json",
        "pipeline/execution/fresh-environment/self-cgroup.txt",
        "pipeline/execution/result.json",
    }

def read_diagnostics(archive):
    # Parse only after the whole fixed compressed ZIP SHA was verified.
    # No member is extracted to disk or imported/executed.
    requested = diagnostic_paths()
    rows, selected, missing, actual_names = [], {}, [], set()
    total = 0
    with zipfile.ZipFile(io.BytesIO(archive), "r") as source:
        members = source.infolist()
        need(0 < len(members) <= MAX_MEMBERS, "bounded complete original ZIP directory")
        for index, member in enumerate(members):
            name = member.filename
            need(name == member.orig_filename and isinstance(name, str) and name
                 and len(name.encode("utf-8")) <= 4096 and "\\" not in name
                 and "\x00" not in name and not name.startswith("/"),
                 "complete ordinary original member path")
            stripped = name[:-1] if member.is_dir() else name
            parts_ = PurePosixPath(stripped).parts
            need(parts_ and all(part not in ("", ".", "..") for part in parts_)
                 and "/".join(parts_) == stripped and stripped not in actual_names,
                 "unique canonical original member path")
            actual_names.add(stripped)
            mode = member.external_attr >> 16
            kind = stat.S_IFMT(mode)
            need(not (member.flag_bits & 1) and member.compress_type in (0, 8),
                 "unencrypted stored or DEFLATE original member")
            need(kind in (0, stat.S_IFREG, stat.S_IFDIR)
                 and not (member.is_dir() and kind == stat.S_IFREG)
                 and not (not member.is_dir() and kind == stat.S_IFDIR),
                 "ordinary file or directory; never symbolic/special link")
            need(0 <= member.file_size <= MAX_MEMBER_UNCOMPRESSED
                 and 0 <= member.compress_size <= len(archive)
                 and 0 <= member.header_offset < len(archive),
                 "bounded complete original directory extents")
            need(not member.is_dir() or member.file_size == 0, "empty directory entry")
            total += member.file_size
            need(total <= MAX_TOTAL_UNCOMPRESSED, "whole declared uncompressed bound")
            chosen = name in requested and not member.is_dir()
            rows.append(dict(index=index, name=name, directory=member.is_dir(),
                bytes=member.file_size, compressed_bytes=member.compress_size,
                compression=member.compress_type, CRC32=member.CRC, flag_bits=member.flag_bits,
                external_attr=member.external_attr, create_system=member.create_system,
                create_version=member.create_version, extract_version=member.extract_version,
                header_offset=member.header_offset, timestamp=list(member.date_time),
                extra=pin(member.extra), comment=pin(member.comment), selected=chosen))
        selected_rows = [row for row in rows if row["selected"]]
        need(selected_rows, "at least one original diagnostic file")
        need(all(row["bytes"] <= MAX_DIAGNOSTIC_FILE for row in selected_rows)
             and sum(row["bytes"] for row in selected_rows) <= MAX_DIAGNOSTIC_TOTAL,
             "all selected diagnostic files fit complete, untruncated byte bounds")
        for row in selected_rows:
            with source.open(members[row["index"]], "r") as stream:
                raw = stream.read(row["bytes"] + 1)
                need(len(raw) == row["bytes"] and stream.read(1) == b"",
                     "selected original member complete size, CRC and EOF")
            selected["original-members/" + row["name"]] = raw
            row["complete_body"] = pin(raw)
        file_names = {row["name"] for row in rows if not row["directory"]}
        missing = sorted(requested - file_names)
    directory = dict(schema="heptatorch.own1565.original-artifact-diagnostic-directory.v1",
        original_ZIP=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256), directory_entries=len(rows),
        ordinary_files=sum(not row["directory"] for row in rows),
        declared_uncompressed_bytes=total, entries=rows,
        exact_requested_paths=sorted(requested), absent_requested_paths=missing,
        selected_paths=sorted(row["name"] for row in rows if row["selected"]),
        selection_rule="Only the complete explicit diagnostic_paths set; no arbitrary suffix search",
        selected_contents_complete=True, all_member_contents_read=False,
        no_extraction=True, no_product_execution=True)
    directory_raw = (json.dumps(directory, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(directory_raw) <= MAX_DIRECTORY_BYTES, "complete directory JSON bound")
    return directory_raw, selected, directory

def main():
    global STAGE
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(300)
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux", "independent stdlib transport interpreter")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.flags.optimize == 0, "isolated assertions-enabled transport")
    token = os.environ.pop("GH_TOKEN", "")
    need(bool(token), "read-only Actions token is present")
    context = {key: os.environ.get(key) for key in
               ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB")}
    need(context["GITHUB_REPOSITORY"] == REPOSITORY, "same repository read scope")
    python = Path(sys.executable).resolve(strict=True)
    before = python.stat()
    need(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= 33554432, "ordinary current transport Python")
    python_raw = python.read_bytes()
    after = python.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
         and len(python_raw) == before.st_size, "current interpreter bytes stable")
    emit(dict(kind="start", schema="heptatorch.own1565.artifact-transport.v1",
              transport_context=context, actual_python=dict(path=str(python), version=sys.version, **pin(python_raw)),
              original_run_id=ORIGINAL_RUN, original_run_attempt=ORIGINAL_ATTEMPT,
              artifact_id=ARTIFACT, expected_ZIP=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256),
              chunk_bytes=CHUNK_BYTES, scope="read original artifact only",
              SOURCE=False, cold=False, witness_rerun=False, native=False, Torch=False))
    auth = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-original-artifact-readback"}
    STAGE = "read_original_run"
    run_raw, location = open_bounded(API + "/actions/runs/" + str(ORIGINAL_RUN), auth, MAX_METADATA)
    need(location is None, "metadata redirects are not followed")
    run = parse(run_raw)
    need(run["id"] == ORIGINAL_RUN and run["run_attempt"] == ORIGINAL_ATTEMPT
         and run["head_sha"] == ORIGINAL_COMMIT and run["head_branch"] == ORIGINAL_BRANCH
         and run["path"] == ORIGINAL_WORKFLOW and run["event"] == "push"
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "complete fixed original terminal run identity")
    STAGE = "read_original_artifact_metadata"
    metadata_raw, location = open_bounded(API + "/actions/artifacts/" + str(ARTIFACT), auth, MAX_METADATA)
    need(location is None, "artifact metadata redirects are not followed")
    artifact = parse(metadata_raw)
    need(artifact["id"] == ARTIFACT and artifact["name"] == ARTIFACT_NAME
         and artifact["size_in_bytes"] == ZIP_BYTES and artifact["digest"] == "sha256:" + ZIP_SHA256
         and artifact["expired"] is False, "complete original artifact identity")
    ar = artifact["workflow_run"]
    need(ar["id"] == ORIGINAL_RUN and ar["head_sha"] == ORIGINAL_COMMIT
         and ar["head_branch"] == ORIGINAL_BRANCH, "original artifact belongs to fixed run")
    STAGE = "download_original_archive"
    archive, location = open_bounded(API + "/actions/artifacts/" + str(ARTIFACT) + "/zip",
                                     auth, ZIP_BYTES, redirects=True)
    # Authorization is sent only to the three literal api.github.com endpoints above.
    # Every redirected request uses a fresh header dictionary without credentials.
    redirect_hosts = []
    while location is not None:
        need(len(redirect_hosts) < 3, "bounded artifact redirect chain")
        redirect_hosts.append(approved_download_location(location))
        archive, location = open_bounded(location, {"User-Agent": "HeptaTorch-original-artifact-readback"},
                                         ZIP_BYTES, redirects=True)
    need(archive is not None and len(archive) == ZIP_BYTES
         and hashlib.sha256(archive).hexdigest() == ZIP_SHA256, "entire original ZIP bytes/SHA256")
    del auth, token
    STAGE = "inspect_original_directory_and_selected_files"
    directory_raw, selected, directory = read_diagnostics(archive)
    roles = {"original-run.json": run_raw, "original-artifact.json": metadata_raw,
             "original-member-directory.json": directory_raw}
    roles.update(selected)
    manifest = {role: dict(**pin(raw), parts=(len(raw) + CHUNK_BYTES - 1) // CHUNK_BYTES)
                for role, raw in roles.items()}
    emit(dict(kind="manifest", roles=manifest, redirect_hosts=redirect_hosts,
              authorization_forwarded_to_download_host=False))
    STAGE = "emit_complete_original_bytes"
    actual_parts = {role: parts(role, raw) for role, raw in roles.items()}
    need(all(actual_parts[role] == manifest[role]["parts"] for role in roles), "all original chunks emitted")
    emit(dict(kind="complete", status="PASS_READ_ONLY_ORIGINAL_ARTIFACT_DIAGNOSTICS",
              roles=manifest, emitted_parts=actual_parts, original_run_id=ORIGINAL_RUN, artifact_id=ARTIFACT,
              ZIP=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256),
              directory_entries=directory["directory_entries"],
              ordinary_files=directory["ordinary_files"],
              selected_paths=directory["selected_paths"],
              absent_requested_paths=directory["absent_requested_paths"],
              original_ZIP_whole_hash_verified=True, original_ZIP_bytes_emitted=False,
              selected_original_contents_complete=True, all_member_contents_read=False,
              SOURCE=False, cold=False, witness_rerun=False, native=False, Torch=False))
    signal.alarm(0)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except BaseException as exc:
        # Do not expose the token or a temporary signed download URL in public logs.
        detail = str(exc) if isinstance(exc, (InvariantError, TimeoutError)) else type(exc).__name__
        emit(dict(kind="failure", stage=STAGE, type=type(exc).__name__, message=detail,
                  http_status=exc.code if isinstance(exc, urllib.error.HTTPError) else None,
                  source_frames=traceback.format_tb(exc.__traceback__),
                  original_run_id=ORIGINAL_RUN, artifact_id=ARTIFACT,
                  witness_rerun=False, SOURCE=False, cold=False, native=False, Torch=False))
        raise SystemExit(1)
