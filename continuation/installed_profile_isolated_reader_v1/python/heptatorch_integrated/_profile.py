"""Install and reopen one exact, explicitly selected HIA build profile."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import uuid

from ._client import AFTER, PROFILE, identity, need, open_checked_client
from . import _isolated_reader

# Filled only from the frozen portable producer's complete source contract.
READER = {
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
}
INPUT = {
    "path": "continuation/integrated_root_seed_profile_v1/input.json",
    "blob_sha": "e76afc035407fe730a994985db8dc502dd8d6b36",
    "bytes": 141269,
    "sha256": "eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"
}
READER_SCHEMA = "heptatorch.integrated-operator-profile.readback.v1"
READER_STATUS = "PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"
READBACK_LIMIT = 64 << 20
INSTALL_SCHEMA = "heptatorch.integrated-operator-profile.python-installation.v1"
PACKAGE_FILES = ("__init__.py", "_client.py", "_profile.py", "_isolated_reader.py", "_supervisor.py")
ISOLATED_READER = {
    "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_isolated_reader.py",
    "blob_sha": "d0f457187000086a2c7ec6feb90489b999f87d96",
    "bytes": 18305,
    "sha256": "3ce7b7199526e8a79210f2ba5e479b662fc1a5b23147f5cd12608db5df1eb425"
}


def _same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (all(type(key) is str for key in left)
                and set(left) == set(right)
                and all(_same(left[key], right[key]) for key in left))
    if type(left) is list:
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    if type(left) in (str, int, bool, float, type(None)):
        return left == right
    return False


def _encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _identity_only(pin):
    need(type(pin) is dict and set(pin) in (
        {"blob_sha", "bytes", "sha256"}, {"path", "blob_sha", "bytes", "sha256"}),
        "complete file identity")
    need(type(pin["bytes"]) is int and pin["bytes"] > 0,
         "positive exact integer file size")
    for key, width in (("blob_sha", 40), ("sha256", 64)):
        value = pin[key]
        need(type(value) is str and len(value) == width
             and all(character in "0123456789abcdef" for character in value),
             "complete lowercase " + key)
    return {name: pin[name] for name in ("blob_sha", "bytes", "sha256")}


def _directory(value, label):
    root = Path(value).expanduser().resolve(strict=True)
    need(root.is_dir(), label + " is a complete existing directory")
    return root


def _regular(path, limit):
    need(type(limit) is int and limit > 0, "positive complete file bound")
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size <= limit,
         "regular complete file within bound: " + str(path))
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
             == (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns),
             "same opened complete file: " + str(path))
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_mode")
    need(len(raw) <= limit and len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) == getattr(final, key)
                 for key in fields),
         "whole stable regular file: " + str(path))
    return raw


def _pinned(path, pin):
    expected = _identity_only(pin)
    raw = _regular(path, expected["bytes"])
    need(_same(identity(raw), expected), "whole pinned file: " + str(path))
    return raw


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON object key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    need(type(value) is dict, "complete JSON object")
    return value


def _within(root, value, label):
    need(type(value) is str and Path(value).is_absolute(), label + " absolute path")
    path = Path(value)
    need(path == path.resolve(strict=True) and path.is_relative_to(root),
         label + " canonical path inside selected profile")
    return path


def _reader_input(repository):
    need(type(READER) is dict and type(INPUT) is dict, "frozen portable producer contract")
    for pin in (READER, INPUT):
        need(type(pin.get("path")) is str and not Path(pin["path"]).is_absolute()
             and ".." not in Path(pin["path"]).parts, "fixed repository source path")
    program_path, input_path = repository / READER["path"], repository / INPUT["path"]
    program = _pinned(program_path, READER)
    _pinned(input_path, INPUT)
    return program_path, program, input_path


def _read_full_profile(repository, profile_root):
    """Revalidate through the actual isolated child, retaining its complete proof."""
    _reader_input(repository)
    helper_path = Path(_isolated_reader.__file__).resolve(strict=True)
    _pinned(helper_path, ISOLATED_READER)
    result, raw = _isolated_reader.read_full_profile(repository, profile_root, ISOLATED_READER)
    need(len(raw) <= READBACK_LIMIT and raw == _encode(result),
         "complete isolated portable readback within original64MiB")
    frozen = _json(raw)
    need(_same(result, frozen), "complete portable reader JSON types are stable")
    need(frozen["repository"] == str(repository)
         and frozen["profile_root"] == str(profile_root),
         "complete reader retains the actual repository and profile roots")
    _validate_binding(frozen, profile_root)
    return frozen, raw


def _validate_binding(readback, profile_root):
    need(type(readback) is dict and readback["schema"] == READER_SCHEMA
         and readback["status"] == READER_STATUS and readback["profile"] == PROFILE,
         "complete successful fixed portable producer readback")
    binary = readback["binary"]
    _identity_only(binary)
    need(set(binary) == {"path", "blob_sha", "bytes", "sha256"},
         "selected binary absolute path and complete identity")
    _within(profile_root, binary["path"], "selected native executable")
    client_root = _within(profile_root, readback["client_root"], "selected client root")
    need(client_root.is_dir(), "selected complete client root")
    client14 = readback["complete_client14"]
    need(type(client14) is dict and set(client14) == set(AFTER),
         "all fourteen fixed source files in complete profile readback")
    for name, expected in AFTER.items():
        row = client14[name]
        need(type(row) is dict and set(row) == {"path", "blob_sha", "bytes", "sha256"}
             and _same(_identity_only(row), expected),
             "fixed final client identity: " + name)
        path = _within(profile_root, row["path"], "complete client " + name)
        need(path == client_root / name, "exact client-root relative member: " + name)
    need(type(readback["qualification"]) is dict,
         "complete original finite qualification object")
    return binary, client_root, client14


def _package_sources(package_root):
    return {name: _regular(package_root / name, 1 << 20) for name in PACKAGE_FILES}


def _installation(root):
    installation = _json(_regular(root / "INSTALLATION.json", 1 << 20))
    need(set(installation) == {
        "schema", "profile", "installation_root", "repository", "profile_root", "retained_root",
        "reader", "input", "programs", "complete_install_readback"},
        "exact Python installation fields")
    need(installation["schema"] == INSTALL_SCHEMA and installation["profile"] == PROFILE
         and installation["installation_root"] == str(root),
         "fixed installation schema, profile and absolute location")
    need(_same(installation["reader"], READER) and _same(installation["input"], INPUT),
         "exact immutable portable reader and input binding")
    program_pins = installation["programs"]
    need(type(program_pins) is dict and set(program_pins) == set(PACKAGE_FILES),
         "complete installed Python program roster")
    executing = _package_sources(Path(__file__).resolve(strict=True).parent)
    for name in PACKAGE_FILES:
        need(_same(_identity_only(program_pins[name]), identity(executing[name])),
             "executing Python package matches this installation: " + name)
        _pinned(root / "heptatorch_integrated" / name, program_pins[name])
    repository = _directory(installation["repository"], "fixed source repository")
    profile_root = _directory(installation["profile_root"], "fixed build profile")
    need(str(repository) == installation["repository"]
         and str(profile_root) == installation["profile_root"],
         "installation retains original canonical source and profile roots")
    frozen_pin = installation["complete_install_readback"]
    need(type(frozen_pin) is dict and frozen_pin["path"] == "install-readback.json",
         "complete installation readback member")
    before = _json(_pinned(root / frozen_pin["path"], frozen_pin))
    retained_root = _directory(installation["retained_root"], "fixed retained source checkout")
    need(str(retained_root) == installation["retained_root"]
         == before["full_report"]["value"]["retained_root"],
         "original retained checkout remains at its complete producer-bound location")
    return installation, repository, profile_root, before


@contextlib.contextmanager
def open_profile(installation, *, profile=PROFILE):
    """Open a fully revalidated explicit profile without replacing heptatorch."""
    need(type(profile) is str and profile == PROFILE, "explicit supported profile")
    root = _directory(installation, "Python installation")
    saved, repository, profile_root, before = _installation(root)
    current, raw = _read_full_profile(repository, profile_root)
    need(_same(before, current), "entire install-time and current profile readbacks match")
    binary, client_root, client14 = _validate_binding(current, profile_root)
    raw14 = {name: _pinned(client14[name]["path"], client14[name]) for name in AFTER}
    _pinned(binary["path"], binary)
    primary = None
    try:
        with open_checked_client(raw14, client_root, binary, current["qualification"]) as bound:
            yield bound
    except BaseException as error:
        primary = error
        raise
    finally:
        # All original sessions have closed or aborted, and their private client
        # modules have unloaded, before this independent complete reread starts.
        try:
            after_saved, after_repository, after_root, after_install = _installation(root)
            need(_same(saved, after_saved) and after_repository == repository
                 and after_root == profile_root and _same(before, after_install),
                 "complete installation and roots unchanged after public context")
            after, after_raw = _read_full_profile(repository, profile_root)
            need(_same(current, after) and raw == after_raw,
                 "complete profile reread after all original session cleanup")
        except BaseException as retention:
            if primary is None:
                raise
            primary.add_note("post-context complete profile read: " + repr(retention))
            for note in getattr(retention, "__notes__", ()):
                primary.add_note("post-context reader evidence: " + note)
