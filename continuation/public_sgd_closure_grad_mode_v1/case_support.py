"""Complete input custody and isolated imports for the SGD closure candidate."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import types

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(raw):
    need(type(raw) is bytes, "identity requires complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def direct(path):
    p = Path(path).absolute()
    need(not any(x.is_symlink() for x in (p, *p.parents)), "direct path: " + str(p))
    return p


def whole(path, expected=None):
    p = direct(path)
    before = p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single ordinary file: " + str(p))
    before_fact = {k: getattr(before, k) for k in FIELDS}
    with os.fdopen(os.open(p, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        need(before_fact == {k: getattr(os.fstat(stream.fileno()), k) for k in FIELDS},
             "same opened ordinary file")
        raw = stream.read()
        need(before_fact == {k: getattr(os.fstat(stream.fileno()), k) for k in FIELDS},
             "complete open read unchanged")
    need(before_fact == {k: getattr(p.lstat(), k) for k in FIELDS} and len(raw) == before.st_size,
         "complete path read unchanged")
    actual = identity(raw)
    if expected is not None:
        need(type(expected) is dict and {"bytes", "sha256"} <= set(expected),
             "complete expected content identity")
        need(type(expected["bytes"]) is int and expected["bytes"] >= 0,
             "exact integer expected byte count")
        for k in ("bytes", "sha256", "blob_sha"):
            if k in expected:
                need(type(expected[k]) is type(actual[k]) and expected[k] == actual[k],
                     "exact full identity: " + str(p) + " / " + k)
    return raw, dict(path=str(p), identity=actual, stat=before_fact)


def put(path, raw):
    p = direct(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(p)
    need(saved == raw, "complete output physical readback")
    return fact


def put_json(path, value):
    raw = encode(value)
    fact = put(path, raw)
    need(json.loads(whole(path)[0]) == value, "complete JSON readback")
    return fact


class Inputs:
    def __init__(self, repository, path, sha256):
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "isolated assertion-enabled CPython without site or bytecode writes")
        self.root = direct(repository)
        need(self.root.is_dir(), "repository root")
        self.watch = {}
        raw, self.input_fact = whole(path)
        need(self.input_fact["identity"]["sha256"] == sha256, "complete independently pinned input")
        self.value = json.loads(raw)
        need(self.value["schema"] == "heptatorch.sgd-closure-grad-mode.inputs.v1", "input schema")
        self.files = {}
        for pin in self.value["files"]:
            need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
                 "exact complete four-field source pin")
            relative = Path(pin["path"])
            need(not relative.is_absolute() and ".." not in relative.parts, "relative source path")
            need(pin["path"] not in self.files, "unique complete source path")
            self.files[pin["path"]] = pin
            self.read(pin)
        self.verify_unchanged()

    def read(self, pin):
        need(self.files.get(pin["path"]) == pin, "exact bound source descriptor")
        raw, fact = whole(self.root / pin["path"], pin)
        previous = self.watch.setdefault(pin["path"], fact)
        need(previous == fact, "complete source physical identity stable")
        return raw

    def verify_unchanged(self):
        for name, fact in list(self.watch.items()):
            _, current = whole(self.root / name, self.files[name])
            need(current == fact, "every complete bound source remains unchanged")

    def fresh(self, path):
        p = direct(path)
        need(not p.exists() and p != self.root and self.root not in p.parents
             and p not in self.root.parents, "fresh output outside producer checkout")
        p.mkdir(parents=True, mode=0o700)
        return p


def load_package(directory, name):
    root = direct(directory)
    need(name not in sys.modules and not any(k.startswith(name + ".") for k in sys.modules),
         "fresh isolated package module domain")
    spec = importlib.util.spec_from_file_location(
        name, root / "__init__.py", submodule_search_locations=[str(root)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_optimizer(raw, package, label, path):
    name = package.__name__ + "." + label
    need(name not in sys.modules, "fresh full optimizer module")
    module = types.ModuleType(name)
    module.__package__ = package.__name__
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def native_client14(inputs, source, output):
    """Copy all exact current r46 client modules and replace only the pinned SGD file."""
    root, target = direct(source), direct(output)
    need(root.is_dir() and not target.exists(), "existing native client and fresh derived client")
    expected = inputs.value["native"]["client14_before"]
    observed = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())
    need(observed == sorted(expected), "exact fourteen-member current native client")
    before, after = {}, {}
    for name, pin in expected.items():
        raw, fact = whole(root / name, pin)
        before[name] = fact
        if name == "heptatorch/optim.py":
            old_pin = inputs.value["profiles"]["r46"]["before"]
            new_pin = inputs.value["profiles"]["r46"]["after"]
            need(raw == inputs.read(old_pin), "exact current r46 optimizer body")
            raw = inputs.read(new_pin)
        after[name] = put(target / name, raw)
    need(len(before) == len(after) == 14, "complete current fourteen-module derivation")
    for name, fact in before.items():
        need(whole(root / name, expected[name])[1] == fact, "source client unchanged")
        expected_after = inputs.value["profiles"]["r46"]["after"] if name == "heptatorch/optim.py" else expected[name]
        need(whole(target / name, expected_after)[1] == after[name], "whole derived client unchanged")
    return dict(original=before, derived=after, only_optimizer_changed=True)
