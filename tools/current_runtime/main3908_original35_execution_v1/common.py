#!/usr/bin/env python3
"""Fixed-input and complete physical custody for the original35 execution entry."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
NS = "tools/current_runtime/main3908_original35_execution_v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(value, message):
    if not value:
        raise ValueError("original35 execution: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON token: " + value)
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs, parse_constant=invalid)


def regular(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path
         and path.is_file() and not path.is_symlink(), "canonical regular input: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "unique ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    old, new = ({key:getattr(row,key) for key in FIELDS} for row in (before,after))
    need(old == new and len(raw) == before.st_size, "complete stable seven-field physical input")
    return raw, {"identity":identity(raw), "physical":old, "mode":stat.S_IMODE(before.st_mode)}


def relative(root, name):
    part = PurePosixPath(name)
    need(type(name) is str and str(part) == name and not part.is_absolute()
         and part.parts and all(x not in ("", ".", "..") for x in part.parts)
         and "\\" not in name, "canonical relative fixed path")
    root = Path(root)
    need(root.is_absolute() and root.resolve(strict=True) == root, "canonical root")
    result = root
    for item in part.parts:
        result = result / item
        need(not result.is_symlink(), "no symbolic path component")
    return result


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        raw, row = regular(Path(path))
        if type(expected) is str:
            need(row["identity"]["sha256"] == expected, "whole expected SHA: " + str(path))
        elif expected is not None:
            need(type(expected) is dict and row["identity"] ==
                 {key:expected[key] for key in ("bytes", "sha256")}, "whole fixed input: " + str(path))
            if "blob_sha" in expected:
                need(git_blob(raw) == expected["blob_sha"], "complete Git blob identity")
            if "mode" in expected:
                need(row["mode"] == expected["mode"], "complete fixed file mode")
        name = str(path)
        if name in self.rows:
            need(self.rows[name] == row, "previously bound physical input changed")
        self.rows[name] = row
        return raw

    def recheck(self):
        result = {}
        for name, expected in self.rows.items():
            unused, actual = regular(Path(name))
            need(actual == expected, "complete final physical input changed: " + name)
            result[name] = actual
        return result


def write(path, raw):
    need(type(raw) is bytes, "write entire bytes")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    need(not path.exists() and not path.is_symlink(), "fresh output: " + str(path))
    with path.open("xb") as handle:
        handle.write(raw)
    returned, fact = regular(path)
    need(returned == raw, "entire output readback")
    return fact


def report(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
    fact = write(path, raw)
    if len(raw) > 900000:
        parts = []
        for index, offset in enumerate(range(0, len(raw), 900000)):
            piece = raw[offset:offset + 900000]
            name = path.name + ".parts/part-%04d.json" % index
            part = Path(path).parent / name
            observed = write(part, piece)
            parts.append({"index":index, "byte_offset":offset, "path":name, **observed["identity"]})
        index_raw = (json.dumps({"whole":identity(raw), "parts":parts,
              "original_whole_preserved":True, "storage_parts_are_not_transport_streams":True},
              sort_keys=True, indent=2) + "\n").encode("ascii")
        write(Path(str(path) + ".index.json"), index_raw)
    return fact


def module(path, pin, inputs, name):
    raw = inputs.bind(path, pin)
    loaded = types.ModuleType(name)
    loaded.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), loaded.__dict__)
    return loaded


def isolated():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and not sys.flags.optimize and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with all original assertions")


def contract(repository, expected_sha, inputs):
    isolated()
    filename = relative(repository, NS + "/contract.json")
    raw = inputs.bind(filename, expected_sha)
    spec = decode(raw)
    need(spec["schema"] == "heptatorch.main3908.original35.execution-contract.v1"
         and spec["candidate_profile"] == "main3908"
         and spec["candidate_source"] == {"bytes":12839315,
              "sha256":"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}
         and spec["candidate_image"] == {"bytes":14401536,
              "sha256":"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"}
         and spec["candidate_units"] == 64 and spec["candidate_calls"] == 43583
         and spec["candidate_actual_relocations"] == 32732
         and spec["original_comparisons"] == 16365 and spec["original_groups"] == 35
         and spec["separate_F64_view_comparisons"] == 1124
         and spec["separate_F64_view_sessions"] == 1175,
         "one exact original3908 candidate and complete numerical obligations")
    for name, pin in spec["execution_sources"].items():
        inputs.bind(relative(repository, NS + "/" + name), pin)
    return raw, spec


def enabled(spec):
    need(spec["execution_enabled"] is True and spec["actual_source_activation"] is not None,
         "both complete source receipts and explicit activation are required")
    need(spec["application_side"] == "a" and spec["complete_original_double_cold_required"] is True,
         "one explicitly selected image; both original cold builds remain mandatory")
    need(spec["other_side_numerical_qualification_claimed"] is False,
         "no unexecuted second-side numerical qualification")
