#!/usr/bin/env python3
"""Bind frozen Softmax native replay to the current checkout's complete inputs."""
import argparse, hashlib, json, stat, sys
from pathlib import Path, PurePosixPath

PROFILE = "tools/current_runtime/logsoftmax_lastdim_nan_f32"
MANIFEST_SHA256 = "9babe00ef607980306f02ec075c18ae0d908312fd3d3f320381c0859fd2c6d6f"
ENTRY_PINS = {
    "restore.py": "dbf4400d47d68de99e2eb47151070e6de000d040cfaaf0abdf8a90265450e5b1",
    "run_isolated.py": "ccf88156e7012ced6b1686a4ec9705941c8381156d0ba4ca15341ba35de82022",
}
SOURCE = "d2ec127b50b937c41c3f42617d68d1964d0dc80c18ba69ec0cdc936da72c2c85"

def need(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical regular input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(raw) == before.st_size,
         "complete stable input: " + str(path))
    return raw

def verify(repository):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python with -I -S -B")
    recovery = repository / PROFILE / "recovery"
    raw = read(recovery / "manifest.json")
    need(sha(raw) == MANIFEST_SHA256, "pinned complete frozen manifest")
    manifest = json.loads(raw)
    need(manifest["file_count"] == len(manifest["members"]) == 196, "complete archive population")
    for name, expected in ENTRY_PINS.items():
        need(sha(read(recovery / name)) == expected, "unchanged recovery entry: " + name)
    prefix = "workspace/HeptaTorch/"
    rows = [r for r in manifest["members"] if r["name"].startswith(prefix)]
    need(len(rows) == 146 and len({r["name"] for r in rows}) == 146, "all 146 distinct checkout inputs")
    checked = []
    for row in rows:
        name = row["name"][len(prefix):]
        relative = PurePosixPath(name)
        need(name and str(relative) == name and not relative.is_absolute()
             and all(p not in ("", ".", "..") for p in relative.parts)
             and "\\" not in name and "\x00" not in name, "canonical checkout-relative path")
        content = read(repository.joinpath(*relative.parts))
        need(len(content) == row["bytes"] and sha(content) == row["sha256"],
             "checkout differs from executed frozen profile: " + name)
        checked.append({"path": name, "bytes": len(content), "sha256": sha(content)})
    return {
        "status": "PASS_CHECKOUT_BOUND_TO_FROZEN_SOFTMAX_NATIVE_PROFILE",
        "source_sha256": SOURCE, "manifest_sha256": MANIFEST_SHA256,
        "checked_files": len(checked), "files": checked,
        "mode_scope": "restore checks archive modes; Git checkout modes are normalized",
        "native_execution_performed": False, "full_runtime_qualified": False,
        "full_pytorch_rewrite_complete": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.parent.is_dir() and not output.exists(), "new report in existing output directory")
    try:
        report = verify(repository)
    except Exception as error:
        with output.open("x") as stream:
            json.dump({"status": "FAIL_CHECKOUT_FROZEN_PROFILE_BINDING",
                       "exception_type": type(error).__name__, "error": str(error),
                       "native_execution_performed": False}, stream, sort_keys=True, indent=2)
            stream.write("\n")
        raise
    with output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "checked_files")},
                     sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
