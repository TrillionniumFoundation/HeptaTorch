"""Bind a fresh complete private census without replacing the original custodian."""
import hashlib
import json
from pathlib import Path
import stat

SCHEMA = "heptatorch.generator2350.default-ci.private-profile.v1"
CUSTODIAN = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path.absolute() and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "ordinary canonical complete private-profile input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(after), "stable whole private-profile bytes")
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def check(path, prefix=None, manifest=None):
    path = Path(path).resolve(strict=True)
    contract = json.loads(read(path))
    need(contract["schema"] == SCHEMA, "explicit fresh private CI profile")
    selected = Path(contract["prefix"]).resolve(strict=True)
    copied_path = Path(contract["copied_manifest"]["path"]).resolve(strict=True)
    need(prefix is None or Path(prefix).resolve(strict=True) == selected, "same actual selected private prefix")
    need(manifest is None or Path(manifest).resolve(strict=True) == copied_path, "same complete copied manifest")
    raw = read(copied_path)
    need(identity(raw) == {k: contract["copied_manifest"][k] for k in ("bytes", "sha256")},
         "entire pinned copied private population")
    copied = json.loads(raw)
    need(isinstance(copied, dict) and copied, "complete nonempty copied population")
    before_path = Path(contract["before_report"]["path"]).resolve(strict=True)
    before_raw = read(before_path)
    need(identity(before_raw) == {k: contract["before_report"][k] for k in ("bytes", "sha256")},
         "whole actual before-custody report")
    before = json.loads(before_raw)
    need(before == contract["complete_before_report"], "every field of the actual original custody report")
    need(before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and before["prefix"] == str(selected) and before["python"] == str(selected / "bin/python3.12")
         and before["wheel"]["sha256"] == WHEEL and before["wheel"]["bytes"] == 209530490
         and before["wheel_members"] == 12567 and before["wheel_member_bytes"] == 751277549
         and before["copied_manifest_sha256"] == identity(raw)["sha256"],
         "entire immutable official wheel and exact copied interpreter/dependency manifest")
    for name in ("complete_wheel_member_bytes_and_modes_verified", "original_immutable_member_and_installed_mode_predicates_used",
                 "pip_rewritten_RECORD_checked_as_copied_installation_metadata", "all_regular_files", "all_single_link",
                 "all_private_inodes_unique", "public_installation_not_reused"):
        need(before[name] is True, "original complete private predicate: " + name)
    need(before["native_executed"] is False and before["torch_executed"] is False,
         "custody is a complete physical reader, not a numerical result")
    need(before["installation_files"] == 12567 + before["copied_dependency_and_python_files"] + 1
         and before["installation_files"] == contract["installation_files"],
         "all fixed wheel members, all copied non-wheel files, and exactly one original lock")
    custodian = Path(contract["custodian"]["path"]).resolve(strict=True)
    need(identity(read(custodian)) == {k: contract["custodian"][k] for k in ("bytes", "sha256")}
         and contract["custodian"]["sha256"] == CUSTODIAN, "entire unchanged physical environment custodian")
    return dict(prefix=str(selected), installation_files=before["installation_files"],
        copied_dependency_and_python_files=before["copied_dependency_and_python_files"],
        before_report=identity(before_raw), copied_manifest=identity(raw),
        original_complete_byte_mode_and_inode_predicates_preserved=True)


def write(path, prefix, manifest, before_report, custodian):
    prefix, manifest, before_report, custodian = [Path(p).resolve(strict=True)
        for p in (prefix, manifest, before_report, custodian)]
    before = json.loads(read(before_report))
    value = dict(schema=SCHEMA, prefix=str(prefix),
        copied_manifest=dict(path=str(manifest), **identity(read(manifest))),
        before_report=dict(path=str(before_report), **identity(read(before_report))),
        custodian=dict(path=str(custodian), **identity(read(custodian))),
        complete_before_report=before, installation_files=before["installation_files"],
        historical_desktop_17482_population_not_assumed=True)
    path = Path(path)
    need(not path.exists(), "fresh complete private context")
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    return check(path, prefix, manifest)
