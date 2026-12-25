"""Open the exact operator775 HIA executable from an installed wheel.

The original build is revalidated before export. At runtime only wheel members
are read; original repository and build paths are retained as provenance.
"""
import contextlib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import stat
import struct
import sys

from . import _client as C

PROFILE = "operator-inputs-gc-775ed"
PACKAGE = "heptatorch_bundled"
MANIFEST_SCHEMA = "heptatorch.operator775.portable-wheel-manifest.v1"
ORIGIN_SCHEMA = "heptatorch.operator-inputs-gc-profile.readback.v1"
ORIGIN_STATUS = "PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"
CLIENT_PROGRAM = {
    "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py",
    "blob_sha": "9043a66add6b1e6d1914ac67d8d52fe368e39f14",
    "bytes": 11423,
    "sha256": "646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"
}
SOURCE_RUNTIME = {
    "blob_sha": "775ed658a4e089c07c87319302018fee264f2f42",
    "bytes": 14696970,
    "sha256": "7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c"
}
PROGRAMS = ("__init__.py", "_runtime.py", "_client.py")
LIMIT = 96 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def parse(raw):
    def unique(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON object key")
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError("nonfinite JSON constant")
    result = json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)
    need(type(result) is dict, "complete JSON object")
    return result


def only(pin):
    need(type(pin) is dict and type(pin.get("bytes")) is int and pin["bytes"] > 0,
         "positive complete file identity")
    for field, width in (("blob_sha", 40), ("sha256", 64)):
        value = pin[field]
        need(type(value) is str and len(value) == width
             and all(c in "0123456789abcdef" for c in value),
             "complete lowercase " + field)
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def relative(root, member):
    need(type(member) is str and member and "\\" not in member, "relative wheel member")
    path = PurePosixPath(member)
    need(not path.is_absolute() and str(path) == member
         and ".." not in path.parts and "." not in path.parts, "normalized wheel member")
    return root.joinpath(*path.parts)


def read_file(path, expected=None, limit=LIMIT):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size <= limit,
         "complete installed regular file: " + str(path))
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, k) == getattr(opened, k) for k in fields),
             "same opened wheel member")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and len(raw) <= limit
         and all(getattr(before, k) == getattr(after, k) == getattr(final, k) for k in fields),
         "whole stable wheel member")
    if expected is not None:
        need(same(identity(raw), only(expected)), "whole installed member identity: " + str(path))
    return raw


def inspect_members(root, read_member):
    """Validate complete package bytes without following any original path."""
    marker_raw = read_member("BUNDLE.json", None)
    marker = parse(marker_raw)
    need(set(marker) == {"schema", "profile", "source_runtime", "platform", "files",
                         "binary", "client14", "origin", "qualification"},
         "exact portable manifest fields")
    need(marker["schema"] == MANIFEST_SCHEMA and marker["profile"] == PROFILE
         and same(marker["source_runtime"], SOURCE_RUNTIME)
         and marker["platform"] == dict(system="linux", machine="x86_64",
                                        implementation="cpython", python=[3, 12]),
         "fixed source profile and portable target")
    expected_names = set(PROGRAMS) | {"bin/heptatorch", "ORIGIN.json"}
    expected_names.update("client14/" + name for name in C.AFTER)
    files = marker["files"]
    need(type(files) is dict and set(files) == expected_names, "exact19 portable content members")
    bodies = {name: read_member(name, files[name]) for name in sorted(files)}
    need(same(identity(bodies["_client.py"]), only(CLIENT_PROGRAM)),
         "unchanged original complete client loader")
    need(marker["origin"] == "ORIGIN.json" and marker["binary"] == "bin/heptatorch"
         and same(marker["client14"], C.AFTER), "fixed complete binary and fourteen clients")
    origin = parse(bodies["ORIGIN.json"])
    need(origin["schema"] == ORIGIN_SCHEMA and origin["status"] == ORIGIN_STATUS
         and origin["profile"] == PROFILE and same(origin["source_runtime"], SOURCE_RUNTIME)
         and origin["units"] == 53 and origin["external_calls"] == 22463
         and origin["actual_HIA_compilation"] is True
         and origin["all45_original_objects_exact_each"] is True
         and origin["all108_tool_processes_stopped"] is True
         and origin["all114_product_instances_read"] is True
         and origin["all57_products_equal"] is True, "complete original successful build readback")
    need(same(identity(bodies["bin/heptatorch"]), only(origin["binary"])),
         "packaged executable equals the original fully read build")
    need(set(origin["complete_client14"]) == set(C.AFTER), "entire original client roster")
    raw14 = {}
    for name, pin in C.AFTER.items():
        body = bodies["client14/" + name]
        need(same(identity(body), pin) and same(only(origin["complete_client14"][name]), pin),
             "whole original client member " + name)
        raw14[name] = body
    C.checked_client_sources(raw14)
    image = bodies["bin/heptatorch"]
    need(len(image) >= 64 and image[:7] == b"\x7fELF\x02\x01\x01"
         and struct.unpack_from("<HH", image, 16) == (2, 62),
         "original Linux x86_64 ELF executable")
    qualification = dict(
        original_profile_qualification=origin["qualification"],
        original_profile_readback_retained=True,
        original_filesystem_revalidated_at_export=True,
        original_filesystem_accessed_at_open=False,
        relocated_native_execution_qualified=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
    need(same(marker["qualification"], qualification),
         "explicit package qualification and original build boundary")
    result = dict(
        schema="heptatorch.operator775.portable-wheel-readback.v1",
        status="PASS_COMPLETE_INSTALLED_OPERATOR775_CONTENTS_ONLY",
        profile=PROFILE, package_root=str(root), manifest=identity(marker_raw),
        source_runtime=SOURCE_RUNTIME, complete_members={name: identity(body) for name, body in bodies.items()},
        binary=dict(path=str(root / "bin/heptatorch"), **identity(image)),
        client_root=str(root / "client14"), client_files=14,
        origin_readback=identity(bodies["ORIGIN.json"]), qualification=qualification)
    return result, raw14


def _inspect(installation=None, profile=PROFILE):
    need(profile == PROFILE and type(profile) is str, "explicit supported wheel profile")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "wheel currently targets CPython3.12 Linux x86_64")
    root = Path(__file__).resolve(strict=True).parent
    if installation is not None:
        selected = Path(installation).expanduser().resolve(strict=True)
        need(root == selected / PACKAGE, "package belongs to the selected installation")
    result, raw14 = inspect_members(root, lambda name, pin: read_file(relative(root, name), pin))
    need(os.access(root / "bin/heptatorch", os.X_OK), "installed native executable permission")
    return result, raw14


def inspect_bundle(installation=None, *, profile=PROFILE):
    result, _ = _inspect(installation, profile)
    return result


@contextlib.contextmanager
def open_bundle(installation=None, *, profile=PROFILE):
    """Load original clients and start sessions only through their original factory."""
    result, raw14 = _inspect(installation, profile)
    with C.open_checked_client(raw14, Path(result["client_root"]), result["binary"],
                               result["qualification"]) as bound:
        yield bound
