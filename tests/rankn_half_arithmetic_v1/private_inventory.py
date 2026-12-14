"""Complete private-installation inventories, with counts derived from anchored members."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat

ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ENVIRONMENT = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate complete inventory keys")
        result[key] = value
    return result


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite inventory number")))


def relative(name):
    need(isinstance(name, str) and name and "\\" not in name, "ordinary relative inventory name")
    path = PurePosixPath(name)
    need(bool(path.parts) and not path.is_absolute() and str(path) == name and ".." not in path.parts,
         "normalized contained inventory name")
    return path.parts


def wheel_members(repository):
    raw = (repository / "compatibility/pytorch-official-wheel-members.json").read_bytes()
    need(sha(raw) == ANCHOR, "entire fixed independent wheel member anchor")
    anchor = document(raw)
    need(anchor["wheel"]["sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
         and anchor["wheel"]["bytes"] == 209530490
         and anchor["member_count"] == len(anchor["members"]) == 13337
         and anchor["file_count"] == 12568 and anchor["directory_count"] == 769,
         "complete original official wheel population")
    original_record = anchor["captured_core_members"]["original-wheel-RECORD"]
    result = {}
    for name, row in anchor["members"].items():
        if row["kind"] != "file" or name == original_record:
            continue
        parts = relative(name)
        if parts[0].endswith(".data"):
            need(len(parts) >= 3, "complete wheel installation scheme")
            base = {"purelib": "lib/python3.12/site-packages", "platlib": "lib/python3.12/site-packages",
                    "scripts": "bin", "headers": "include", "data": ""}[parts[1]]
            target = str(PurePosixPath(base).joinpath(*parts[2:]))
        else:
            target = str(PurePosixPath("lib/python3.12/site-packages").joinpath(*parts))
        need(target not in result, "unique mapped immutable wheel member")
        result[target] = dict(bytes=row["bytes"], sha256=row["sha256"], mode=row["mode"] & ~0o022)
    need(len(result) == 12567 and sum(row["bytes"] for row in result.values()) == 751277549,
         "unchanged complete immutable wheel bytes and modes")
    return result


def copied_members(raw):
    result = document(raw)
    need(type(result) is dict and result, "complete copied dependency manifest")
    for name, row in result.items():
        relative(name)
        need(type(row) is dict and {"bytes", "sha256", "mode", "source_device", "source_inode"} <= row.keys(),
             "copied source has complete bytes, digest, mode and source identity")
        need(type(row["bytes"]) is int and row["bytes"] >= 0
             and isinstance(row["sha256"], str) and re.fullmatch("[0-9a-f]{64}", row["sha256"])
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777
             and type(row["source_device"]) is int and row["source_device"] >= 0
             and type(row["source_inode"]) is int and row["source_inode"] > 0,
             "well-formed complete copied source identity")
    return result


def validate(record, copied_raw, environment, repository):
    wheel = wheel_members(repository)
    copied = copied_members(copied_raw)
    expected = set(wheel) | set(copied) | {"strict-oracle.lock"}
    need(record["schema"] == "heptatorch.private-reference-inventory.v1"
         and record["prefix"] == environment["prefix"]
         and record["wheel_anchor_sha256"] == ANCHOR
         and record["copied_manifest_sha256"] == sha(copied_raw),
         "original prefix and entire independent input inventories")
    need(isinstance(record["prefix"], str) and PurePosixPath(record["prefix"]).is_absolute()
         and str(PurePosixPath(record["prefix"])) == record["prefix"], "ordinary absolute private prefix")
    need(set(record["files"]) == expected, "exact complete installed set; no missing or unexplained files")
    seen = set()
    for name, actual in record["files"].items():
        relative(name)
        need(set(actual) == {"bytes", "sha256", "mode", "device", "inode", "links", "mtime_ns", "ctime_ns"},
             "complete original private file observation")
        need(type(actual["bytes"]) is int and actual["bytes"] >= 0
             and isinstance(actual["sha256"], str) and re.fullmatch("[0-9a-f]{64}", actual["sha256"])
             and type(actual["mode"]) is int and 0 <= actual["mode"] <= 0o7777
             and type(actual["device"]) is int and actual["device"] >= 0
             and type(actual["inode"]) is int and actual["inode"] > 0
             and type(actual["links"]) is int and actual["links"] == 1
             and type(actual["mtime_ns"]) is int and type(actual["ctime_ns"]) is int,
             "ordinary singly-linked complete file identity")
        inode = actual["device"], actual["inode"]
        need(inode not in seen, "all actual private file inodes are unique")
        seen.add(inode)
        need(not name.endswith((".pyc", ".pyo")), "no shadowing bytecode")
        if name in wheel:
            need(all(actual[key] == value for key, value in wheel[name].items()),
                 "every actual immutable wheel member has anchored bytes and installed mode")
        if name in copied:
            source = copied[name]
            need(inode != (source["source_device"], source["source_inode"]), "private file is independent of public source")
            need(all(actual[key] == source[key] for key in ("bytes", "sha256", "mode")),
                 "every complete copied support file has original bytes and mode")
    counts = dict(wheel_members=len(wheel), wheel_member_bytes=sum(row["bytes"] for row in wheel.values()),
        copied_dependency_and_python_files=len(set(copied) - set(wheel)), installation_files=len(expected))
    need(counts["copied_dependency_and_python_files"] > 0
         and all(type(record["counts"][key]) is int and type(environment[key]) is int for key in counts)
         and record["counts"] == counts
         and all(environment[key] == value for key, value in counts.items()),
         "counts independently derived from complete wheel, copied and actual installed sets")
    inventory = sha(json.dumps(wheel, sort_keys=True, separators=(",", ":")).encode())
    need(environment["wheel_member_inventory_sha256"] == inventory
         and environment["copied_manifest_sha256"] == sha(copied_raw)
         and environment["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and environment["original_custodian_sha256"] == CUSTODY
         and environment["original_wheel_anchor_sha256"] == ANCHOR,
         "unchanged original full environment verifier agrees with independent complete sets")
    for flag in ("all_regular_files", "all_single_link", "all_private_inodes_unique", "public_installation_not_reused",
                 "complete_wheel_member_bytes_and_modes_verified", "original_immutable_member_and_installed_mode_predicates_used"):
        need(environment[flag] is True, "original full environment predicate " + flag)
    return counts


def capture(prefix, copied_raw, environment, repository):
    prefix = prefix.resolve(strict=True)
    wheel, copied = wheel_members(repository), copied_members(copied_raw)
    files = {}
    for directory, subdirs, names in os.walk(prefix):
        need(not any((Path(directory) / name).is_symlink() for name in subdirs), "ordinary private directories")
        for name in names:
            path = Path(directory) / name
            before = path.lstat()
            need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary private file")
            state = hashlib.sha256()
            with path.open("rb") as stream:
                while block := stream.read(1 << 20):
                    state.update(block)
            after = path.lstat()
            identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_nlink, s.st_mtime_ns, s.st_ctime_ns)
            need(identity(before) == identity(after), "entire installed file stable during physical observation")
            files[str(path.relative_to(prefix))] = dict(bytes=after.st_size, sha256=state.hexdigest(),
                mode=stat.S_IMODE(after.st_mode), device=after.st_dev, inode=after.st_ino,
                links=after.st_nlink, mtime_ns=after.st_mtime_ns, ctime_ns=after.st_ctime_ns)
    record = dict(schema="heptatorch.private-reference-inventory.v1", prefix=str(prefix),
        wheel_anchor_sha256=ANCHOR, copied_manifest_sha256=sha(copied_raw), files=files,
        counts=dict(wheel_members=len(wheel), wheel_member_bytes=sum(row["bytes"] for row in wheel.values()),
            copied_dependency_and_python_files=len(set(copied) - set(wheel)),
            installation_files=len(set(wheel) | set(copied) | {"strict-oracle.lock"})))
    validate(record, copied_raw, environment, repository)
    return record
