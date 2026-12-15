#!/usr/bin/env python3
"""Read the frozen original35 artifact and recover all five public-SGD schedules without product execution."""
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
PREFIX = "HT_PUBLIC_SGD283_ORIGINAL_V1 "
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
    need(path in {"/actions/runs/49446551338",
        "/actions/runs/49446551338/attempts/1/jobs",
        "/actions/artifacts/16836126791"}, "only three fixed metadata GET paths")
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

def select_original_sgd(database, config):
    root = "runner-temp/successor2044-original35-ci/qualification/original35/"
    expected_cases = [["cross-frame-SGD-momentum",64,"3bfb5ff66d2f49db"],["cross-frame-SGD-dampening",64,"0b07de1ef0483fd8"],["cross-frame-SGD-nesterov",64,"9db4bbf696c1fb0c"],["cross-frame-SGD-momentum-weight-decay",64,"39e17e8c832943dd"],["owned-v2-300-prefix-SGD-across-capacity-growth",32,"a2c81161f3c3fa43"]]
    need(config["selected_root"] == root and config["cases"] == expected_cases,
        "exact original five cases: four64 plus one32 steps")
    source_paths = ["workspace/tests/owned_tensor_oracle/pytorch_owned_tensor_oracle.py","workspace/tests/pytorch_session_oracle.py","workspace/tests/tensor_object_oracle/bridge.py","workspace/tests/tensor_object_oracle/lifecycle.py","workspace/tests/tensor_object_oracle/pytorch_tensor_objects_oracle.py","workspace/tests/tensor_to_frozen35_accounting/check_frozen35_accounted.py","workspace/tests/tensor_to_frozen35_accounting/legacy_owner_rules.py","workspace/tests/tensor_to_frozen35_accounting/owner672_fixed35.py","workspace/tests/tensor_to_frozen35_accounting/owner672_general.py","workspace/tests/tensor_to_frozen35_accounting/owner_accounting_to.py","workspace/tests/tensor_to_frozen35_accounting/run_frozen35_accounted.py"]
    need(sorted(config["selected_sources"]) == source_paths, "all eleven fixed original source roles")
    subtrees = ["wire/3bfb5ff66d2f49db/","observer/owners/3bfb5ff66d2f49db/","wire/0b07de1ef0483fd8/","observer/owners/0b07de1ef0483fd8/","wire/9db4bbf696c1fb0c/","observer/owners/9db4bbf696c1fb0c/","wire/39e17e8c832943dd/","observer/owners/39e17e8c832943dd/","wire/a2c81161f3c3fa43/","observer/owners/a2c81161f3c3fa43/"]
    process_trees = ["native_and_live_reference-execution/", "strict_report-execution/", "copied_controls-execution/"]
    required = {root + name for name in (
        "original-report.json", "report.json", "identity-adapter.json", "observer-report.json",
        "observer-report.before-build-binding.json", "native-stage.json", "strict-stage.json", "controls-stage.json")}
    for case, steps, key in expected_cases:
        required.update((root + "wire/" + key + "/requests.frames.bin",
            root + "wire/" + key + "/responses.frames.bin",
            root + "observer/owners/" + key + "/events.json",
            root + "observer/owners/" + key + "/snapshots.jsonl.gz"))
    for tree in process_trees:
        required.update(root + tree + name for name in ("runner.json", "runner.stdout", "runner.stderr"))
    required.update(source_paths)
    selected, directories = [], set()
    total = 0
    for encoded, in database.execute("SELECT record FROM members ORDER BY seq"):
        row = parse(encoded)
        path = row["path"]
        keep = path in source_paths
        if path == root[:-1]:
            need(row["kind"] == "directory", "original complete group directory")
            directories.add(path)
        if path.startswith(root):
            relative = path[len(root):]
            keep = ("/" not in relative or
                (relative.startswith("observer/") and not relative.startswith("observer/owners/")) or
                any(relative.startswith(prefix) for prefix in subtrees + process_trees))
            if any(path == root + prefix[:-1] for prefix in subtrees + process_trees):
                need(row["kind"] == "directory", "exact complete selected record subtree")
                directories.add(path)
        if not keep:
            continue
        need(row["kind"] in ("file", "directory"), "selected original evidence is never a symlink")
        if row["kind"] == "file":
            selected.append(path)
            total += row["size"]
            need(len(selected) <= 480 and total <= 167772160,
                "complete five-case population and selected160MiB bound before any write")
            if path in config["selected_sources"]:
                expected = config["selected_sources"][path]
                need({"bytes":row["size"], "sha256":row["sha256"]} ==
                    {key:expected[key] for key in ("bytes","sha256")},
                    "exact complete original source bytes in the artifact")
            if path == root + "original-report.json":
                need(row["sha256"] == "9d7da8cca70a2e70dcc59030283a5a8424a90270afb044f0f803f0e7a291a843",
                    "whole original35 report identity printed in the actual original log")
    wanted_directories = {root[:-1]} | {root + item[:-1] for item in subtrees + process_trees}
    need(directories == wanted_directories and required <= set(selected),
        "complete original reports, all5 full wire/Owner directories and original process streams")
    need(len(selected) == len(set(selected)), "unique complete fixed selection")
    return selected


def main():
    global STAGE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--carrier", type=Path, required=True)
    parser.add_argument("--verifier", type=Path, required=True)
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
        "carrier", "verifier", "selected_root", "cases", "selected_sources", "original_observation_boundary"}, "exact configuration fields")
    need(config["schema"] == "heptatorch.public-sgd283.original-records-transport.v1"
        and config["repository"] == REPOSITORY, "fixed transport schema and repository")
    need(pin_file(Path(__file__).resolve(strict=True), 65536) == config["controller"],
        "complete frozen transport controller")
    need(pin_file(args.verifier, 32768) == config["verifier"], "complete post-recovery verifier source; not executed by transport")
    original = config["original"]
    need(set(original) == {"run_id", "attempt", "head_sha", "branch", "workflow", "job_id", "conclusion"}, "exact original run fields")
    need(original["run_id"] == 49446551338 and original["attempt"] == 1
        and original["head_sha"] == "37d39e664fb73b8ab11c67fd5552e08eb76a45e4"
        and original["branch"] == "codex/hia-native-20261210-closure"
        and original["workflow"] == ".github/workflows/successor2044-original35.yml"
        and original["job_id"] == 152209093233 and original["conclusion"] == "success",
        "only the original completed current35 run with its283 OPEN state differences")
    artifact = config["artifact"]
    need(set(artifact) == {"id", "name", "bytes", "sha256"} and type(artifact["id"]) is int
        and artifact["id"] > 0 and type(artifact["bytes"]) is int and artifact["bytes"] > 0,
        "actual frozen original artifact identity is required")
    need(artifact == {"id": 16836126791,
        "name": "successor2044-original35-49446551338-1", "bytes": 741792595,
        "sha256": "da4d5bdb8d988d8fcd5a7588bc4d2e4a6324fb1fd831930e87bd8a10c9a74896"},
        "only the complete original current35 artifact")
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
        and job["conclusion"] == original["conclusion"], "exact original completed job")
    steps = [item for item in job["steps"] if item["number"] == 8]
    need(len(steps) == 1 and steps[0]["name"] == "Run all original35 cases and full actual Owner and transport predicates"
        and steps[0]["status"] == "completed" and steps[0]["conclusion"] == "success",
        "original current35 execution remains historical and its283 gap stays OPEN")
    save(args.output / "original-jobs.json", jobs_raw)
    STAGE = "original_artifact_metadata"
    metadata_raw, actual = api_json("/actions/artifacts/" + str(artifact["id"]), auth)
    need(actual["id"] == artifact["id"] and actual["name"] == artifact["name"]
        and actual["size_in_bytes"] == artifact["bytes"] and actual["digest"] == "sha256:" + artifact["sha256"]
        and actual["expired"] is False, "exact original artifact metadata")
    origin = actual["workflow_run"]
    need(origin["id"] == original["run_id"] and origin["head_sha"] == original["head_sha"]
        and origin["head_branch"] == original["branch"], "original artifact belongs to the exact original run")
    save(args.output / "original-artifact.json", metadata_raw)
    STAGE = "download_complete_original_zip"
    zip_path = args.output / "original-artifact.zip"
    download_proof = download(artifact["id"], auth, zip_path, wanted)
    del auth, token
    STAGE = "verify_complete_original_zip_and_manifest"
    reader = load_parser(args.reader, config["reader"])
    metadata = reader.inspect(zip_path, args.output / "metadata", wanted, "metadata", [])
    need(metadata["headers"]["archive"]["sha256"] == "7019ec129c19a2860a2a64b10577532dd832b7c4b92f739ed166f32f3cc943a5"
        and metadata["population"]["members"] == 39074 and metadata["headers"]["missing_inputs"] == [],
        "actual original whole inner TAR and complete39074-member manifest")
    database = sqlite3.connect(args.output / "metadata/members.sqlite")
    try:
        database.execute("PRAGMA cache_size=-8192")
        selected = select_original_sgd(database, config)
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
    roles["recovery-verifier.py"] = args.verifier
    roles["recovery-config.json"] = args.config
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
