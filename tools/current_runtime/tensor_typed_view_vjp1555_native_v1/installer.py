#!/usr/bin/env python3
"""Create-only complete SOURCE installer; no Tensor, Oracle or compiler process."""
import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath

PATHS = {
    "package": "/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_typed_view_vjp1555_native_v1",
    "repository": "/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch",
    "source_output": "/home/qq/heptatorch-work/20261210-96be4b2d/typed-vjp1555-fixed24-producer-source-v1",
    "native_output": "/home/qq/heptatorch-work/20261210-96be4b2d/typed-vjp1555-fixed24-native-v1",
    "payload": "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-fixed24-producer-complete-source-v1.json",
    "configuration": "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-fixed24-producer-source-config-v1.json",
    "source_intent": "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-fixed24-producer-source-intent-v1.json",
    "producer_SOURCE_authority": "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-fixed24-producer-source-authority-v1.json",
    "reference_binding": "/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nativeops-typed-vjp1555-fixed24-reference-binding-v1.json"
}

SOURCE_KEY = "nativeops-typed-vjp1555-fixed24-producer-source-v1"
PYTHON = dict(path="/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12",
    bytes=31062600, sha256="4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d", mode=0o755)

def need(value, message):
    if not value:
        raise ValueError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, ("duplicate JSON key", key))
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode()

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def metadata(info):
    return dict(device=info.st_dev, inode=info.st_ino, bytes=info.st_size,
        mode=stat.S_IMODE(info.st_mode), nlink=info.st_nlink, uid=info.st_uid,
        gid=info.st_gid, mtime_ns=info.st_mtime_ns, ctime_ns=info.st_ctime_ns)

def read(path, expected=None, *, maximum=16 << 20, body=True):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "fixed canonical input path")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 < before.st_size <= maximum, "bounded ordinary single-link fixed input")
        need(metadata(path.lstat()) == metadata(before), "opened input is its declared original inode")
        if expected is not None:
            need(before.st_size == expected["bytes"] and stat.S_IMODE(before.st_mode) == expected["mode"],
                 "complete original input size and mode")
        sha = hashlib.sha256()
        git = hashlib.sha1(b"blob "+str(before.st_size).encode()+b"\0")
        pieces = [] if body else None
        count = 0
        while count < before.st_size:
            part = os.read(descriptor, min(1 << 20, before.st_size-count))
            need(part, "no truncated input")
            sha.update(part); git.update(part); count += len(part)
            if body:
                pieces.append(part)
        need(count == before.st_size and os.read(descriptor, 1) == b""
             and metadata(before) == metadata(os.fstat(descriptor)) == metadata(path.lstat()),
             "whole stable input, exact EOF and all metadata")
    finally:
        os.close(descriptor)
    result = dict(path=str(path), sha256=sha.hexdigest(), git_blob_sha1=git.hexdigest(), **metadata(before))
    if expected is not None:
        need(all(result[key] == value for key, value in expected.items()), "every original input pin")
    return b"".join(pieces) if body else None, result

def relative(name):
    need(type(name) is str and name and "\\" not in name, "explicit relative package member")
    value = PurePosixPath(name)
    need(not value.is_absolute() and value.as_posix() == name
         and all(part not in ("", ".", "..") for part in value.parts), "safe exact package member")
    return name

def put(path, raw, mode):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(descriptor, "wb") as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    recovered, _ = read(path, dict(identity(raw), mode=mode))
    need(recovered == raw, "complete create-only installed bytes and mode")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--configuration", required=True)
    parser.add_argument("--expected-configuration-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "the original isolated Python3.12 SOURCE environment")
    need(args.configuration == PATHS["configuration"], "the single frozen configuration path")
    configuration_raw, configuration_record = read(args.configuration, maximum=1 << 20)
    need(configuration_record["mode"] == 0o600
         and configuration_record["sha256"] == args.expected_configuration_sha256,
         "whole independently fixed configuration")
    config = parse(configuration_raw)
    resources = dict(timeout_seconds=600, cpu_quota_percent=100,
                     memory_max_bytes=4*(1 << 30), env={}, Session_timeout_seconds=120)
    need(set(config) == {"schema", "status", "paths", "python", "payload", "contract",
                        "complete_files", "source_resources", "source_request_key"}
         and config["schema"] == "heptatorch.typed-vjp1555.producer-source-install-config.v1"
         and config["status"] == "FROZEN_SOURCE_ONLY_INSTALLATION"
         and config["paths"] == PATHS and config["python"] == PYTHON
         and config["source_resources"] == resources and config["source_request_key"] == SOURCE_KEY,
         "complete fixed SOURCE configuration and original resources")
    need(config["payload"]["path"] == PATHS["payload"] and config["payload"]["mode"] == 0o600,
         "one declared complete payload input")
    payload_raw, payload_record = read(PATHS["payload"], config["payload"])
    payload = parse(payload_raw)
    need(set(payload) == {"schema", "files"}
         and payload["schema"] == "heptatorch.typed-vjp1555.complete-producer-source-payload.v1"
         and type(payload["files"]) is dict and payload["files"],
         "one complete original source payload")
    bodies = {}
    for name, row in payload["files"].items():
        relative(name)
        need(set(row) == {"text", "bytes", "sha256", "git_blob_sha1", "mode"}
             and type(row["text"]) is str and row["mode"] == 0o600,
             "complete explicit source member text and mode")
        raw = row["text"].encode()
        need(identity(raw) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")},
             ("all complete original member identities", name))
        bodies[name] = raw
    need("source-contract.json" in bodies and "installer.py" in bodies and "bootstrap.py" in bodies,
         "complete installer and contract")
    contract_raw = bodies["source-contract.json"]
    contract = parse(contract_raw)
    need(dict(identity(contract_raw), mode=0o600) == config["contract"]
         and contract["schema"] == "heptatorch.typed-vjp1555.producer-source-contract.v1"
         and contract["paths"] == PATHS and contract["python"] == PYTHON
         and contract["source_resources"] == resources and contract["source_request_key"] == SOURCE_KEY,
         "whole package contract bound by this exact configuration")
    need(set(bodies) == set(contract["files"]) | {"source-contract.json"}
         and config["complete_files"] == len(bodies), "all and only the full package files")
    for name, pin in contract["files"].items():
        need(dict(identity(bodies[name]), mode=0o600) == pin,
             ("exact complete noncyclic package pin", name))
    intent_raw, intent_record = read(PATHS["source_intent"], maximum=1 << 20)
    need(intent_record["mode"] == 0o600, "original complete source-intent mode")
    intent = parse(intent_raw)
    request = dict(host="ai395", executable=PYTHON["path"],
        args=["-I", "-S", "-B", "-c", bodies["installer.py"].decode(),
              "--configuration", PATHS["configuration"],
              "--expected-configuration-sha256", identity(configuration_raw)["sha256"]],
        cwd=PATHS["repository"], env={}, idempotency_key=SOURCE_KEY, timeout_seconds=600,
        cpu_quota_percent=100, memory_max_bytes=4*(1 << 30))
    need(set(intent) == {"schema", "status", "launch_state", "request",
                        "request_canonical_sha256", "Session_timeout_seconds", "actual_native"}
         and intent["schema"] == "heptatorch.typed-vjp1555.producer-source-exact-intent.v1"
         and intent["status"] == "DRAFT_EXACT_SOURCE_REQUEST_REQUIRES_ROOT_APPROVAL"
         and intent["launch_state"] == "NOT_LAUNCHED" and intent["actual_native"] is None
         and intent["Session_timeout_seconds"] == 120 and intent["request"] == request
         and intent["request_canonical_sha256"] == hashlib.sha256(canonical(request)).hexdigest(),
         "whole original exact source request and unchanged inline installer")
    _, python_record = read(PYTHON["path"], PYTHON, maximum=32 << 20, body=False)
    preflight = {row["path"]: row for row in
                 (configuration_record, payload_record, intent_record, python_record)}
    for key in ("package", "source_output", "native_output", "producer_SOURCE_authority"):
        path = Path(PATHS[key])
        need(not path.exists() and not path.is_symlink(), ("fresh exact target", key))
        need(path.parent.is_dir() and path.parent.resolve(strict=True) == path.parent,
             ("existing canonical target parent", key))
    root = Path(PATHS["package"])
    root.mkdir(mode=0o700)
    os.chmod(root, 0o700, follow_symlinks=False)
    directories = set()
    for name in bodies:
        parent = PurePosixPath(name).parent
        while parent.as_posix() != ".":
            directories.add(parent.as_posix())
            parent = parent.parent
    for name in sorted(directories, key=lambda value: (len(PurePosixPath(value).parts), value)):
        path = root/name
        path.mkdir(mode=0o700)
        os.chmod(path, 0o700, follow_symlinks=False)
    for name in sorted(bodies):
        put(root/name, bodies[name], 0o600)
    bootstrap_raw = bodies["bootstrap.py"]
    namespace = dict(__name__="own1555_SOURCE_bootstrap", __file__=str(root/"bootstrap.py"))
    exec(compile(bootstrap_raw, str(root/"bootstrap.py"), "exec", dont_inherit=True, optimize=0), namespace)
    with namespace["opened"](root, config["contract"]["sha256"]) as context:
        import source_entry
        result = source_entry.run(context, configuration_raw)
        for path, old in preflight.items():
            need(context["inputs"].records[path] == old, "all original installation inputs unchanged")
        emitted = context["io"].encode(result, compact=True)
    need("torch" not in sys.modules, "SOURCE installer never imported Torch")
    sys.stdout.buffer.write(emitted)
    sys.stdout.buffer.flush()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
