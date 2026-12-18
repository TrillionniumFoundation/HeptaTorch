"""Pinned source-capsule and consumer custody for a separate fresh-cold profile."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

SOURCE_LOCK = "f977c4066b11736354742a0cc1d2c8b91f4db19f6ec45a240250f073705a4ed5"
SOURCE_PRODUCERS = {
    "materialize.py": (7982, "2fa20ef8850fbeb9692e7585d15fca4e76ea2a35265fda45e8b73e2f5aea72d3"),
    "common.py": (5177, "ac4e5ed550f44f96cdec4455d88dc1181475336a6ed244ad1d98b356a56a24eb"),
    "admission.py": (11505, "2a8805b9531825cd98f19c8b5d45659cae78e9e6ef0d0156b00afd6ccb3ceb56"),
}
PARENT_SOURCE = {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
E891_SOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
FACTORY_SOURCE = {'bytes': 11574785, 'sha256': '97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c'}
FE_SOURCE = {'bytes': 11581825, 'sha256': 'd21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787'}
ARGUMENT_SOURCE = {'bytes': 11582508, 'sha256': '8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f'}
ENTRY_SOURCE = {'bytes': 11582524, 'sha256': 'bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'}
SOURCE = {'bytes': 11598882, 'sha256': 'e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'}
PARENT_CONSUMER_LOCK = "939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"
SUCCESSOR_SOURCE_LOCK = '94c0fbec0348bc0b62af12ba026b379af3cc6b12828fecddbec8213686f36ab5'
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PROFILE = "SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS"
CODE_FILES = set(['basis-entry-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-entry-cold/basis-factory-cold/binding.py', 'basis-entry-cold/basis-factory-cold/build.py', 'basis-entry-cold/basis-factory-cold/custody-inverse.json', 'basis-entry-cold/basis-factory-cold/custody.py', 'basis-entry-cold/basis-factory-cold/derivation.py', 'basis-entry-cold/basis-factory-cold/inputs.json', 'basis-entry-cold/basis-factory-cold/producer-inverses.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/binding.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/build.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/custody-inverse.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/custody.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/derivation.py', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/inputs.json', 'basis-entry-cold/basis-ordered-cold/basis-factory-cold/producer-inverses.json', 'basis-entry-cold/basis-ordered-cold/binding.py', 'basis-entry-cold/basis-ordered-cold/build.py', 'basis-entry-cold/basis-ordered-cold/custody-inverse.json', 'basis-entry-cold/basis-ordered-cold/custody.py', 'basis-entry-cold/basis-ordered-cold/derivation.py', 'basis-entry-cold/basis-ordered-cold/inputs.json', 'basis-entry-cold/basis-ordered-cold/producer-inverses.json', 'basis-entry-cold/binding.py', 'basis-entry-cold/build.py', 'basis-entry-cold/custody-inverse.json', 'basis-entry-cold/custody.py', 'basis-entry-cold/derivation.py', 'basis-entry-cold/entry-consumer-inverse.json', 'basis-entry-cold/entry_inverse.py', 'basis-entry-cold/inputs.json', 'basis-entry-cold/producer-inverses.json', 'basis-factory-cold/basis-e891-derivation.py', 'basis-factory-cold/binding.py', 'basis-factory-cold/build.py', 'basis-factory-cold/custody-inverse.json', 'basis-factory-cold/custody.py', 'basis-factory-cold/derivation.py', 'basis-factory-cold/inputs.json', 'basis-factory-cold/producer-inverses.json', 'basis-ordered-cold/basis-factory-cold/basis-e891-derivation.py', 'basis-ordered-cold/basis-factory-cold/binding.py', 'basis-ordered-cold/basis-factory-cold/build.py', 'basis-ordered-cold/basis-factory-cold/custody-inverse.json', 'basis-ordered-cold/basis-factory-cold/custody.py', 'basis-ordered-cold/basis-factory-cold/derivation.py', 'basis-ordered-cold/basis-factory-cold/inputs.json', 'basis-ordered-cold/basis-factory-cold/producer-inverses.json', 'basis-ordered-cold/binding.py', 'basis-ordered-cold/build.py', 'basis-ordered-cold/custody-inverse.json', 'basis-ordered-cold/custody.py', 'basis-ordered-cold/derivation.py', 'basis-ordered-cold/inputs.json', 'basis-ordered-cold/producer-inverses.json', 'binding.py', 'build.py', 'custody-inverse.json', 'custody.py', 'derivation.py', 'entry-consumer-inverse.json', 'entry_inverse.py', 'noalias-consumer-inverse.json', 'noalias_inverse.py', 'producer-inverses.json'])
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise AssertionError(message)


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def constant(value):
        raise AssertionError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def identity(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical absolute path")
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "ordinary independent file")
    return {name: getattr(value, name) for name in FIELDS}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path, expected=None, mode=None):
    path = Path(path)
    before = identity(path)
    with path.open("rb") as stream:
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before, "opened file identity")
        raw = stream.read()
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before, "unchanged opened file")
    need(identity(path) == before and len(raw) == before["st_size"], "whole stable file")
    raw_pin = None
    if expected is not None:
        need(type(expected["bytes"]) is int and same((raw_pin := pin(raw)), {name: expected[name] for name in ("bytes", "sha256")}), "whole fixed file bytes")
    if mode is not None:
        need(type(mode) is int and stat.S_IMODE(before["st_mode"]) == mode, "exact file mode")
    return raw, dict(path=str(path), **(pin(raw) if raw_pin is None else raw_pin), mode=stat.S_IMODE(before["st_mode"]), physical_identity=before)


def load(path, name):
    path = Path(path)
    raw, before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(same(read(path)[1], before), "whole loaded source unchanged")
    return module


def source_package(package):
    package = Path(package)
    need(package.is_absolute() and package.resolve(strict=True) == package, "canonical source package")
    raw, lock_record = read(package / "inputs.json", mode=0o644)
    need(pin(raw)["sha256"] == SOURCE_LOCK, "complete fixed source lock")
    for name, (size, digest) in SOURCE_PRODUCERS.items():
        read(package / name, dict(bytes=size, sha256=digest), 0o644)
    original = load(package / "materialize.py", "portable3478_unchanged_materializer_bootstrap")
    lock, common, producers = original.bootstrap(package, SOURCE_LOCK)
    need(same(producers["inputs.json"], lock_record), "original bootstrap and independent source lock read agree")
    return lock, common, producers


def bootstrap(package, expected_lock_sha256):
    package = Path(package)
    raw, lock_record = read(package / "inputs.json", mode=0o644)
    need(type(expected_lock_sha256) is str and len(expected_lock_sha256) == 64 and pin(raw)["sha256"] == expected_lock_sha256, "caller-pinned fresh-cold consumer lock")
    lock = parse_json(raw)
    need(lock["schema"] == "heptatorch.noalias3485.cold-consumer-inputs.v1" and lock["profile"] == PROFILE, "separate new cold profile")
    need(set(lock["files"]) == CODE_FILES and lock["source_lock_sha256"] == SOURCE_LOCK, "complete consumer and source producer closure")
    need(lock["parent_consumer_lock_sha256"] == PARENT_CONSUMER_LOCK and lock["successor_source_lock_sha256"] == SUCCESSOR_SOURCE_LOCK, "both fixed source consumer closures")
    files = {}
    for name, expected in lock["files"].items():
        _, row = read(package / name, expected, 0o644)
        files[name] = row
    files["inputs.json"] = lock_record
    return lock, files


def save(path, value):
    path = Path(path)
    raw = value if type(value) is bytes else json_bytes(value)
    need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent and not path.exists() and not path.is_symlink(), "fresh canonical output file")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    observed, row = read(path, pin(raw), 0o644)
    need(observed == raw, "whole output readback")
    return row


def census(root):
    root = Path(root)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(), "canonical root")
    result = {}
    for current, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            path = Path(current) / name
            need(not path.is_symlink() and path.is_dir(), "no linked directories")
        for name in files:
            path = Path(current) / name
            result[path.relative_to(root).as_posix()] = read(path)[1]
    return result
