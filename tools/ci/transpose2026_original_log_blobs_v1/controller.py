#!/usr/bin/env python3
"""Read and publish complete logs and UTF8 roles of one existing diagnostic job."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import resource
import signal
import stat
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com/repos/" + REPOSITORY
PREFIX = "HT_TRANSPOSE2026_ORIGINAL_LOG_BLOBS_V1 "
ORIGINAL_PREFIX = "HT_TRANSPOSE2026_DIAGNOSTIC_V1 "
CHUNK = 262144
MAX_METADATA = 131072
MAX_LOG = 104857600
MAX_ROLE_TOTAL = 67108864
BLOB_CHUNK = 1048576
MAX_GIT_REPLY = 2097152
STAGE = "startup"
PENDING_BLOB = None
TIMED_OUT = False

class InvariantError(RuntimeError):
    pass

def need(value, message):
    if not value:
        raise InvariantError(message)

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda _x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")

def emit(value):
    print(PREFIX + json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False), flush=True)

def identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size, st.st_uid, st.st_gid, st.st_mtime_ns, st.st_ctime_ns)

def pin_file(path, maximum=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link local file")
    if maximum is not None:
        need(before.st_size <= maximum, "local file size limit")
    digest = hashlib.sha256()
    total = 0
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb", buffering=0) as stream:
        need(identity(os.fstat(stream.fileno())) == identity(before), "stable opened local file")
        while True:
            block = stream.read(CHUNK)
            if not block:
                break
            digest.update(block)
            total += len(block)
        need(identity(os.fstat(stream.fileno())) == identity(before), "stable complete local file")
    need(identity(path.lstat()) == identity(before) and total == before.st_size, "stable local file path")
    return {"bytes": total, "sha256": digest.hexdigest()}

def exclusive(path):
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb", buffering=0)

def save(path, raw):
    with exclusive(path) as stream:
        stream.write(raw)
        os.fsync(stream.fileno())

def save_json(path, value):
    save(path, encode(value))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

OPENER = urllib.request.build_opener(NoRedirect())

def open_get(url, headers, redirect_allowed=False):
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        response = OPENER.open(request, timeout=60)
    except urllib.error.HTTPError as error:
        if redirect_allowed and error.code in (301, 302, 303, 307, 308):
            location = error.headers.get("Location")
            error.close()
            need(type(location) is str and bool(location), "explicit artifact redirect")
            return None, location
        raise
    need(response.status == 200, "successful GET response")
    return response, None

def bounded_body(response, maximum):
    declared = response.headers.get("Content-Length")
    if declared is not None:
        need(declared.isdecimal() and int(declared) <= maximum, "bounded declared metadata length")
    data = bytearray()
    while True:
        block = response.read(min(65536, maximum - len(data) + 1))
        if not block:
            break
        need(len(data) + len(block) <= maximum, "metadata limit before append")
        data.extend(block)
    if declared is not None:
        need(len(data) == int(declared), "complete declared metadata body")
    return bytes(data)

def api_json(path, auth):
    need(path.startswith("/actions/") and "?" not in path and ".." not in path, "literal Actions API path")
    response, redirect = open_get(API + path, auth)
    need(redirect is None and response is not None, "metadata redirects are not followed")
    with response:
        raw = bounded_body(response, MAX_METADATA)
    return raw, parse(raw)

def approved_location(location):
    value = urllib.parse.urlsplit(location)
    need(value.scheme == "https" and value.username is None and value.password is None
        and value.port in (None, 443) and not value.fragment, "HTTPS artifact download location")
    host = (value.hostname or "").lower()
    approved = (host == "github.com" or host == "objects.githubusercontent.com"
        or host.endswith(".blob.core.windows.net")
        or host.endswith(".actions.githubusercontent.com")
        or host.endswith(".githubusercontent.com")
        or host.endswith(".s3.amazonaws.com")
        or (".s3." in host and host.endswith(".amazonaws.com")))
    need(approved, "download host belongs to GitHub artifact storage")
    return host

def download_original_log(job_id, auth, path):
    need(job_id == 152113279043, "one exact already-completed diagnostic job log")
    response, location = open_get(API + "/actions/jobs/" + str(job_id) + "/logs", auth, True)
    hosts = []
    while location is not None:
        need(len(hosts) < 3, "bounded normal log-download redirects")
        hosts.append(approved_location(location))
        response, location = open_get(location, {"User-Agent": "HeptaTorch-original-log-blob-transport"}, True)
    need(response is not None, "original completed diagnostic log available")
    digest = hashlib.sha256()
    total = 0
    with response:
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and 0 < int(declared) <= MAX_LOG, "bounded original log Content-Length")
        with exclusive(path) as output:
            while True:
                block = response.read(min(CHUNK, MAX_LOG - total + 1))
                if not block:
                    break
                need(total + len(block) <= MAX_LOG, "original log cap before file write")
                output.write(block)
                digest.update(block)
                total += len(block)
            os.fsync(output.fileno())
        if declared is not None:
            need(total == int(declared), "complete original log declared extent")
    need(total > 0, "nonempty completed original diagnostic log")
    expected = {"bytes": total, "sha256": digest.hexdigest()}
    need(pin_file(path, MAX_LOG) == expected, "full original log independently reread")
    return {"whole": expected, "redirect_hosts": hosts,
        "authorization_forwarded_to_download_host": False}

def recover_roles(log_path, output, original_config, source):
    before = identity(log_path.lstat())
    start = manifest = complete = None
    counts = {}
    files = {}
    handles = {}
    states = {}
    frames = 0
    selected = original_config["selected_paths"]
    allowed = set(selected) | {"original-run.json", "original-jobs.json",
        "original-artifact.json", "diagnostic-result.json"}
    try:
        with log_path.open("rb") as stream:
            need(identity(os.fstat(stream.fileno())) == before, "original log stable before protocol read")
            while True:
                line = stream.readline(65537)
                if not line:
                    break
                need(len(line) <= 65536, "bounded actual diagnostic log line")
                text = line.decode("utf-8", "strict").rstrip("\r\n")
                at = text.find(ORIGINAL_PREFIX)
                if at < 0:
                    continue
                raw = text[at + len(ORIGINAL_PREFIX):]
                if not raw.startswith("{"):
                    continue
                need(re.fullmatch(r"\ufeff?(?:\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z )?", text[:at]) is not None,
                    "only complete timestamp/BOM diagnostic frames")
                frame = parse(raw)
                frames += 1
                need(frames <= 8205 and frame["kind"] != "failure", "complete bounded successful original protocol")
                if frame["kind"] == "start":
                    need(start is None and manifest is None and complete is None, "single leading original start")
                    start = frame
                    ctx = frame["context"]
                    need(ctx["GITHUB_REPOSITORY"] == REPOSITORY and ctx["GITHUB_SHA"] == source["head_sha"]
                        and ctx["GITHUB_RUN_ID"] == str(source["run_id"])
                        and ctx["GITHUB_RUN_ATTEMPT"] == str(source["attempt"]), "exact source diagnostic context")
                    need(frame["original"] == original_config["original"]
                        and frame["artifact"] == original_config["artifact"], "original failed product target unchanged")
                    need(frame["config"] == source["original_config"], "complete original diagnostic config")
                elif frame["kind"] == "manifest":
                    need(start is not None and manifest is None and complete is None, "one original role manifest")
                    manifest = frame
                    roles = frame["roles"]
                    need(type(roles) is dict and 6 <= len(roles) <= 10 and set(roles) <= allowed,
                        "only the fixed original provenance and selected roles")
                    need({"original-run.json", "original-jobs.json", "original-artifact.json", "diagnostic-result.json"} <= set(roles),
                        "all four original provenance roles")
                    total = 0
                    for number, (role, spec) in enumerate(roles.items()):
                        need(set(spec) == {"bytes", "sha256", "parts"} and type(spec["bytes"]) is int
                            and 0 <= spec["bytes"] <= MAX_ROLE_TOTAL and re.fullmatch("[0-9a-f]{64}", spec["sha256"])
                            and type(spec["parts"]) is int and spec["parts"] == (spec["bytes"] + 8191) // 8192,
                            "complete bounded original role identity")
                        total += spec["bytes"]
                        path = output / ("role-%02d.utf8" % number)
                        files[role] = path
                        handles[role] = exclusive(path)
                        states[role] = {"index": 0, "offset": 0, "digest": hashlib.sha256()}
                    need(total <= MAX_ROLE_TOTAL, "same original complete role-byte cap")
                elif frame["kind"] == "part":
                    need(manifest is not None and complete is None and frame["role"] in states, "declared original role part")
                    role = frame["role"]
                    state = states[role]
                    spec = manifest["roles"][role]
                    need(type(frame["index"]) is int and type(frame["offset"]) is int
                        and frame["index"] == state["index"] and frame["offset"] == state["offset"]
                        and type(frame["bytes"]) is int and 0 < frame["bytes"] <= 8192, "contiguous original part indexes")
                    block = base64.b64decode(frame["base64"], validate=True)
                    need(len(block) == frame["bytes"] and base64.b64encode(block).decode("ascii") == frame["base64"]
                        and hashlib.sha256(block).hexdigest() == frame["sha256"], "whole exact original part")
                    need(state["offset"] + len(block) <= spec["bytes"], "original role extent before write")
                    handles[role].write(block)
                    state["digest"].update(block)
                    state["index"] += 1
                    state["offset"] += len(block)
                elif frame["kind"] == "complete":
                    need(manifest is not None and complete is None, "single original completion")
                    complete = frame
                    need(frame["status"] == "PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT"
                        and frame["roles"] == manifest["roles"]
                        and frame["original_run_id"] == original_config["original"]["run_id"]
                        and frame["artifact_id"] == original_config["artifact"]["id"], "same full original terminal roles")
                else:
                    raise InvariantError("unknown original diagnostic frame")
            need(identity(os.fstat(stream.fileno())) == before, "original log stable through actual EOF")
        need(identity(log_path.lstat()) == before and start is not None and manifest is not None
            and complete is not None, "complete original log and protocol through EOF")
        for value in (start, complete):
            need(all(value[key] is False for key in ("SOURCE", "cold", "native", "Torch", "product_rerun")),
                "no product execution in original diagnostic")
        for role, state in states.items():
            spec = manifest["roles"][role]
            need(state["offset"] == spec["bytes"] and state["digest"].hexdigest() == spec["sha256"]
                and state["index"] == spec["parts"] == complete["parts"][role], "complete original role hash and every part")
            os.fsync(handles[role].fileno())
            counts[role] = state["index"]
    finally:
        for stream in handles.values():
            stream.close()
    for role, path in files.items():
        expected = {key: manifest["roles"][role][key] for key in ("bytes", "sha256")}
        need(pin_file(path, MAX_ROLE_TOTAL) == expected, "independently reread complete recovered role")
    return {"start": start, "manifest": manifest, "complete": complete, "frames": frames,
        "parts": counts}, files

def verify_recovered_origin(protocol, files, original_config):
    def small(role):
        need(files[role].stat().st_size <= MAX_METADATA, "bounded original provenance JSON")
        return parse(files[role].read_bytes())
    run = small("original-run.json")
    jobs = small("original-jobs.json")
    artifact = small("original-artifact.json")
    result = small("diagnostic-result.json")
    o = original_config["original"]
    a = original_config["artifact"]
    need(run["id"] == o["run_id"] and run["head_sha"] == o["head_sha"] and run["head_branch"] == o["branch"]
        and run["run_attempt"] == o["attempt"] and run["path"] == o["workflow"] and run["status"] == "completed"
        and run["conclusion"] == "failure", "original failed product run preserved")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "whole original product job set")
    j = jobs["jobs"][0]
    need(j["id"] == o["job_id"] and j["run_id"] == o["run_id"] and j["head_sha"] == o["head_sha"]
        and j["status"] == "completed" and j["conclusion"] == "failure", "original failed product job")
    failed = [x for x in j["steps"] if x["number"] == 18]
    need(len(failed) == 1 and failed[0]["conclusion"] == "failure", "original comparison failure retained")
    need(artifact["id"] == a["id"] and artifact["name"] == a["name"] and artifact["size_in_bytes"] == a["bytes"]
        and artifact["digest"] == "sha256:" + a["sha256"] and artifact["workflow_run"]["id"] == o["run_id"]
        and artifact["workflow_run"]["head_sha"] == o["head_sha"], "complete original product artifact identity")
    need(result["status"] == "PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT"
        and result["original"] == o and result["artifact"] == a
        and result["raw_bytes_transformed"] is False
        and result["download"]["authorization_forwarded_to_download_host"] is False,
        "whole original successful diagnostic result")
    need(all(result[key] is False for key in ("SOURCE", "cold", "native", "Torch", "product_rerun")),
        "no original diagnostic product execution")
    need(result["metadata"]["zip"]["bytes"] == a["bytes"] and result["metadata"]["zip"]["sha256"] == a["sha256"],
        "original full ZIP identity")
    tar = result["full_tar"]
    inner = result["metadata"]["headers"]["archive"]
    need(tar["tar_bytes"] == inner["size"] and tar["tar_sha256"] == inner["sha256"]
        and tar["members"] == result["metadata"]["population"]["members"], "original full TAR result")
    selected = [x["path"] for x in tar["selection"]]
    absent = result["absent_selected_paths"]
    need(sorted(selected + absent) == sorted(original_config["selected_paths"])
        and len(set(selected + absent)) == 6 and len(files) == 4 + len(selected),
        "six original selected paths all accounted for")
    need(absent == protocol["manifest"]["absent_selected_paths"] == protocol["complete"]["absent_selected_paths"],
        "complete original explicit absence boundary")
    for row in tar["selection"]:
        expected = {"bytes": row["original_record"]["size"], "sha256": row["original_record"]["sha256"]}
        need(pin_file(files[row["path"]], MAX_ROLE_TOTAL) == expected, "selected exact original bytes")
    return {"original_run_id": o["run_id"], "original_artifact_id": a["id"],
        "original_artifact_verified_by_source_job": a, "absent_selected_paths": absent,
        "selected_paths": selected, "whole_original_log_and_all_roles_verified": True}

def utf8_chunks(path):
    before = identity(path.lstat())
    offset = 0
    pending = b""
    with path.open("rb") as stream:
        need(identity(os.fstat(stream.fileno())) == before, "stable UTF8 source before chunking")
        while True:
            block = stream.read(CHUNK)
            pending += block
            final = not block
            while len(pending) >= BLOB_CHUNK or (final and pending):
                candidate = pending[:BLOB_CHUNK]
                cut = len(candidate)
                try:
                    text = candidate.decode("utf-8", "strict")
                except UnicodeDecodeError as error:
                    need(not final or len(pending) > BLOB_CHUNK, "complete UTF8 at source EOF")
                    need(error.end == len(candidate) and error.start >= len(candidate) - 3
                        and error.reason == "unexpected end of data", "only a split UTF8 codepoint at blob boundary")
                    cut = error.start
                    text = candidate[:cut].decode("utf-8", "strict")
                raw = candidate[:cut]
                need(0 < len(raw) <= BLOB_CHUNK and text.encode("utf-8") == raw, "exact bounded UTF8 blob bytes")
                yield offset, raw, text
                offset += len(raw)
                pending = pending[cut:]
            if final:
                break
        need(identity(os.fstat(stream.fileno())) == before and offset == before[4], "whole UTF8 source extent")
    need(identity(path.lstat()) == before, "unchanged UTF8 source after chunking")

def put_immutable_blob(role, index, offset, raw, text, auth):
    global PENDING_BLOB
    sha = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    expected = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "git_blob_sha1": sha}
    PENDING_BLOB = {"role": role, "index": index, "offset": offset, **expected}
    body = encode({"content": text, "encoding": "utf-8"})
    need(len(body) <= 7 * BLOB_CHUNK, "bounded exact Git create body")
    request = urllib.request.Request(API + "/git/blobs", data=body,
        headers=dict(auth, **{"Content-Type": "application/json"}), method="POST")
    create_raw = None
    create_error = None
    try:
        with OPENER.open(request, timeout=60) as response:
            need(response.status == 201, "immutable blob creation HTTP201")
            create_raw = bounded_body(response, MAX_METADATA)
        created = parse(create_raw)
        need(created["sha"] == sha, "actual immutable blob equals precomputed complete Git identity")
    except urllib.error.HTTPError as error:
        code = error.code
        error.close()
        if 400 <= code < 500:
            raise InvariantError("immutable blob POST rejected HTTP%d" % code)
        create_error = {"type": type(error).__name__, "http_status": code}
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        if TIMED_OUT:
            raise
        create_error = {"type": type(error).__name__, "http_status": None}
    need(re.fullmatch("[0-9a-f]{40}", sha) is not None, "locally computed readback identity")
    response, redirect = open_get(API + "/git/blobs/" + sha, auth)
    need(redirect is None and response is not None, "no blob-readback redirect")
    with response:
        fetched_raw = bounded_body(response, MAX_GIT_REPLY)
    fetched = parse(fetched_raw)
    need(fetched["sha"] == sha and fetched["size"] == len(raw) and fetched["encoding"] == "base64",
        "whole actual immutable blob metadata")
    encoded = fetched["content"].replace("\n", "")
    actual = base64.b64decode(encoded, validate=True)
    need(base64.b64encode(actual).decode("ascii") == encoded and actual == raw,
        "whole independent actual immutable blob readback")
    result = {"role": role, "index": index, "offset": offset, **expected, "actual_git": sha,
        "full_readback": True, "create_original_response_text": create_raw.decode("utf-8") if create_raw is not None else None,
        "create_original_error": create_error, "ambiguous_create_reconciled_only_by_exact_GET": create_error is not None,
        "full_readback_response": {"bytes": len(fetched_raw), "sha256": hashlib.sha256(fetched_raw).hexdigest()}}
    PENDING_BLOB = None
    return result

def publish_utf8_file(role, path, auth):
    before = pin_file(path, MAX_LOG)
    chunks = []
    total = 0
    digest = hashlib.sha256()
    for index, (offset, raw, text) in enumerate(utf8_chunks(path)):
        need(offset == total and index < 102, "bounded contiguous blob publication")
        item = put_immutable_blob(role, index, offset, raw, text, auth)
        chunks.append(item)
        digest.update(raw)
        total += len(raw)
        emit({"kind": "blob", **item})
    need({"bytes": total, "sha256": digest.hexdigest()} == before and pin_file(path, MAX_LOG) == before,
        "whole unchanged file published in complete bounded UTF8 blobs")
    return {**before, "chunks": chunks, "complete_UTF8_bytes": True}

def timeout(_signal, _frame):
    global TIMED_OUT
    TIMED_OUT = True
    raise TimeoutError("fixed1200-second read-only original-log transport bound")

def main():
    global STAGE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    parser.add_argument("--original-config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(1200)
    need(sys.platform == "linux" and platform.python_implementation() == "CPython"
        and sys.version_info[:2] == (3, 12), "fixed independent Linux CPython3.12 transport")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.flags.optimize == 0, "isolated assertions-enabled transport")
    cpin = pin_file(args.config, MAX_METADATA)
    need(cpin["sha256"] == args.config_sha256, "complete frozen transport config")
    config = parse(args.config.read_bytes())
    need(set(config) == {"schema", "repository", "controller", "source", "allowed_api", "limits"},
        "exact log-transport configuration")
    need(config["schema"] == "heptatorch.transpose2026.original-diagnostic-log-blobs.v1"
        and config["repository"] == REPOSITORY, "one fixed transport schema and repository")
    need(pin_file(Path(__file__).resolve(strict=True), 65536) == config["controller"],
        "complete frozen original-log transport controller")
    source = config["source"]
    need(source == {"run_id": 49418759034, "attempt": 1, "job_id": 152113279043,
        "head_sha": "29384453c91365a9bc24896e9ce2f0caa3e99c28",
        "branch": "codex/hia-native-20261210-closure",
        "workflow": ".github/workflows/transpose2026-original-diagnostics.yml",
        "conclusion": "success", "original_config": {"bytes": 3204,
            "sha256": "5491afb640c9b57dedbe65729da0a897affbf91e47ced126c45c27a559fe94a7"}},
        "only the already successful original diagnostic run")
    need(config["allowed_api"] == {"GET": ["/actions/runs/49418759034",
        "/actions/runs/49418759034/attempts/1/jobs", "/actions/jobs/152113279043/logs",
        "/git/blobs/<locally-computed-complete-sha1>"], "POST": ["/git/blobs"],
        "all_ref_and_workflow_mutations": False}, "fixed API method and path scope")
    need(config["limits"] == {"memory_bytes": 536870912, "CPU_seconds": 300,
        "wall_seconds": 1200, "max_original_log_bytes": MAX_LOG,
        "max_recovered_role_bytes": MAX_ROLE_TOTAL, "max_blob_bytes": BLOB_CHUNK},
        "fixed resource and extent limits")
    need(pin_file(args.original_config, MAX_METADATA) == source["original_config"],
        "whole original3204-byte diagnostic config unchanged")
    original_config = parse(args.original_config.read_bytes())
    need(original_config["original"]["run_id"] == 49397953010
        and original_config["artifact"] == {"id": 16818827068,
            "name": "transpose2026-49397953010-1", "bytes": 1220869773,
            "sha256": "58e0ca4d0e5be329228cc2b6de4ca13a942c17d8da3608f63f27c01fecac38c6"},
        "fixed original failed product artifact without redownload")
    context = {key: os.environ.get(key) for key in
        ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB")}
    need(context["GITHUB_REPOSITORY"] == REPOSITORY, "same repository only")
    args.output.mkdir(mode=0o700)
    disk = os.statvfs(args.output)
    need(disk.f_bavail * disk.f_frsize >= MAX_LOG + MAX_ROLE_TOTAL + 536870912,
        "actual disk reserve for bounded original log and recovered roles")
    token = os.environ.pop("GH_TOKEN", "")
    need(bool(token), "normal Actions token exists")
    auth = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-original-log-blob-transport"}
    emit({"kind": "start", "schema": config["schema"], "context": context, "config": cpin,
        "source": source, "SOURCE": False, "cold": False, "native": False,
        "Torch": False, "product_rerun": False, "ref_writes": False})
    STAGE = "source_completed_diagnostic_run"
    run_raw, run = api_json("/actions/runs/49418759034", auth)
    need(run["id"] == source["run_id"] and run["run_attempt"] == 1 and run["head_sha"] == source["head_sha"]
        and run["head_branch"] == source["branch"] and run["path"] == source["workflow"]
        and run["event"] == "push" and run["status"] == "completed" and run["conclusion"] == "success",
        "complete original diagnostic terminal run")
    jobs_raw, jobs = api_json("/actions/runs/49418759034/attempts/1/jobs", auth)
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "one exact original diagnostic job")
    job = jobs["jobs"][0]
    need(job["id"] == source["job_id"] and job["run_id"] == source["run_id"]
        and job["head_sha"] == source["head_sha"] and job["status"] == "completed"
        and job["conclusion"] == "success", "original diagnostic successful terminal job")
    stages = [item for item in job["steps"] if item["number"] == 3]
    need(len(stages) == 1 and stages[0]["name"] == "Verify the complete original ZIP and TAR and emit exact selected bytes"
        and stages[0]["status"] == "completed" and stages[0]["conclusion"] == "success",
        "original complete artifact selection succeeded")
    run_path = args.output / "source-diagnostic-run.json"
    jobs_path = args.output / "source-diagnostic-jobs.json"
    save(run_path, run_raw)
    save(jobs_path, jobs_raw)
    STAGE = "download_same_complete_diagnostic_log"
    log_path = args.output / "source-diagnostic-job.log"
    downloaded = download_original_log(source["job_id"], auth, log_path)
    STAGE = "verify_all_original_protocol_parts_and_roles"
    protocol, roles = recover_roles(log_path, args.output, original_config, source)
    origin = verify_recovered_origin(protocol, roles, original_config)
    emit({"kind": "source_verified", "source": source, "download": downloaded,
        "protocol_frames": protocol["frames"], "original_start": protocol["start"],
        "original_manifest": protocol["manifest"], "original_complete": protocol["complete"],
        "origin": origin, "new_product_execution": False})
    publication = {"source-diagnostic-job.log": log_path, "source-diagnostic-run.json": run_path,
        "source-diagnostic-jobs.json": jobs_path, **roles}
    STAGE = "publish_complete_immutable_UTF8_blobs_and_full_readback"
    manifest = {}
    for role, path in publication.items():
        manifest[role] = publish_utf8_file(role, path, auth)
    del auth, token
    result = {"schema": config["schema"], "status": "PASS_ORIGINAL_DIAGNOSTIC_LOG_AND_ROLES_IMMUTABLE_BLOBS",
        "context": context, "source": source, "download": downloaded, "origin": origin,
        "original_protocol_frames": protocol["frames"], "original_complete": protocol["complete"],
        "files": manifest, "total_files": len(manifest),
        "total_chunks": sum(len(x["chunks"]) for x in manifest.values()),
        "total_bytes": sum(x["bytes"] for x in manifest.values()),
        "SOURCE": False, "cold": False, "native": False, "Torch": False,
        "product_rerun": False, "ref_writes": False, "original_artifact_downloaded_again": False}
    save_json(args.output / "result.json", result)
    emit({"kind": "complete", **result})
    signal.alarm(0)
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except BaseException as error:
        detail = str(error) if isinstance(error, (InvariantError, TimeoutError)) else type(error).__name__
        emit({"kind": "failure", "stage": STAGE, "type": type(error).__name__, "message": detail,
            "http_status": error.code if isinstance(error, urllib.error.HTTPError) else None,
            "pending_immutable_blob": PENDING_BLOB, "source_frames": traceback.format_tb(error.__traceback__),
            "product_rerun": False, "ref_writes": False})
        raise SystemExit(1)
