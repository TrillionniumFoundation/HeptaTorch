#!/usr/bin/env python3
"""Restore the exact paired query-4 Python source modules without executing them."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def parse(raw):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            require(key not in obj, "duplicate JSON key")
            obj[key] = value
        return obj
    return json.loads(raw, object_pairs_hook=unique)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def no_links(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path")

def read(path, expected=None):
    path = Path(path)
    require(path.is_absolute(), "absolute file path required")
    no_links(path)
    with path.open("rb") as stream:
        first = os.fstat(stream.fileno())
        require(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "single-link regular file")
        physical = {key: str(getattr(first, key)) for key in PHYSICAL}
        raw = stream.read()
        require(physical == {key: str(getattr(os.fstat(stream.fileno()), key))
                             for key in PHYSICAL}, "file changed during read")
    no_links(path)
    require(physical == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL},
            "file replaced after read")
    if expected is not None:
        required = expected if isinstance(expected, str) else expected["sha256"]
        require(pin(raw)["sha256"] == required, "file SHA256 mismatch: " + str(path))
        if isinstance(expected, dict):
            require(len(raw) == expected["bytes"], "file length mismatch")
    return raw, {**pin(raw), "physical": physical}

def relative(text):
    p = PurePosixPath(text)
    require(isinstance(text, str) and text and not p.is_absolute()
            and ".." not in p.parts and "\\" not in text and str(p) == text,
            "canonical relative path required")
    return p

def main():
    require(not sys.flags.optimize, "optimized Python is unsupported")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--before", action="store_true")
    args = parser.parse_args()
    output = Path(os.path.abspath(args.output))
    home = Path(os.path.abspath(__file__)).parent
    require(args.output.is_absolute(), "absolute output required")
    no_links(output); no_links(home)
    require(output.parent.is_dir() and not output.exists(), "absent independent output required")
    require(output != home and home not in output.parents and output not in home.parents, "independent output")
    watched = {}
    def bind(path, expected=None):
        raw, state = read(path, expected)
        key = str(path)
        if key in watched: require(watched[key] == state, "accepted identity changed")
        watched[key] = state
        return raw
    index = parse(bind(home / "FRONTEND_INPUTS.json"))
    require(index["schema"] == "heptatorch.native-version-query4.frontend-inputs.r40.v1", "fixed frontend inputs")
    names = [row["path"] for row in index["files"]]
    require(len(names) == len(set(names)), "unique frontend closure")
    assets = {row["path"]: bind(home / relative(row["path"]), row) for row in index["files"]}
    contract = parse(assets["FRONTEND.json"])
    require(contract["schema"] == "heptatorch.native-version-query4.frontend.r40.v1", "fixed frontend contract")
    parts = contract["parts"]
    require(isinstance(parts, list) and parts and len(parts) == len(set(parts))
            and all(n.startswith("frontend13.part") and n.endswith(".b64") for n in parts), "ordered frontend carrier parts")
    require(set(names) == {"restore_frontend.py", "FRONTEND.json", "frontend-literals.json"} | set(parts),
            "complete frontend execution closure")
    raw = gzip.decompress(base64.b64decode(b"".join(assets[n].strip() for n in parts), validate=True))
    require(pin(raw) == contract["decoded"], "whole frontend carrier")
    frontend = parse(raw); edits = parse(assets["frontend-literals.json"])
    require(set(frontend) == {"before", "after"} and set(contract["modules"]) == {"before", "after"}, "two fixed frontend sides")
    require(len(edits) == 2 and {e["path"] for e in edits} == {"_tensor.py", "_native.py"}, "exact two changed modules")
    module_names = {"__init__.py", "_functional.py", "_functional_binary.py", "_functional_complex.py",
                    "_functional_ops.py", "_functional_selection.py", "_grad_mode.py", "_hooks.py",
                    "_native.py", "_rankn.py", "_tensor.py", "nn.py", "optim.py"}
    for side in ("before", "after"):
        require(set(frontend[side]) == set(contract["modules"][side]) == module_names, "all thirteen module names")
        for name, text in frontend[side].items():
            data = text.encode()
            require(pin(data) == contract["modules"][side][name], "whole source module identity")
            compile(data, "heptatorch/" + name, "exec")
    for row in edits:
        name = row["path"]; old = frontend["before"][name].encode(); new = frontend["after"][name].encode()
        require(pin(old) == {"bytes": row["before_bytes"], "sha256": row["before_sha256"]}
                and pin(new) == {"bytes": row["after_bytes"], "sha256": row["after_sha256"]}, "whole changed module pin")
        value = old
        for edit in row["edits"]:
            a, b = edit["old"].encode(), edit["new"].encode()
            require(value.count(a) == 1, "unique frontend forward literal")
            value = value.replace(a, b)
        require(value == new, "complete frontend forward")
        for edit in reversed(row["edits"]):
            a, b = edit["old"].encode(), edit["new"].encode()
            require(value.count(b) == 1, "unique frontend inverse literal")
            value = value.replace(b, a)
        require(value == old, "complete frontend inverse")
    require(all(frontend["before"][n] == frontend["after"][n] for n in module_names - {"_tensor.py", "_native.py"}),
            "other eleven modules unchanged")
    for path, state in watched.items(): require(read(Path(path), state)[1] == state, "stable input before writing")
    os.umask(0o077); output.mkdir(mode=0o700); written = {}
    side = "before" if args.before else "after"
    for name in sorted(module_names):
        path = output / relative(name); data = frontend[side][name].encode()
        with path.open("xb") as stream:
            require(stream.write(data) == len(data), "short module write")
            stream.flush(); os.fsync(stream.fileno())
        actual, state = read(path); require(actual == data, "whole restored module")
        written[str(path)] = state
    for path, state in watched.items(): require(read(Path(path), state)[1] == state, "final source input bytes and nine fields")
    for path, state in written.items(): require(read(Path(path), state)[1] == state, "final source output bytes and nine fields")
    report = {"status": "PASS_FIXED_FRONTEND_SOURCE_RESTORATION", "side": side, "modules": 13,
              "client_modules_executed": False, "native_or_Torch_executed": False,
              "two_full_literal_inverses": True, "other_eleven_modules_unchanged": True,
              "all_input_output_bytes_nine_fields_unchanged": True, "inputs": watched, "outputs": written}
    with (output / "restore-report.json").open("xb") as stream:
        data = encode(report); require(stream.write(data) == len(data), "short restoration report")
        stream.flush(); os.fsync(stream.fileno())
    print(json.dumps({"status": report["status"], "side": side, "modules": 13}, sort_keys=True))

if __name__ == "__main__":
    main()
