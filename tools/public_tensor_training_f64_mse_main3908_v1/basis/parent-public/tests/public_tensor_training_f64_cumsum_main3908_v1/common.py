"""Source-owned custody for the finite continuation Module entry."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/public_tensor_training_f64_cumsum_main3908_v1/package"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError("Unified training source: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON field")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def relative(root, name):
    part = PurePosixPath(name)
    need(type(name) is str and name and str(part) == name and not part.is_absolute()
         and ".." not in part.parts and "\\" not in name, "normalized source path")
    path = Path(root)
    for item in part.parts:
        path /= item
        need(not path.is_symlink(), "no symbolic source path")
    return path


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "canonical complete regular input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, key) == getattr(before, key) for key in FIELDS), "open identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "whole stable input")
    pin = identity(raw)
    if expected is not None:
        wanted = dict(bytes=expected["bytes"], sha256=expected["sha256"])
        need(pin == wanted, "complete source-owned input identity: " + str(path))
    return raw, dict(path=str(path), identity=pin,
                     physical={key:getattr(final, key) for key in FIELDS})


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        raw, fact = whole(path, expected)
        key = fact["path"]
        need(key not in self.rows or self.rows[key] == fact, "previous input remains identical")
        self.rows[key] = fact
        return raw

    def module(self, path, expected, name):
        path = Path(path)
        raw = self.read(path, expected)
        result = types.ModuleType(name)
        result.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
        need(self.read(path, expected) == raw, "entire imported source remains stable")
        return result

    def recheck(self):
        for path, before in self.rows.items():
            need(whole(path, before["identity"])[1] == before, "all complete physical inputs unchanged")
        return dict(self.rows)


def write(path, value):
    return write_bytes(path, encode(value))


def write_bytes(path, raw):
    path = Path(path)
    need(type(raw) is bytes and not path.exists(), "new complete output only")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path)[0] == raw, "whole output readback")
    return whole(path)[1]


def sources(expected_sha):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated CPython3.12 -I -S -B")
    inputs = Inputs()
    raw = inputs.read(ROOT / "tools/public_tensor_training_f64_cumsum_main3908_v1/contract.json")
    need(identity(raw)["sha256"] == expected_sha, "exact public source contract")
    spec = decode(raw)
    need(spec["schema"] == "heptatorch.training-unified.source-contract.v1"
         and spec["native_execution_enabled"] is False
         and spec["actual_native_qualification"] is None
         and spec["actual_Torch_qualification"] is None
         and spec["old_image_qualification_transferred"] is False,
         "SOURCE declaration grants no actual unified image or training qualification")
    for path, pin in spec["production_files"].items():
        inputs.read(relative(ROOT, path), pin)
    for path, pin in spec["basis_files"].items():
        inputs.read(relative(ROOT, path), pin)
    return spec, inputs


def error(error):
    import traceback
    return dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
