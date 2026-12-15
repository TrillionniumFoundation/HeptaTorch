#!/usr/bin/env python3
"""Read one frozen failed CI artifact, verify its complete ZIP/TAR, and emit selected original evidence."""
import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import resource
import signal
import sqlite3
import stat
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
API = "https://api.github.com/repos/" + REPOSITORY
PREFIX = "HT_F64_ORIGINAL_DIAGNOSTIC_V1 "
CHUNK = 262144
LOG_CHUNK = 8192
MAX_METADATA = 131072
STAGE = "startup"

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
    need(path in {"/actions/runs/49486911778",
        "/actions/runs/49486911778/attempts/1/jobs",
        "/actions/artifacts/16856214237"}, "only three fixed metadata GET paths")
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

def download(artifact_id, auth, output, wanted):
    response, location = open_get(API + "/actions/artifacts/" + str(artifact_id) + "/zip", auth, True)
    hosts = []
    while location is not None:
        need(len(hosts) < 3, "bounded explicit redirect chain")
        hosts.append(approved_location(location))
        response, location = open_get(location, {"User-Agent": "HeptaTorch-original-transpose-diagnostics"}, True)
    need(response is not None, "original archive body is available")
    with response:
        declared = response.headers.get("Content-Length")
        if declared is not None:
            need(declared.isdecimal() and int(declared) == wanted["bytes"], "exact original ZIP declared length")
        digest = hashlib.sha256()
        total = 0
        with exclusive(output) as destination:
            while True:
                block = response.read(min(CHUNK, wanted["bytes"] - total + 1))
                if not block:
                    break
                need(total + len(block) <= wanted["bytes"], "ZIP limit before disk write")
                destination.write(block)
                digest.update(block)
                total += len(block)
            os.fsync(destination.fileno())
    need({"bytes": total, "sha256": digest.hexdigest()} == wanted, "complete original ZIP size and SHA256")
    return {"redirect_hosts": hosts, "authorization_forwarded_to_download_host": False}

def timeout(_signal, _frame):
    raise TimeoutError("fixed 1200-second diagnostic transport bound")

def load_parser(path, expected):
    need(pin_file(path, 65536) == expected, "complete unchanged bounded ZIP/PAX reader")
    spec = importlib.util.spec_from_file_location("frozen_original_zip_pax_reader", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def emit_file(role, path, expected):
    before = identity(path.lstat())
    total = 0
    index = 0
    digest = hashlib.sha256()
    with path.open("rb", buffering=0) as stream:
        need(identity(os.fstat(stream.fileno())) == before, "stable transport role before emission")
        while True:
            block = stream.read(LOG_CHUNK)
            if not block:
                break
            digest.update(block)
            emit({"kind": "part", "role": role, "index": index, "offset": total,
                "bytes": len(block), "sha256": hashlib.sha256(block).hexdigest(),
                "base64": base64.b64encode(block).decode("ascii")})
            total += len(block)
            index += 1
        need(identity(os.fstat(stream.fileno())) == before, "stable transport role after emission")
    need(identity(path.lstat()) == before and {"bytes": total, "sha256": digest.hexdigest()} == expected,
        "complete unchanged role emitted")
    return index

def load_carrier(path, expected):
    need(pin_file(path, 65536) == expected, "complete frozen evidence carrier")
    spec = importlib.util.spec_from_file_location("frozen_f64_evidence_carrier", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def select_original_packet(database, config):
    prefix = "runner-temp/f64-view2077-original1124-ci/native/packet-controls/"
    report = "runner-temp/f64-view2077-original1124-ci/native/report.json"
    required = [prefix + item for item in (
        "raw/requests.frames.bin", "raw/responses.frames.bin", "raw/transport.json",
        "owners.json", "maps.json", "finish.json", "observation.json")]
    need(config["selected_prefix"] == prefix and config["selected_paths"] == [report] + required,
        "fixed full packet-controls subtree and original native report")
    selected = []
    total = 0
    root_seen = False
    for encoded, in database.execute("SELECT record FROM members ORDER BY seq"):
        row = parse(encoded)
        path = row["path"]
        if path == prefix[:-1]:
            need(row["kind"] == "directory", "original packet-controls root directory")
            root_seen = True
        if path == report or path.startswith(prefix):
            need(row["kind"] in ("file", "directory"), "no link substitution in selected packet evidence")
            if row["kind"] == "file":
                selected.append(path)
                total += row["size"]
                need(len(selected) <= 256 and total <= 67108864,
                    "packet subtree population and complete body byte limits")
                if path == report:
                    need({"bytes": row["size"], "sha256": row["sha256"]} ==
                        {"bytes": 5353762, "sha256": "2d1eab3b4b9f69ab955355d1e3c30c39d5138007aa6f1bddf11a4410fa637a0b"},
                        "same complete native report already recovered from the compact artifact")
    need(root_seen and all(path in selected for path in [report] + required),
        "all original requests, responses, Owner index, maps, EOF and failure observation exist")
    need(len(selected) == len(set(selected)), "unique complete packet selection")
    return selected


def main():
    global STAGE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--carrier", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CPU, (900, 900))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(1200)
    need(sys.platform == "linux" and platform.python_implementation() == "CPython"
        and sys.version_info[:2] == (3, 12), "independent fixed Linux CPython3.12 transport")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.flags.optimize == 0, "isolated assertions-enabled transport")
    cpin = pin_file(args.config, 131072)
    need(cpin["sha256"] == args.config_sha256, "frozen complete diagnostic config")
    config = parse(args.config.read_bytes())
    need(set(config) == {"schema", "repository", "original", "artifact", "reader", "controller",
        "carrier", "selected_prefix", "selected_paths", "original_observation_boundary"}, "exact configuration fields")
    need(config["schema"] == "heptatorch.f64.original-failure-diagnostics.v1"
        and config["repository"] == REPOSITORY, "fixed transport schema and repository")
    need(pin_file(Path(__file__).resolve(strict=True), 65536) == config["controller"],
        "complete frozen transport controller")
    original = config["original"]
    need(set(original) == {"run_id", "attempt", "head_sha", "branch", "workflow", "job_id", "conclusion"}, "exact original run fields")
    need(original["run_id"] == 49486911778 and original["attempt"] == 1
        and original["head_sha"] == "015ec39204ee4882778745b58077711e5be5c94a"
        and original["branch"] == "codex/hia-native-20261210-closure"
        and original["workflow"] == ".github/workflows/f64-view2077-original1124.yml"
        and original["job_id"] == 152343781186 and original["conclusion"] == "failure",
        "only the original failed F64 run")
    artifact = config["artifact"]
    need(set(artifact) == {"id", "name", "bytes", "sha256"} and type(artifact["id"]) is int
        and artifact["id"] > 0 and type(artifact["bytes"]) is int and artifact["bytes"] > 0,
        "actual frozen original artifact identity is required")
    need(artifact == {"id": 16856214237,
        "name": "f64-view2077-original1124-49486911778-1", "bytes": 788981579,
        "sha256": "4a3f33538b10b4c32cd503a479a884df8a26c36bb8d97137c3e460c37f225455"},
        "only the complete original F64 artifact")
    wanted = {"bytes": artifact["bytes"], "sha256": artifact["sha256"]}
    context = {key: os.environ.get(key) for key in
        ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB")}
    need(context["GITHUB_REPOSITORY"] == REPOSITORY, "same repository read-only scope")
    args.output.mkdir(mode=0o700)
    disk = os.statvfs(args.output)
    need(disk.f_bavail * disk.f_frsize >= wanted["bytes"] + 805306368, "actual free disk for ZIP and bounded diagnostic metadata")
    token = os.environ.pop("GH_TOKEN", "")
    need(bool(token), "read-only Actions token exists")
    auth = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-original-transpose-diagnostics"}
    emit({"kind": "start", "schema": config["schema"], "context": context, "config": cpin,
        "original": original, "artifact": artifact, "SOURCE": False, "cold": False,
        "native": False, "Torch": False, "product_rerun": False})
    STAGE = "original_run_metadata"
    run_raw, run = api_json("/actions/runs/" + str(original["run_id"]), auth)
    need(run["id"] == original["run_id"] and run["run_attempt"] == original["attempt"]
        and run["head_sha"] == original["head_sha"] and run["head_branch"] == original["branch"]
        and run["path"] == original["workflow"] and run["event"] == "push"
        and run["status"] == "completed" and run["conclusion"] == original["conclusion"],
        "complete fixed original terminal run")
    save(args.output / "original-run.json", run_raw)
    STAGE = "original_job_metadata"
    jobs_raw, jobs = api_json("/actions/runs/" + str(original["run_id"]) + "/attempts/1/jobs", auth)
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "one exact original job")
    job = jobs["jobs"][0]
    need(job["id"] == original["job_id"] and job["run_id"] == original["run_id"]
        and job["head_sha"] == original["head_sha"] and job["status"] == "completed"
        and job["conclusion"] == original["conclusion"], "exact original failed job")
    steps = [item for item in job["steps"] if item["number"] == 11]
    need(len(steps) == 1 and steps[0]["name"] == "Original independent1124 F64 reference and all1175 native sessions"
        and steps[0]["status"] == "completed" and steps[0]["conclusion"] == "failure",
        "original F64 native failure retained")
    save(args.output / "original-jobs.json", jobs_raw)
    STAGE = "original_artifact_metadata"
    metadata_raw, actual = api_json("/actions/artifacts/" + str(artifact["id"]), auth)
    need(actual["id"] == artifact["id"] and actual["name"] == artifact["name"]
        and actual["size_in_bytes"] == artifact["bytes"] and actual["digest"] == "sha256:" + artifact["sha256"]
        and actual["expired"] is False, "exact original artifact metadata")
    origin = actual["workflow_run"]
    need(origin["id"] == original["run_id"] and origin["head_sha"] == original["head_sha"]
        and origin["head_branch"] == original["branch"], "original artifact belongs to original failed run")
    save(args.output / "original-artifact.json", metadata_raw)
    STAGE = "download_complete_original_zip"
    zip_path = args.output / "original-artifact.zip"
    download_proof = download(artifact["id"], auth, zip_path, wanted)
    del auth, token
    STAGE = "verify_complete_original_zip_and_manifest"
    reader = load_parser(args.reader, config["reader"])
    metadata = reader.inspect(zip_path, args.output / "metadata", wanted, "metadata", [])
    database = sqlite3.connect(args.output / "metadata/members.sqlite")
    try:
        database.execute("PRAGMA cache_size=-8192")
        selected = select_original_packet(database, config)
        selection = list(selected)
        missing = []
        STAGE = "verify_full_inner_tar_and_select_original_bodies"
        scan_dir = args.output / "scan"
        scan_dir.mkdir(mode=0o700)
        inner = metadata["headers"]["archive"]
        with zipfile.ZipFile(zip_path, "r") as archive:
            with archive.open("native-evidence.tar", "r") as stream:
                scan = reader.scan_tar(stream, inner["size"], inner["sha256"], database, scan_dir, selected)
    finally:
        database.close()
    result = {"schema": config["schema"], "status": "PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT",
        "original": original, "artifact": artifact, "download": download_proof,
        "metadata": metadata, "full_tar": scan, "requested_paths": selection,
        "absent_selected_paths": missing, "raw_bytes_transformed": False,
        "SOURCE": False, "cold": False, "native": False, "Torch": False, "product_rerun": False}
    save_json(args.output / "diagnostic-result.json", result)
    roles = {name: args.output / name for name in
        ("original-run.json", "original-jobs.json", "original-artifact.json", "diagnostic-result.json")}
    for item in scan["selection"]:
        roles[item["path"]] = scan_dir / item["body_file"]
    roles["original-manifest.json"] = args.output / "metadata/manifest.json"
    roles["original-SHA256SUMS"] = args.output / "metadata/SHA256SUMS"
    carrier = load_carrier(args.carrier, config["carrier"])
    STAGE = "encode_complete_original_roles"
    carrier_path = args.output / "original-selected.stream.xz"
    packed = carrier.encode_roles(roles, carrier_path)
    STAGE = "independent_complete_carrier_readback"
    replayed = carrier.decode_roles(carrier_path, packed["compressed"])
    need([{key: row[key] for key in ("role", "bytes", "sha256")} for row in replayed["roles"]]
        == packed["roles"] and replayed["uncompressed_bytes"] == packed["uncompressed_bytes"],
        "all original roles independently decoded with complete EOF")
    packed["original"] = original
    packed["artifact"] = artifact
    packed["full_tar"] = {"bytes": scan["tar_bytes"], "sha256": scan["tar_sha256"]}
    packed["original_manifest"] = metadata["manifest"]
    packed["product_execution"] = False
    save_json(args.output / "carrier-manifest.json", packed)
    logged = packed["compressed"]["bytes"] <= 8388608
    if logged:
        role = "original-selected.stream.xz"
        manifest = {role: dict(packed["compressed"],
            parts=(packed["compressed"]["bytes"] + LOG_CHUNK - 1) // LOG_CHUNK)}
        emit({"kind": "manifest", "roles": manifest, "original_roles": packed["roles"],
            "original_manifest": metadata["manifest"], "full_tar": packed["full_tar"],
            "uncompressed_bytes": packed["uncompressed_bytes"]})
        STAGE = "emit_complete_lossless_original_carrier"
        count = emit_file(role, carrier_path, packed["compressed"])
        need(count == manifest[role]["parts"], "whole compact carrier emitted")
        emit({"kind": "complete", "status": result["status"], "roles": manifest,
            "parts": {role: count}, "original_run_id": original["run_id"],
            "artifact_id": artifact["id"], "original_roles": packed["roles"],
            "SOURCE": False, "cold": False, "native": False, "Torch": False,
            "product_rerun": False})
    else:
        emit({"kind": "carrier-artifact-only", "status": result["status"],
            "carrier": packed["compressed"], "original_roles": packed["roles"],
            "reason": "complete carrier exceeds explicit 8MiB log bound",
            "required_complete_artifact": True, "product_rerun": False})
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
            "source_frames": traceback.format_tb(error.__traceback__), "product_rerun": False})
        raise SystemExit(1)
