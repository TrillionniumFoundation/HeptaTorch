"""Explicit I64 Heaviside client variant over a verified existing HIA profile."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types
import uuid

SOURCE_PROFILE = "operator-inputs-gc-775ed"
CLIENT_VARIANT = "i64-heaviside-v1"
INSTALL_SCHEMA = "heptatorch.explicit-heaviside-client-variant.installation.v1"
READ_SCHEMA = "heptatorch.explicit-heaviside-client-variant.readback.v1"
READ_STATUS = "PASS_COMPLETE_HEAVISIDE_CLIENT_VARIANT_BINDING_ONLY"
PACKAGE_FILES = ("__init__.py", "_variant.py")
PINNED = {
    "base_installer": {
        "path": "tools/current_operator_profile_v1/install_python.py",
        "blob_sha": "4a010284f7d72ea58ce0c348d880c3ee64daac40",
        "bytes": 7977,
        "sha256": "a91159a344f25c56d23e529d85f3bf6a79863474c752e55d6d22cf1ade85cf57"
    },
    "base_programs": {
        "__init__.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/__init__.py",
            "blob_sha": "4fd98805290cde24ecb79701d8fc679e8be89b99",
            "bytes": 142,
            "sha256": "0469adab3d17adc8869c07c96f0605c7f51a616ae805b196b1a36c497228c594"
        },
        "_client.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py",
            "blob_sha": "9043a66add6b1e6d1914ac67d8d52fe368e39f14",
            "bytes": 11423,
            "sha256": "646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"
        },
        "_profile.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_profile.py",
            "blob_sha": "0683507695965f85202b03ce44cbdc182b013479",
            "bytes": 11190,
            "sha256": "31708e90a7c0e3632602df8892d89ca0cc0b8e0281825c37d23d72214635a459"
        }
    },
    "delta": {
        "path": "continuation/public_heaviside_i64_v1/client-delta.json",
        "blob_sha": "66a72eef0355fe1257d3df5d18dd865c474c7f0a",
        "bytes": 19525,
        "sha256": "2d635db329385e3a3e4f853deecfc2e07dfd4af3bcc3c3888a077d16df5076d9"
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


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


def _profiles(source_profile, client_variant):
    need(type(source_profile) is str and source_profile == SOURCE_PROFILE
         and type(client_variant) is str and client_variant == CLIENT_VARIANT,
         "explicit fixed source profile and client variant")


@contextlib.contextmanager
def _base_binding(base_installation):
    """Execute the unchanged complete base reader through its fixed package."""
    base = _directory(base_installation, "original base installation")
    marker = _regular(base / "INSTALLATION.json", 1 << 20)
    declared = _json(marker)
    need(declared["schema"] == "heptatorch.explicit-operator-profile.python-installation.v1"
         and declared["profile"] == SOURCE_PROFILE
         and declared["installation_root"] == str(base),
         "original exact base installation declaration")
    repository = _directory(declared["repository"], "original source repository")
    need(str(repository) == declared["repository"], "original canonical repository location")
    installer_pin = PINNED["base_installer"]
    installer_path = repository / installer_pin["path"]
    raw = _pinned(installer_path, installer_pin)
    name = "_heptatorch_variant_base_installer_" + uuid.uuid4().hex
    need(name not in sys.modules, "fresh original base installer module")
    module = types.ModuleType(name)
    module.__file__ = str(installer_path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(installer_path), "exec", dont_inherit=True, optimize=0),
             module.__dict__)
        need(_same(module.PROGRAMS, PINNED["base_programs"]),
             "unchanged original three-program base loader contract")
        programs = {filename: _pinned(base / "heptatorch_profiles" / filename, pin)
                    for filename, pin in PINNED["base_programs"].items()}
        with module.package_from_complete_bytes(repository, programs) as package:
            B = sys.modules[package.__name__ + "._profile"]
            C = sys.modules[package.__name__ + "._client"]
            original, checked_repository, profile_root, installed = B._installation(base)
            need(_same(original, declared) and checked_repository == repository,
                 "entire original base installation admitted by unchanged helper")
            current, current_raw = B._read_full_profile(repository, profile_root)
            need(B._same(installed, current),
                 "entire current base profile equals original installation readback")
            binary, client_root, client14 = B._validate_binding(current, profile_root)
            before14 = {path: B._pinned(client14[path]["path"], client14[path])
                        for path in C.AFTER}
            C.checked_client_sources(before14)
            B._pinned(binary["path"], binary)
            need(_regular(base / "INSTALLATION.json", 1 << 20) == marker,
                 "original base marker remains whole and stable")
            yield dict(base=base, marker=marker, repository=repository,
                       profile_root=profile_root, B=B, C=C, binary=binary,
                       before14=before14, readback=current, readback_raw=current_raw)
    finally:
        need(sys.modules.get(name) is module, "same original base installer module")
        del sys.modules[name]


def _derive_variant(binding, variant_repository):
    """Replay all three complete file deltas and their exact inverses."""
    delta_pin = PINNED["delta"]
    delta = _json(_pinned(variant_repository / delta_pin["path"], delta_pin))
    need(delta["schema"] == "heptatorch.public-heaviside-i64.complete-client-delta.v1"
         and delta["HIA_source_changed"] is False
         and delta["baseline_optional_profile14_changed"] is False,
         "fixed client-only Heaviside delta")
    before14 = binding["before14"]
    before_ids = {name: identity(raw) for name, raw in before14.items()}
    need(_same(before_ids, delta["before_client14"])
         and set(before14) == set(delta["after_client14"]) and len(before14) == 14,
         "complete original14 and complete target14")
    expected_changed = {
        "heptatorch/__init__.py", "heptatorch/_functional_binary.py", "heptatorch/_tensor.py"}
    need(type(delta["routes"]) is list and len(delta["routes"]) == 3
         and {row["path"] for row in delta["routes"]} == expected_changed
         and set(delta["changed_files"]) == expected_changed
         and set(delta["unchanged_files"]) == set(before14) - expected_changed,
         "exact three changed and eleven unchanged client files")
    result, complete_routes = dict(before14), []
    for route in delta["routes"]:
        name = route["path"]
        before = before14[name]
        need(_same(_identity_only(route["before"]), identity(before)),
             "complete route predecessor " + name)
        after = _pinned(variant_repository / route["after"]["path"], route["after"])
        replacements = route["replacements"]
        need(type(replacements) is list and len(replacements) == 1,
             "one fixed complete insertion per changed file")
        forward = before
        for edit in replacements:
            need(type(edit) is dict and set(edit) == {"before", "after", "count"}
                 and type(edit["count"]) is int and edit["count"] == 1
                 and type(edit["before"]) is str and type(edit["after"]) is str
                 and edit["before"] and edit["after"] and edit["before"] != edit["after"],
                 "exact complete literal shape")
            old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
            need(forward.count(old) == 1, "one entire predecessor literal")
            forward = forward.replace(old, new, 1)
        need(forward == after, "entire independently loaded target equals derivation")
        inverse = after
        for edit in reversed(replacements):
            old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
            need(inverse.count(new) == 1, "one entire inverse literal")
            inverse = inverse.replace(new, old, 1)
        need(inverse == before, "entire inverse returns original base client")
        result[name] = after
        complete_routes.append(dict(path=name, before=identity(before), after=identity(after),
                                    full_forward_equal=True, full_inverse_equal=True))
    need(all(result[name] == before14[name] for name in set(before14) - expected_changed),
         "all eleven other client bodies unchanged")
    need(_same({name: identity(raw) for name, raw in result.items()}, delta["after_client14"])
         and sum(map(len, before14.values())) == delta["before_complete_bytes"] == 285643
         and sum(map(len, result.values())) == delta["after_complete_bytes"] == 286432
         and delta["added_bytes"] == 789,
         "all fourteen final bodies and exact789-byte extension")
    for name, raw in result.items():
        compile(raw, name, "exec", dont_inherit=True, optimize=0)
    return result, complete_routes


def _qualification(original):
    return dict(source_profile=SOURCE_PROFILE, source_profile_qualification=original,
                client_variant=CLIENT_VARIANT,
                native_numeric_qualification=False, full_PyTorch_qualification=False,
                prior_numeric_qualification_transferred=False)


def _program_sources(root):
    return {name: _regular(root / name, 1 << 20) for name in PACKAGE_FILES}


@contextlib.contextmanager
def _admit_variant(installation, source_profile, client_variant):
    _profiles(source_profile, client_variant)
    output = _directory(installation, "variant installation")
    marker_raw = _regular(output / "VARIANT.json", 1 << 20)
    marker = _json(marker_raw)
    need(set(marker) == {
        "schema", "source_profile", "client_variant", "installation_root",
        "base_installation_root", "base_installation_marker", "variant_repository",
        "client_delta", "programs", "complete_base_readback", "client14"},
        "exact variant installation fields")
    need(marker["schema"] == INSTALL_SCHEMA
         and marker["source_profile"] == SOURCE_PROFILE
         and marker["client_variant"] == CLIENT_VARIANT
         and marker["installation_root"] == str(output)
         and _same(marker["client_delta"], PINNED["delta"]),
         "fixed installed client variant")
    executing = _program_sources(Path(__file__).resolve(strict=True).parent)
    need(type(marker["programs"]) is dict and set(marker["programs"]) == set(PACKAGE_FILES),
         "complete installed variant Python roster")
    for name in PACKAGE_FILES:
        need(_same(identity(executing[name]), _identity_only(marker["programs"][name])),
             "executing variant loader matches installation")
        _pinned(output / "heptatorch_variants" / name, marker["programs"][name])
    repository = _directory(marker["variant_repository"], "fixed variant source repository")
    need(str(repository) == marker["variant_repository"], "canonical variant source repository")
    base = _directory(marker["base_installation_root"], "fixed original base installation")
    need(str(base) == marker["base_installation_root"]
         and marker["base_installation_marker"]["path"] == str(base / "INSTALLATION.json"),
         "exact original base marker location")
    _pinned(base / "INSTALLATION.json", marker["base_installation_marker"])
    with _base_binding(base) as binding:
        need(_same(identity(binding["marker"]), _identity_only(marker["base_installation_marker"])),
             "unchanged complete original base marker")
        frozen_pin = marker["complete_base_readback"]
        need(frozen_pin["path"] == "base-profile-readback.json",
             "complete saved base reader member")
        frozen = _json(_pinned(output / frozen_pin["path"], frozen_pin))
        need(_same(frozen, binding["readback"]),
             "entire current base profile equals variant install-time readback")
        after14, routes = _derive_variant(binding, repository)
        client_root = output / "client14"
        need(set(marker["client14"]) == set(after14), "entire installed client14 roster")
        observed = set()
        for path in client_root.rglob("*"):
            need(not path.is_symlink(), "variant client tree has no symbolic links")
            if path.is_file():
                observed.add(path.relative_to(client_root).as_posix())
            else:
                need(path.is_dir(), "variant client tree has only regular members")
        need(observed == set(after14), "exact fourteen physical client members")
        for name, raw in after14.items():
            pin = marker["client14"][name]
            need(pin["path"] == str(client_root / name)
                 and _same(_identity_only(pin), identity(raw))
                 and _pinned(client_root / name, pin) == raw,
                 "whole installed derived client " + name)
        need(_regular(output / "VARIANT.json", 1 << 20) == marker_raw,
             "whole variant marker stable after complete admission")
        result = dict(
            schema=READ_SCHEMA, status=READ_STATUS, source_profile=SOURCE_PROFILE,
            profile=SOURCE_PROFILE, client_variant=CLIENT_VARIANT,
            installation_root=str(output), base_installation_root=str(base),
            variant_repository=str(repository), client_root=str(client_root),
            binary=dict(binding["binary"]), complete_client14=marker["client14"],
            client_delta=PINNED["delta"], complete_literal_routes=routes,
            source_profile_readback=dict(path=str(output / frozen_pin["path"]),
                                         **identity(_encode(binding["readback"])),
                                         value=binding["readback"]),
            qualification=_qualification(binding["readback"]["qualification"]))
        need(_same(_json(_encode(result)), result), "stable complete JSON variant readback")
        yield binding, after14, client_root, result


def read_variant(installation, *, source_profile=SOURCE_PROFILE, client_variant=CLIENT_VARIANT):
    """Completely re-read the existing build and the derived client installation."""
    with _admit_variant(installation, source_profile, client_variant) as (_, _, _, result):
        return result


@contextlib.contextmanager
def open_variant(installation, *, source_profile=SOURCE_PROFILE, client_variant=CLIENT_VARIANT):
    """Open one exact14 variant; the original source profile stays unchanged."""
    with _admit_variant(installation, source_profile, client_variant) as (
            binding, raw14, client_root, result):
        C = binding["C"]
        name = "_heptatorch_i64_heaviside_" + uuid.uuid4().hex
        with C.import_client(raw14, client_root, name) as api:
            class Variant(C._BoundProfile):
                @property
                def source_profile(self):
                    return SOURCE_PROFILE
                @property
                def client_variant(self):
                    return CLIENT_VARIANT
            bound = Variant(api, result["binary"], result["qualification"])
            try:
                yield bound
            except BaseException:
                bound._finish(*sys.exc_info())
                raise
            else:
                bound._finish(None, None, None)


def install_variant(base_installation, variant_repository, output, *,
                    source_profile=SOURCE_PROFILE, client_variant=CLIENT_VARIANT):
    _profiles(source_profile, client_variant)
    base = _directory(base_installation, "original base installation")
    repository = _directory(variant_repository, "variant source repository")
    requested = Path(output).expanduser()
    output = requested.parent.resolve(strict=True) / requested.name
    need(not output.exists() and not output.is_symlink(),
         "fresh independent variant installation")
    need(not output.is_relative_to(base) and not base.is_relative_to(output),
         "variant installation must not alter the base installation")
    programs = _program_sources(Path(__file__).resolve(strict=True).parent)
    with _base_binding(base) as binding:
        need(not output.is_relative_to(binding["profile_root"])
             and not binding["profile_root"].is_relative_to(output),
             "variant installation must not alter the original build output")
        after14, routes = _derive_variant(binding, repository)
        output.mkdir(mode=0o755)
        package_root = output / "heptatorch_variants"
        package_root.mkdir()
        for name, raw in programs.items():
            with (package_root / name).open("xb") as stream:
                stream.write(raw)
        client_root = output / "client14"
        (client_root / "heptatorch").mkdir(parents=True)
        for name, raw in after14.items():
            with (client_root / name).open("xb") as stream:
                stream.write(raw)
        base_raw = binding["readback_raw"]
        need(len(base_raw) <= 64 << 20, "complete base readback within original bound")
        with (output / "base-profile-readback.json").open("xb") as stream:
            stream.write(base_raw)
        marker = dict(
            schema=INSTALL_SCHEMA, source_profile=SOURCE_PROFILE, client_variant=CLIENT_VARIANT,
            installation_root=str(output), base_installation_root=str(base),
            base_installation_marker=dict(path=str(base / "INSTALLATION.json"),
                                          **identity(binding["marker"])),
            variant_repository=str(repository), client_delta=PINNED["delta"],
            programs={name: identity(raw) for name, raw in programs.items()},
            complete_base_readback=dict(path="base-profile-readback.json", **identity(base_raw)),
            client14={name: dict(path=str(client_root / name), **identity(raw))
                      for name, raw in after14.items()})
        with (output / "VARIANT.json").open("xb") as stream:
            stream.write(_encode(marker))
    # Reopening repeats complete build admission and actually imports all14.
    # Only calling the inherited session factory starts a native process.
    with open_variant(output, source_profile=source_profile, client_variant=client_variant) as bound:
        need(callable(bound.api.heaviside) and callable(bound.api.Tensor.heaviside),
             "both actual derived public Heaviside entries are installed")
        return dict(schema="heptatorch.explicit-heaviside-client-variant.install-result.v1",
                    status="PASS_COMPLETE_HEAVISIDE_VARIANT_INSTALLATION_ONLY",
                    installation_root=str(output), source_profile=SOURCE_PROFILE,
                    client_variant=CLIENT_VARIANT, binary=bound.binary,
                    client_files=14, complete_client_bytes=286432,
                    complete_literal_routes=routes, qualification=bound.qualification,
                    native_process_started_by_installer=False)
