"""Complete exact2345 custody and original148 source identities for the explicit IEEE successor."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING_PATH = "tests/nested_options_logical_v1/binding.py"
BINDING_SHA = "05d74b99875a852e2a78486fbd3e7ffbc46529a870ebaad52826ef570c8ef80d"
LOCK_SHA = "4b5410f80bef57c8328b8202105fda6348742fb0b40daf5f71be2fc5685a387c"
FUNCTIONS = 2345
PROFILE = "nestedlogical2345"
SOURCE_SHA = "f68cb81800bde1054ef55720ff374e2f8def42c2c3ec6873570325fb924a1923"
NATIVE_SHA = "5a8da3841523a23e05d8b93ff69320146ff3d2c3d49c459316461cd89a165c12"
MIGRATIONS = (135, 136, 143, 144)
EXPECTED_COUNTS = {
    "backwards": 726, "late_rollbacks": 726, "private_leaf_backwards": 198,
    "private_chain_backwards": 136, "gradients_created": 182, "clears": 46,
    "domain_refusals": 12, "format_refusals": 444, "tensors_retired": 1110,
    "views_created": 630, "create_rollbacks": 630, "create_refusals": 446,
    "private_intermediates_retained": 482, "chain_holds_reclaimed": 630,
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary whole single-link file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and len(raw) == before.st_size,
         "whole stable source or evidence file")
    return raw


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, pin=None):
    raw = read(path)
    need(pin is None or identity(raw)["sha256"] == pin, "whole fixed module " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    need(read(path) == raw, "complete module unchanged while loading")
    return module


def binding():
    return load(ROOT / BINDING_PATH, "ieee221_complete_current_binding", BINDING_SHA)


def original_sources(inputs=None):
    lock_raw = read(ROOT / "tests/combined_legacy221_v1/source-lock.json")
    need(identity(lock_raw)["sha256"] == LOCK_SHA, "complete fixed original148 source lock")
    lock = json.loads(lock_raw)
    root = ROOT / lock["original_package"]
    all_paths = list(root.rglob("*"))
    need(not any(p.is_symlink() for p in all_paths)
         and {p.relative_to(root).as_posix() for p in all_paths if p.is_file()} == set(lock["files"])
         and len(lock["files"]) == 19, "exact complete original19-file corpus")
    output = {}
    for relative, wanted in lock["files"].items():
        raw = inputs.read(root / relative, wanted) if inputs is not None else read(root / relative)
        need(identity(raw) == wanted, "entire immutable original148 producer " + relative)
        output[relative] = raw
    return lock, output


def derive(raw, edits):
    current, patches = raw, []
    for before, after, count in edits:
        a = before.encode() if isinstance(before, str) else before
        b = after.encode() if isinstance(after, str) else after
        need(a != b and current.count(a) == count and count > 0, "exact explicit whole-source context")
        cursor = 0
        for _ in range(count):
            at = current.index(a, cursor)
            current = current[:at] + b + current[at + len(a):]
            patches.append((at, a, b))
            cursor = at + len(b)
    inverse = current
    for at, a, b in reversed(patches):
        need(inverse[at:at + len(b)] == b, "complete inverse offset")
        inverse = inverse[:at] + a + inverse[at + len(b):]
    need(inverse == raw, "entire immutable original source recovered byte for byte")
    return current, dict(original=identity(raw), derived=identity(current),
        whole_original_source_inverse=True,
        edits=[dict(offset=at, before=a.decode(), after=b.decode()) for at, a, b in patches])
