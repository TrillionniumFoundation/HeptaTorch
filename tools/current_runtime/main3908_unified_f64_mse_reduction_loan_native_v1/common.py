"""Bounded custody for the own3997 unified training source and new-image profile."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "whole bytes required")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def relative(root, value):
    need(type(value) is str and value and "\\" not in value, "relative source path")
    name = PurePosixPath(value)
    need(not name.is_absolute() and str(name) == value and ".." not in name.parts,
         "normalized relative source path")
    path = root
    for part in name.parts:
        path /= part
        need(not path.is_symlink(), "no symlink in bound source path")
    return path


def physical(info):
    return {"device": info.st_dev, "inode": info.st_ino, "mode": info.st_mode,
            "size": info.st_size, "mtime_ns": info.st_mtime_ns,
            "ctime_ns": info.st_ctime_ns, "links": info.st_nlink}


def regular(path, expected=None):
    path = Path(path)
    need(not path.is_symlink(), "regular non-symlink input")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "regular input descriptor")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) and len(raw) == before.st_size,
         "whole input stable during read")
    value = identity(raw)
    if type(expected) is str:
        need(re.fullmatch(r"[0-9a-f]{64}", expected) and value["sha256"] == expected,
             "exact expected SHA-256")
    elif expected is not None:
        need(all(value[key] == expected[key] for key in ("bytes", "sha256")),
             "complete expected byte identity")
    return raw, {"identity": value, "physical": physical(after)}


def write_bytes(path, raw, mode=0o600):
    path = Path(path)
    need(type(raw) is bytes and not path.exists(), "fresh complete output")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    reread, fact = regular(path)
    need(reread == raw, "whole output readback")
    return fact


def write(path, value):
    return write_bytes(path, encode(value))


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw, fact = regular(path, expected)
        key = str(path)
        need(key not in self.rows or self.rows[key] == fact, "previous complete input changed")
        self.rows[key] = fact
        return raw

    def recheck(self):
        result = {}
        for path, before in self.rows.items():
            unused, after = regular(Path(path), before["identity"])
            need(before == after, "whole input and physical identity unchanged")
            result[path] = after
        return result

    def module(self, path, expected, name):
        path = Path(path)
        raw = self.bind(path, expected)
        module = types.ModuleType(name)
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        need(self.bind(path, expected) == raw, "module source unchanged after import")
        return module


def contract(expected_sha, inputs):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated CPython3.12 -I -S -B with assertions")
    raw = inputs.bind(HERE / "contract.json", expected_sha)
    value = decode(raw)
    need(value["schema"] == "heptatorch.main3908.unified-f64-mse-reduction-loan-native.v1"
         and value["opcode"] == 60200 and value["optimizer_opcodes"] == [60201, 60202]
         and value["profile"] == "main3908-unified-f64-mse-reduction-loan-native-v1" and value["wire_version"] == 1
         and value["strict_external_call_limit"] == 32768
         and value["packing_limits"] == {"functions":256,"blocks":2560,"instructions":8192}
         and value["packing_strategy"]["name"] == "preserve3997-all-homes-single-private-mutbuf-ABI-repair-v1"
         and value["packing_strategy"]["legacy_heuristic"]["applies_to_this_strategy"] is False,
         "exact own3997 unified contract and independent strategy; original hard bounds")
    return value
