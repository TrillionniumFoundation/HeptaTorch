"""Source custody and complete JSON receipts for the finite public Tensor gate."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise ValueError("public Tensor: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path == path.resolve(strict=True) and stat.S_ISREG(before.st_mode), "canonical regular input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened input custody")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(
        getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS),
        "whole file unchanged while read")
    actual = identity(raw)
    need(expected is None or actual == expected, "whole file identity: " + str(path))
    return raw, dict(path=str(path), identity=actual,
        physical={key: getattr(final, key) for key in FIELDS})


def decode(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda word: (_ for _ in ()).throw(ValueError("nonfinite JSON " + word)))


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = canonical(value)
    temporary = path.with_name(path.name + ".new")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)
    need(whole(path, identity(raw))[0] == raw, "complete output readback")
    return identity(raw)


def module(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    raw, fact = whole(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    need(name not in sys.modules, "fresh source module name")
    sys.modules[name] = value
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    finally:
        del sys.modules[name]
    need(whole(path, fact["identity"])[1] == fact, "source unchanged while loaded")
    return value



def sources():
    path = HERE / "source-contract.json"
    raw, fact = whole(path)
    contract = decode(raw)
    need(contract["schema"] == "heptatorch.public.tensor-autograd-reference-contract.v1"
         and contract["fixture"]["sha256"] == "b46f51b0b9ad9726ec268f585e4dc4ffebe2170d9eb2e893abc7e2d18a787a1f"
         and contract["fixture"]["bytes"] == 435449
         and contract["pinned_Torch"]["version"] == "2.15.0+cpu"
         and contract["pinned_Torch"]["git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and contract["allow_unverified_local"] is False
         and contract["full_frontend_qualified"] is False,
         "complete finite reference source contract")
    observed = {str(path): fact}
    for relative, pin in contract["complete_reference_files"].items():
        unused, item = whole(ROOT / relative, pin)
        observed[item["path"]] = item
    for relative, pin in contract["complete_original_sources"].items():
        unused, item = whole(ROOT / relative, pin)
        observed[item["path"]] = item
    fixture_raw, item = whole(HERE / "fixtures.json", contract["fixture"])
    observed[item["path"]] = item
    return contract, decode(fixture_raw), observed


def recheck(observed):
    for path, before in observed.items():
        need(whole(path, before["identity"])[1] == before, "unchanged whole reference input: " + path)


class Reads:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        wanted = expected if type(expected) is dict else None
        raw, fact = whole(path, wanted)
        need(expected is None or type(expected) is dict
             or type(expected) is str and fact["identity"]["sha256"] == expected,
             "original custodian complete SHA")
        previous = self.rows.get(fact["path"])
        need(previous is None or previous == fact, "same reference input incarnation")
        self.rows[fact["path"]] = fact
        return raw

    def unchanged(self):
        recheck(self.rows)
        return dict(sorted(self.rows.items()))
