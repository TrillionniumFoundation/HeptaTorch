#!/usr/bin/env python3
"""Complete stable input reads for the fixed own1555 producer; no process creation."""
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath

# This archive has four existing hard links. Only this fixed path may use
# the specialized reader; ordinary inputs retain their single-link predicate.
WHEEL_PIN = dict(
    path="/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-wheel.whl",
    bytes=209530490,
    sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
    mode=0o600)
WHEEL_LINKS = 4
WHEEL_VERSION = "66306:87959157:209530490:1796827375003091696:1796888217948388729"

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

def encode(value, *, compact=False):
    options = dict(sort_keys=True, ensure_ascii=True, allow_nan=False)
    options.update(dict(separators=(",", ":")) if compact else dict(indent=2))
    return (json.dumps(value, **options) + "\n").encode()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode()

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def physical(row):
    return {key: row[key] for key in ("path", "bytes", "sha256", "mode")}

def relative(name):
    need(type(name) is str and name, "nonempty relative path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(part not in ("", ".", "..") for part in path.parts),
         ("exact safe relative path", name))
    return name

def absolute(name):
    need(type(name) is str and name.startswith("/") and "\\" not in name,
         "explicit absolute POSIX input")
    path = Path(name)
    need(str(path) == name and ".." not in path.parts and "." not in path.parts,
         ("normalized absolute input", name))
    return path

def metadata(info):
    return dict(device=info.st_dev, inode=info.st_ino, bytes=info.st_size,
        mode=stat.S_IMODE(info.st_mode), nlink=info.st_nlink, uid=info.st_uid,
        gid=info.st_gid, mtime_ns=info.st_mtime_ns, ctime_ns=info.st_ctime_ns)

def pin(row, *, observed_mode=False):
    required = {"path", "bytes", "sha256", "mode"}
    need(type(row) is dict and required <= set(row) <= required | {"git_blob_sha1"},
         "exact whole physical pin schema")
    absolute(row["path"])
    need(type(row["bytes"]) is int and 0 <= row["bytes"] <= 1 << 30,
         "bounded complete declared input length")
    need(type(row["sha256"]) is str and len(row["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in row["sha256"]), "complete SHA256")
    need((observed_mode and row["mode"] is None) or
         (type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777),
         "a fixed mode or an explicitly observed object mode")
    if "git_blob_sha1" in row:
        need(type(row["git_blob_sha1"]) is str and len(row["git_blob_sha1"]) == 40
             and all(c in "0123456789abcdef" for c in row["git_blob_sha1"]), "whole Git blob SHA")
    return row

def stable(row, *, body=False, observed_mode=False):
    pin(row, observed_mode=observed_mode)
    path = absolute(row["path"])
    need(path.resolve(strict=True) == path, ("no input path symlink component", str(path)))
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and before.st_size == row["bytes"], ("ordinary single-link exact-size input", str(path)))
        if row["mode"] is not None:
            need(stat.S_IMODE(before.st_mode) == row["mode"], ("exact input mode", str(path)))
        need(metadata(path.lstat()) == metadata(before), "opened input is the same original inode")
        sha256 = hashlib.sha256()
        git = hashlib.sha1(b"blob "+str(row["bytes"]).encode()+b"\0")
        parts = [] if body else None
        count = 0
        while count < row["bytes"]:
            block = os.read(descriptor, min(1 << 20, row["bytes"]-count))
            need(block, ("complete input is not truncated", str(path)))
            sha256.update(block); git.update(block); count += len(block)
            if body:
                parts.append(block)
        need(os.read(descriptor, 1) == b"" and count == row["bytes"], "exact input EOF")
        need(metadata(before) == metadata(os.fstat(descriptor)) == metadata(path.lstat()),
             ("whole input read is stable", str(path)))
    finally:
        os.close(descriptor)
    need(sha256.hexdigest() == row["sha256"], ("whole input SHA256", str(path)))
    if "git_blob_sha1" in row:
        need(git.hexdigest() == row["git_blob_sha1"], ("whole input Git identity", str(path)))
    record = dict(path=str(path), sha256=sha256.hexdigest(), git_blob_sha1=git.hexdigest(),
                  **metadata(before))
    return (b"".join(parts) if body else None), record

def stable_wheel(*, body=False):
    row = dict(WHEEL_PIN)
    pin(row)
    path = absolute(row["path"])
    need(path.resolve(strict=True) == path, ("no input path symlink component", str(path)))
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == WHEEL_LINKS
             and before.st_size == row["bytes"], ("fixed four-link wheel exact-size input", str(path)))
        if row["mode"] is not None:
            need(stat.S_IMODE(before.st_mode) == row["mode"], ("exact input mode", str(path)))
        version = ":".join(str(value) for value in
                           (before.st_dev, before.st_ino, before.st_size,
                            before.st_mtime_ns, before.st_ctime_ns))
        need(version == WHEEL_VERSION, "the exact original four-link wheel identity")
        need(metadata(path.lstat()) == metadata(before), "opened input is the same original inode")
        sha256 = hashlib.sha256()
        git = hashlib.sha1(b"blob "+str(row["bytes"]).encode()+b"\0")
        parts = [] if body else None
        count = 0
        while count < row["bytes"]:
            block = os.read(descriptor, min(1 << 20, row["bytes"]-count))
            need(block, ("complete input is not truncated", str(path)))
            sha256.update(block); git.update(block); count += len(block)
            if body:
                parts.append(block)
        need(os.read(descriptor, 1) == b"" and count == row["bytes"], "exact input EOF")
        need(metadata(before) == metadata(os.fstat(descriptor)) == metadata(path.lstat()),
             ("whole input read is stable", str(path)))
    finally:
        os.close(descriptor)
    need(sha256.hexdigest() == row["sha256"], ("whole input SHA256", str(path)))
    if "git_blob_sha1" in row:
        need(git.hexdigest() == row["git_blob_sha1"], ("whole input Git identity", str(path)))
    record = dict(path=str(path), sha256=sha256.hexdigest(), git_blob_sha1=git.hexdigest(),
                  **metadata(before))
    return (b"".join(parts) if body else None), record

class Inputs:
    """Retain only complete pins and actual metadata, never all input byte bodies."""
    def __init__(self):
        self.pins = {}
        self.records = {}
        self.wheel_admitted = False

    def add(self, row, *, body=False, observed_mode=False):
        raw, actual = stable(row, body=body, observed_mode=observed_mode)
        fixed = dict(physical(actual), git_blob_sha1=actual["git_blob_sha1"])
        path = actual["path"]
        if path in self.pins:
            need(self.pins[path] == fixed and self.records[path] == actual,
                 ("every repeated input keeps full bytes and metadata", path))
        self.pins[path] = fixed
        self.records[path] = actual
        return raw if body else actual

    def add_wheel(self, *, body=False):
        raw, actual = stable_wheel(body=body)
        fixed = dict(physical(actual), git_blob_sha1=actual["git_blob_sha1"])
        path = actual["path"]
        need(physical(actual) == WHEEL_PIN and actual["nlink"] == WHEEL_LINKS,
             "only the one fixed four-link wheel is admitted")
        if path in self.pins:
            need(self.pins[path] == fixed and self.records[path] == actual,
                 ("every repeated wheel read keeps full bytes and metadata", path))
        self.pins[path] = fixed
        self.records[path] = actual
        self.wheel_admitted = True
        return raw if body else actual

    def known(self, path, expected=None):
        path = str(path)
        need(path in self.pins, ("no undeclared read callback path", path))
        if expected is not None:
            need(self.pins[path]["sha256"] == expected, ("callback SHA is the declared input", path))
        if self.wheel_admitted and path == WHEEL_PIN["path"]:
            return self.add_wheel(body=True)
        return self.add(self.pins[path], body=True)

    def recheck(self):
        for path in sorted(self.pins):
            if self.wheel_admitted and path == WHEEL_PIN["path"]:
                _, actual = stable_wheel()
            else:
                _, actual = stable(self.pins[path])
            need(actual == self.records[path], ("complete final input reread", path))
        return {path: self.records[path] for path in sorted(self.records)}

def put(path, raw, mode=0o600):
    path = Path(path)
    need(type(raw) is bytes and type(mode) is int, "explicit output bytes and mode")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(descriptor, "wb") as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    row = dict(path=str(path.absolute()), mode=mode, **identity(raw))
    readback, actual = stable(row, body=True)
    need(readback == raw, "whole create-only output readback")
    return actual

def module(path, name, expected, inputs):
    need(name not in sys.modules, ("one unshadowed frozen module", name))
    row = dict(path=str(path), **expected)
    raw = inputs.add(row, body=True)
    spec = importlib.util.spec_from_file_location(name, Path(path))
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def manifest(root, files, inputs):
    root = absolute(str(root))
    need(root.resolve(strict=True) == root and root.is_dir(), "one ordinary package root")
    found = set()
    for path in root.rglob("*"):
        info = path.lstat()
        need(not stat.S_ISLNK(info.st_mode), ("no package symlink", str(path)))
        if stat.S_ISDIR(info.st_mode):
            continue
        need(stat.S_ISREG(info.st_mode), ("no ignored package artifact", str(path)))
        found.add(path.relative_to(root).as_posix())
    need(found == set(files), "complete installed package set, without missing or extra members")
    for name, expected in files.items():
        inputs.add(dict(path=str(root / relative(name)), **expected))
    return {str(root/name): inputs.records[str(root/name)] for name in sorted(files)}
