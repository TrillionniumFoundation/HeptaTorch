"""Regular-file binding and immutable byte records for the F64 observer."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def regular(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and path.resolve(strict=True) == path,
         "regular physical input without symlink components: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                            value.st_mtime_ns, value.st_ctime_ns)
    need(fields(before) == fields(after), "input changed during read: " + str(path))
    record = dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
    need(expected is None or record["sha256"] == expected, "exact physical input hash: " + str(path))
    return raw, record


class Inputs:
    def __init__(self):
        self.files = {}

    def bind(self, path, expected=None):
        raw, record = regular(path, expected)
        name = record["path"]
        need(name not in self.files or self.files[name] == record, "input changed between reads: " + name)
        self.files[name] = record
        return raw

    def finish(self):
        for name, record in list(self.files.items()):
            self.bind(name, record["sha256"])


def write_new(path, raw, mode=0o444):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=mode)


def save_new(path, value):
    return write_new(path, encoded(value))


def load(path, name, expected=None, inputs=None):
    path = Path(path)
    raw = inputs.bind(path, expected) if inputs is not None else regular(path, expected)[0]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


class Blobs:
    def __init__(self, root, inputs=None):
        self.root = Path(root)
        self.inputs = inputs
        self.used = set()

    def put(self, raw):
        raw = bytes(raw)
        digest = sha(raw)
        relative = "blobs/" + digest + ".bin"
        path = self.root / relative
        if path.exists():
            need(regular(path, digest)[0] == raw, "identical immutable blob")
        else:
            write_new(path, raw)
        self.used.add(relative)
        return dict(path=relative, bytes=len(raw), sha256=digest)

    def get(self, record):
        need(set(record) == {"path", "bytes", "sha256"}
             and record["path"] == "blobs/" + record["sha256"] + ".bin", "canonical complete blob role")
        path = self.root / record["path"]
        raw = self.inputs.bind(path, record["sha256"]) if self.inputs else regular(path, record["sha256"])[0]
        need(len(raw) == record["bytes"], "complete blob extent")
        self.used.add(record["path"])
        return raw
