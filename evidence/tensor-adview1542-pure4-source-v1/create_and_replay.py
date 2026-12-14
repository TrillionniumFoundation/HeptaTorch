#!/usr/bin/env python3
"""Create the fixed independent pure package and replay the original16970 capture only."""
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path

B = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q = B / "HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_pure4_v1"
OUT = B / "tensor-rankn-adview1542-native4-pure-replay-v1"
AUTHORITY = B / "continuation-inputs/nativeops-adview1542-native16970-authority-for-pure4-v1.json"
PYTHON = B / "native-activation-oracle-v1/python-base/bin/python3.12"
PAYLOAD_BYTES = 231322
PAYLOAD_SHA256 = "17377fb90f4e2272bb93cbdf50e01b0330c0e6dd9d3afebfaf37d759be0c773f"
CONTRACT_SHA256 = "b612820bb4f171a8953d4aff2b17b2e4f401fee1f01cb9fc7a154d2ffaecc41b"
PYTHON_BYTES = 31062600
PYTHON_SHA256 = "4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mode,
            info.st_nlink, info.st_mtime_ns, info.st_ctime_ns)

def read(path, size, digest, mode):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "ordinary exact physical path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
         stat.S_IMODE(before.st_mode) == mode and before.st_size == size,
         "complete fixed ordinary single-link input")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(identity(os.fstat(stream.fileno())) == identity(before), "path/open identity")
        raw = stream.read(size + 1)
        need(identity(os.fstat(stream.fileno())) == identity(before), "stable whole descriptor read")
    need(identity(path.lstat()) == identity(before) and len(raw) == size and sha(raw) == digest,
         "complete bytes/SHA and physical stability")
    return raw

def put(path, raw, mode):
    need(path.parent.resolve(strict=True) == path.parent, "ordinary new output parent")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
    need(read(path, len(raw), sha(raw), mode) == raw, "whole create-only output byte verification")

def execution_guard(event,args):
    denied=("subprocess.","socket.","ctypes.","os.exec","os.spawn","os.posix_spawn")
    if event in("os.fork","os.forkpty","os.system")or event.startswith(denied):
        raise AssertionError("pure replay forbids process/network/foreign execution: "+event)
    if event=="import"and str(args[0]).split(".")[0]=="torch":
        raise AssertionError("pure replay never imports Torch")
    if event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):
        p=os.fsdecode(args[0]);need(not(p=="/proc"or p.startswith("/proc/")),"pure replay never reads process memory")


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and
         not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "original isolated Python3.12 with all assertions")
    need(Path(sys.executable).absolute() == PYTHON, "original exact executable path")
    python = read(PYTHON, PYTHON_BYTES, PYTHON_SHA256, 0o755)
    raw = sys.stdin.buffer.read(PAYLOAD_BYTES + 1)
    need(len(raw) == PAYLOAD_BYTES and sha(raw) == PAYLOAD_SHA256, "entire immutable inline payload")
    payload = json.loads(raw)
    need(set(payload) == {"schema", "package", "output", "source_contract_sha256",
                          "files", "external_native_authority"} and
         payload["schema"] == "heptatorch.adview1542.native16970.pure4-create-only-payload.v1" and
         payload["package"] == str(Q) and payload["output"] == str(OUT) and
         payload["source_contract_sha256"] == CONTRACT_SHA256,
         "only the frozen independent pure namespace and original capture")
    need(not os.path.lexists(Q) and not os.path.lexists(OUT) and not os.path.lexists(AUTHORITY),
         "new package, output and external authority must all be absent")
    for parent in (Q.parent, OUT.parent, AUTHORITY.parent):
        need(parent.resolve(strict=True) == parent and parent.is_dir(), "existing ordinary fixed parent")
    source = payload["files"]
    need(type(source) is dict and len(source) == 13 and
         "source-contract.json" in source and "read_record.py" in source,
         "all13 complete independent source files")
    texts = {}
    for name, row in source.items():
        relative = Path(name)
        need(type(name) is str and not relative.is_absolute() and
             relative.as_posix() == name and relative.parts and
             all(part not in ("", ".", "..") for part in relative.parts) and
             set(row) == {"text", "bytes", "sha256", "git_blob_sha1", "mode"} and
             type(row["text"]) is str and row["mode"] == 0o644,
             "exact ordinary source member schema")
        body = row["text"].encode()
        need(len(body) == row["bytes"] and sha(body) == row["sha256"] and
             hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest() ==
             row["git_blob_sha1"], "entire source text/extent/SHA/Git identity")
        texts[name] = body
    need(sha(texts["source-contract.json"]) == CONTRACT_SHA256, "complete frozen pure contract")
    contract = json.loads(texts["source-contract.json"])
    need(contract["local_files"] == {
        name: {key: row[key] for key in ("bytes", "sha256", "mode")}
        for name, row in source.items() if name != "source-contract.json"},
        "complete12 local endpoints and no recursive contract pin")
    authority = payload["external_native_authority"]
    need(set(authority) == {"path", "bytes", "sha256", "mode", "text", "git_blob_sha1"} and
         {key: authority[key] for key in ("path", "bytes", "sha256", "mode")} ==
         contract["native_authority"] and authority["path"] == str(AUTHORITY) and
         authority["mode"] == 0o600 and authority["bytes"] == 47170 and
         authority["sha256"] == "825a1ac7c1c6e8f807450449184e51eb3eea15b365e2a6516944925b352de2f8",
         "one complete original native16970 authority")
    authority_raw = authority["text"].encode()
    need(len(authority_raw) == authority["bytes"] and sha(authority_raw) == authority["sha256"] and
         hashlib.sha1(b"blob " + str(len(authority_raw)).encode() + b"\0" + authority_raw).hexdigest() ==
         authority["git_blob_sha1"], "full original authority bytes and Git")
    original = json.loads(authority_raw)
    need(original["job_id"] == contract["native_job_id"] == "1a2730e7c66-10ced-16970" and
         original["request"] == contract["native_request"], "actual original native request")
    for name in ("report.json", "records.json"):
        frozen = contract["native_files"][name]
        read(Path(contract["native_record_directory"]) / name,
             frozen["bytes"], frozen["sha256"], frozen["mode"])
    need({str(Path(name).parent) for name in source} == {".", "origin"},
         "only the explicit source root and original-source subdirectory")
    Q.mkdir(mode=0o755)
    (Q / "origin").mkdir(mode=0o755)
    for name in sorted(source):
        put(Q / name, texts[name], 0o644)
    put(AUTHORITY, authority_raw, 0o600)
    for name, row in source.items():
        need(read(Q / name, row["bytes"], row["sha256"], row["mode"]) == texts[name],
             "complete installed source bytes remain unchanged")
    need(read(AUTHORITY, authority["bytes"], authority["sha256"], authority["mode"]) == authority_raw and
         read(PYTHON, PYTHON_BYTES, PYTHON_SHA256, 0o755) == python,
         "original executable and actual external authority unchanged")
    sys.addaudithook(execution_guard)
    entry_path = Q / "read_record.py"
    module_name = "_adview1542_fixed_original_native16970_pure_entry"
    need(module_name not in sys.modules and "support" not in sys.modules, "fresh exact reader module")
    spec = importlib.util.spec_from_file_location(module_name, entry_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    old_argv = list(sys.argv)
    old_path = list(sys.path)
    try:
        exec(compile(texts["read_record.py"], str(entry_path), "exec",
                     dont_inherit=True, optimize=0), module.__dict__)
        sys.argv[:] = [str(entry_path), "--expected-contract-sha256", CONTRACT_SHA256,
                       "--output", str(OUT)]
        result = module.main()
    finally:
        sys.argv[:] = old_argv
        sys.path[:] = old_path
    need(result == 0, "complete independent pure reader returned success")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
