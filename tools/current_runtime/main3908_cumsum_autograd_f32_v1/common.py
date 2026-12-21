"""Complete physical custody for the explicit same64-object F32 cumsum AD candidate."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = dict(bytes=12854953, sha256="27a929976c4eebd2a1d07f437c145411bd76b477b642164515b6039fe9640791")
INITIAL = dict(bytes=305808, sha256="78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    def nonfinite(value):
        raise ValueError("nonfinite JSON: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def state(info):
    return {key: getattr(info, key) for key in STAT_FIELDS}


def read(path, expected=None):
    import os
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "canonical ordinary file required: " + str(path))
    with path.open("rb") as stream:
        need(state(os.fstat(stream.fileno())) == state(before), "same opened input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(state(before) == state(after) == state(path.lstat())
         and len(raw) == before.st_size, "unchanged complete file: " + str(path))
    fact = dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))
    if expected is not None:
        need(identity(raw) == expected, "fixed whole-file identity: " + str(path))
    return raw, fact


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "relative source path")
    path = PurePosixPath(name)
    need(path.parts and not path.is_absolute() and ".." not in path.parts
         and "." not in path.parts and str(path) == name, "canonical relative source path")
    return Path(root).joinpath(*path.parts)


def save(path, value):
    path = Path(path)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
    temporary.replace(path)


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


class Inputs:
    def __init__(self):
        self.raw = {}
        self.facts = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        raw, fact = read(path, expected)
        key = str(path)
        if key in self.raw:
            need(self.raw[key] == raw and self.facts[key] == fact, "same bound physical input: " + key)
        self.raw[key], self.facts[key] = raw, fact
        return raw

    def module(self, path, name, expected):
        raw = self.read(path, expected)
        result = types.ModuleType(name)
        result.__file__ = str(Path(path).absolute())
        exec(compile(raw, result.__file__, "exec", dont_inherit=True, optimize=0), result.__dict__)
        need(self.read(path, expected) == raw, "source unchanged while importing")
        return result

    def finish(self):
        for path, original in self.raw.items():
            current, fact = read(path)
            need(current == original and fact == self.facts[path], "unchanged complete bound input: " + path)
        return self.facts


def environment():
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12),
         "use CPython3.12 -I -S -B with assertions enabled")


def bind_inputs(base, contract):
    inputs = Inputs()
    need(contract["schema"] == "heptatorch.main3908.cumsum-autograd-f32.native-contract.v1"
         and contract["candidate"] == SOURCE and contract["functions"] == 3912
         and contract["units"] == 64 and contract["cold_builds"] == 2
         and contract["expected_application_compiler_linker_children"] == 130
         and contract["native_execution_enabled"] is True
         and contract["source_preflight_qualification_required"] is True
         and contract["predicted_external_calls"] == 32760 < contract["strict_external_limit"] == 32768
         and contract["AD_domain"] == dict(dtype_code=0, ranks=[0, 1, 2, 3, 4], first_order_only=True),
         "exact separate cumsum F32 AD candidate; fresh source gate and both native builds required")
    for root, name in ((base, "base_inputs"), (HERE, "local_inputs"), (ROOT, "repository_inputs")):
        for path, expected in contract[name].items():
            inputs.read(relative(root, path), expected)
    inputs.read(HERE / "contract.json")
    return inputs


def apply_edits(original, ledger):
    need(identity(original) == ledger["original"], "whole derivation input")
    current = original
    for row in ledger["edits"]:
        before, after = row["before"].encode(), row["after"].encode()
        need(before and after and current.count(before) == 1
             and current.find(before) == row["at"]
             and identity(current) == row["before_source"], "exact source edit context")
        current = current.replace(before, after, 1)
        need(identity(current) == row["after_source"], "whole intermediate source")
    need(identity(current) == ledger["current"], "whole derived source")
    global_inverse = coordinate_inverse = current
    for row in reversed(ledger["edits"]):
        before, after, at = row["before"].encode(), row["after"].encode(), row["at"]
        need(global_inverse.count(after) == 1
             and coordinate_inverse[at:at+len(after)] == after, "both whole inverse contexts")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at+len(after):]
    need(global_inverse == coordinate_inverse == original, "both complete source inverses")
    return current
