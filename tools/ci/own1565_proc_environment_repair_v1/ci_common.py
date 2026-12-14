#!/usr/bin/env python3
"""Bounded stdlib utilities for independent CI evidence; no product imports."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import time

MIN_FREE_BYTES = 17179869184
MAX_FILE_BYTES = 2147483648

def need(value, message):
    if not value:
        raise RuntimeError(message)

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + str(key))
        result[key] = value
    return result

def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=blob(raw))

def metadata(value):
    return dict(device=value.st_dev, inode=value.st_ino, mode=stat.S_IMODE(value.st_mode),
                uid=value.st_uid, gid=value.st_gid, nlink=value.st_nlink,
                bytes=value.st_size, mtime_ns=value.st_mtime_ns, ctime_ns=value.st_ctime_ns)

def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_uid, value.st_gid,
            value.st_nlink, value.st_size, value.st_mtime_ns, value.st_ctime_ns)

def relative(value):
    need(isinstance(value, str) and value and "\0" not in value, "nonempty relative path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and str(path) == value and ".." not in path.parts,
         "normalized relative path: " + value)
    return Path(value)

def no_symlinks(path):
    path = Path(path).absolute()
    for item in (path, *path.parents):
        need(not item.is_symlink(), "symlink in data path: " + str(item))
    return path

def regular(path, expected=None, keep=False, single_link=False, maximum=MAX_FILE_BYTES):
    path = no_symlinks(path)
    entry = path.lstat()
    need(stat.S_ISREG(entry.st_mode), "ordinary input before open: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(stream.fileno())
        need(signature(entry) == signature(before), "same ordinary input at open")
        need(stat.S_ISREG(before.st_mode) and before.st_nlink >= 1, "ordinary input: " + str(path))
        need(not single_link or before.st_nlink == 1, "single-link input: " + str(path))
        need(0 <= before.st_size <= maximum, "bounded input: " + str(path))
        digest = hashlib.sha256()
        git = hashlib.sha1(b"blob " + str(before.st_size).encode() + b"\0")
        count = 0
        data = bytearray() if keep else None
        while True:
            chunk = stream.read(1048576)
            if not chunk:
                break
            count += len(chunk)
            need(count <= maximum, "input grew beyond bound")
            digest.update(chunk)
            git.update(chunk)
            if keep:
                data.extend(chunk)
        after = os.fstat(stream.fileno())
    need(signature(before) == signature(after) == signature(path.lstat())
         and count == before.st_size, "entire input changed: " + str(path))
    row = dict(bytes=count, sha256=digest.hexdigest(), git_blob_sha1=git.hexdigest(),
               mode=stat.S_IMODE(before.st_mode), physical_metadata=metadata(before))
    for key in ("bytes", "sha256", "git_blob_sha1", "mode"):
        if expected is not None and key in expected:
            need(row[key] == expected[key], "input " + key + ": " + str(path))
    return (bytes(data), row) if keep else row

def fresh_directory(path):
    path = Path(path).absolute()
    no_symlinks(path.parent)
    need(not os.path.lexists(path), "output must be absent: " + str(path))
    path.mkdir(mode=0o700)
    need(stat.S_IMODE(path.lstat().st_mode) == 0o700, "private output mode")
    return path

def mkdirs(root, rel):
    root = no_symlinks(root)
    rel = relative(str(rel))
    path = root
    for part in rel.parts:
        path /= part
        if os.path.lexists(path):
            need(path.is_dir() and not path.is_symlink(), "ordinary owned output directory")
        else:
            path.mkdir(mode=0o700)
    return path

def put(root, name, raw, mode=0o600):
    rel = relative(str(name))
    root = no_symlinks(root)
    parent = root if rel.parent == Path(".") else mkdirs(root, rel.parent.as_posix())
    target = parent / rel.name
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.chmod(target, mode, follow_symlinks=False)
    seen, row = regular(target, dict(pin(raw), mode=mode), keep=True, single_link=True)
    need(seen == raw, "exclusive output complete readback")
    return row

def save(root, name, value):
    return put(root, name, encoded(value))

def census(root):
    root = no_symlinks(root)
    result = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            need(not (Path(directory) / name).is_symlink(), "no data directory symlink")
        for name in files:
            path = Path(directory) / name
            need(stat.S_ISREG(path.lstat().st_mode), "regular data census")
            result.add(path.relative_to(root).as_posix())
    return result

def disk(path):
    fs = os.statvfs(path)
    available = fs.f_bavail * fs.f_frsize
    return dict(path=str(Path(path).absolute()), available_bytes=available,
                minimum_free_bytes=MIN_FREE_BYTES, fragment_bytes=fs.f_frsize,
                f_bavail=fs.f_bavail, f_blocks=fs.f_blocks, f_bfree=fs.f_bfree,
                measured_monotonic_ns=time.monotonic_ns(),
                passed=available >= MIN_FREE_BYTES)

def proc_text(path, maximum=16777216):
    chunks = []
    total = 0
    with open(path, "rb", buffering=0) as stream:
        while True:
            chunk = stream.read(min(65536, maximum + 1 - total))
            need(type(chunk) is bytes, "blocking proc/sys read")
            if not chunk:
                break
            total += len(chunk)
            need(total <= maximum, "bounded proc/sys evidence")
            chunks.append(chunk)
    return b"".join(chunks)

def command(argv, timeout=30, cwd=None):
    need(type(argv) is list and argv and all(isinstance(s, str) for s in argv), "exact argv")
    process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, timeout=timeout, cwd=cwd,
                             env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "LANG": "C"})
    need(len(process.stdout) <= 16777216 and len(process.stderr) <= 16777216, "bounded command output")
    return dict(argv=argv, returncode=process.returncode, stdout=process.stdout.decode("utf-8"),
                stderr=process.stderr.decode("utf-8"), stdout_pin=pin(process.stdout),
                stderr_pin=pin(process.stderr), stdout_EOF=True, stderr_EOF=True)

def copy_exact(source, root, name, expected, mode):
    raw, original = regular(source, expected, keep=True)
    path = Path(root) / relative(str(name))
    if os.path.lexists(path):
        destination = regular(path, dict(pin(raw), mode=mode), single_link=True)
        need(path.read_bytes() == raw, "identical destination for duplicate frozen input")
    else:
        destination = put(root, name, raw, mode)
    return dict(source=original, destination=destination)

def content_projection(row):
    return {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")}

def identity_projection(row):
    return {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1", "mode")}

def apply_edits(text, edits, reverse=False):
    sequence = list(reversed(edits)) if reverse else edits
    for edit in sequence:
        before, after = (edit["after"], edit["before"]) if reverse else (edit["before"], edit["after"])
        need(isinstance(before, str) and isinstance(after, str) and text.count(before) == 1,
             "one exact complete replacement")
        text = text.replace(before, after, 1)
    return text
