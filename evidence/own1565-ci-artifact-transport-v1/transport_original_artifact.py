#!/usr/bin/env python3
"""Read exactly one completed CI artifact and print its unchanged bytes in bounded chunks."""
import base64
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import signal
import stat
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
ORIGINAL_COMMIT = "1feedc6ff713694c5da8d633010cff816b3a6c61"
ORIGINAL_BRANCH = "codex/hia-native-20261210-closure"
ORIGINAL_WORKFLOW = ".github/workflows/own1565-ci-witness.yml"
ORIGINAL_RUN = 49317312621
ORIGINAL_ATTEMPT = 1
ARTIFACT = 16767308444
ARTIFACT_NAME = "own1565-ci-environment-49317312621-1"
ZIP_BYTES = 469824
ZIP_SHA256 = "9289b8bf0640d06fc95b9f0f3cff46c609376ea1999e00adb43dfbfba12573b9"
CHUNK_BYTES = 8192
API = "https://api.github.com/repos/" + REPOSITORY
PREFIX = "HT_OWN1565_ARTIFACT_V1 "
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
         and run["status"] == "completed" and run["conclusion"] == "success",
         "complete fixed original successful run identity")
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
    roles = {"original-run.json": run_raw, "original-artifact.json": metadata_raw, "original-artifact.zip": archive}
    manifest = {role: dict(**pin(raw), parts=(len(raw) + CHUNK_BYTES - 1) // CHUNK_BYTES)
                for role, raw in roles.items()}
    emit(dict(kind="manifest", roles=manifest, redirect_hosts=redirect_hosts,
              authorization_forwarded_to_download_host=False))
    STAGE = "emit_complete_original_bytes"
    actual_parts = {role: parts(role, raw) for role, raw in roles.items()}
    need(all(actual_parts[role] == manifest[role]["parts"] for role in roles), "all original chunks emitted")
    emit(dict(kind="complete", status="PASS_READ_ONLY_ORIGINAL_ARTIFACT_TRANSPORT",
              roles=manifest, emitted_parts=actual_parts, original_run_id=ORIGINAL_RUN, artifact_id=ARTIFACT,
              ZIP=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256), SOURCE=False, cold=False,
              witness_rerun=False, native=False, Torch=False))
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
