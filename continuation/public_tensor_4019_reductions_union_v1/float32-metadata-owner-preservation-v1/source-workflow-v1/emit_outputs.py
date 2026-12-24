#!/usr/bin/env python3
"""Emit complete stopped SOURCE files with the unchanged bounded original framing code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

def need(ok, label):
    if not ok:
        raise ValueError(label)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def decode(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            need(k not in out, "unique JSON key")
            out[k] = v
        return out
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def read(path):
    path = Path(path).absolute()
    need(path == path.resolve(strict=True) and not path.is_symlink(), "canonical fixed input")
    with path.open("rb") as stream:
        a = os.fstat(stream.fileno())
        need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and 0 <= a.st_size <= 1 << 20,
             "bounded ordinary fixed input")
        raw = stream.read((1 << 20) + 1)
        need(stream.read(1) == b"" and len(raw) == a.st_size, "complete fixed EOF")
        b = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(a, k) == getattr(b, k) == getattr(path.stat(), k) for k in fields),
         "stable complete fixed input")
    return raw

def fixed(root, pin):
    relative = pin["path"]
    path = Path(relative)
    need(type(relative) is str and not path.is_absolute() and path.as_posix() == relative
         and all(p not in ("", ".", "..") for p in path.parts), "normalized relative source")
    raw = read(root / relative)
    need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "full source identity")
    return raw

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--input-sha256", required=True)
    p.add_argument("--scope", required=True)
    a = p.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1,
         "actual isolated CPython3.12 emitter")
    root = Path(a.repository).resolve(strict=True)
    raw = read(root / a.input)
    need(identity(raw)["sha256"] == a.input_sha256, "fixed complete emitter input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.float32-owner.two-mode-source-workflow-input.v1"
         and I["console_limit_bytes"] == 2097152, "one original bounded framing contract")
    need((root / I["programs"]["emitter"]["path"]).resolve(strict=True) == Path(__file__).resolve(strict=True)
         and fixed(root, I["programs"]["emitter"]) == read(__file__), "exact emitter self identity")
    code = fixed(root, I["programs"]["original_emitter"])
    E = types.ModuleType("unchanged_complete_original_framed_SOURCE_emitter")
    E.__file__ = str(root / I["programs"]["original_emitter"]["path"])
    exec(compile(code, E.__file__, "exec", dont_inherit=True, optimize=0), E.__dict__)
    need(E.LIMIT == I["console_limit_bytes"], "original 2MiB bound unchanged")
    scope = Path(a.scope).absolute()
    need(scope.resolve(strict=True) == scope and not scope.is_symlink()
         and root not in scope.parents and scope != root, "external complete stopped SOURCE scope")
    roles = []
    for row in I["console_roles"]:
        relative = Path(row["path"])
        need(not relative.is_absolute() and relative.as_posix() == row["path"]
             and all(p not in ("", ".", "..") for p in relative.parts), "complete declared relative output")
        roles.append((row["role"], row["path"]))
    need(len({r for r, path in roles}) == len(roles), "unique complete output roles")
    output = scope / "post-stop-evidence"
    output.mkdir(mode=0o700, exist_ok=False)
    E.controls(output)
    index = E.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    E.save(output / "emission-index.json",
           (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))

if __name__ == "__main__":
    main()
