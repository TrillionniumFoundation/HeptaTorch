"""Verify every fixed wheel member and the independent reference installation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import zipfile

WHEEL_SHA256 = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
WHEEL_BYTES = 209530490


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(path):
    state = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            state.update(block)
    return state.hexdigest()


def mapped(prefix, member):
    parts = PurePosixPath(member).parts
    need(parts and not member.startswith("/") and ".." not in parts, "ordinary wheel path")
    if parts[0].endswith(".data"):
        need(len(parts) >= 3, "complete wheel data scheme")
        base = {"purelib": prefix / "lib/python3.12/site-packages",
                "platlib": prefix / "lib/python3.12/site-packages",
                "scripts": prefix / "bin", "headers": prefix / "include",
                "data": prefix}[parts[1]]
        return base.joinpath(*parts[2:])
    return (prefix / "lib/python3.12/site-packages").joinpath(*parts)


def verify(prefix, wheel, copied_manifest):
    prefix, wheel, copied_manifest = (p.resolve(strict=True) for p in (prefix, wheel, copied_manifest))
    need(wheel.stat().st_size == WHEEL_BYTES and digest(wheel) == WHEEL_SHA256, "entire fixed wheel")
    copied = json.loads(copied_manifest.read_text())
    repository = Path(__file__).resolve().parents[2]
    custody_path = repository / "tests/pinned_reference_custody.py"
    custody_raw = custody_path.read_bytes()
    custody_sha = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
    need(hashlib.sha256(custody_raw).hexdigest() == custody_sha, "unchanged original custody predicates")
    spec = importlib.util.spec_from_file_location("copysign_original_custodian", custody_path)
    custody = importlib.util.module_from_spec(spec)
    exec(compile(custody_raw, str(custody_path), "exec"), custody.__dict__)

    def read_anchor_input(path, expected=None):
        selected = wheel if Path(path) == repository / custody.WHEEL_ARCHIVE_PATH else Path(path)
        raw = selected.read_bytes()
        need(expected is None or hashlib.sha256(raw).hexdigest() == expected,
             "exact original anchor input selected from private installation")
        return raw

    anchor = custody.wheel_anchor(repository, read_anchor_input)
    immutable = custody.immutable_members(anchor)
    members, mismatches = {}, []
    with zipfile.ZipFile(wheel) as archive:
        need(len(archive.namelist()) == len(set(archive.namelist())), "unique wheel members")
        for info in archive.infolist():
            if info.is_dir() or info.filename not in immutable:
                continue
            path = mapped(prefix, info.filename)
            need(path.is_relative_to(prefix), "wheel target belongs to private prefix")
            expected = hashlib.sha256()
            with archive.open(info) as stream:
                while block := stream.read(1 << 20):
                    expected.update(block)
            declared = immutable[info.filename]
            need(info.file_size == declared["bytes"] and expected.hexdigest() == declared["sha256"]
                 and stat.S_IMODE(info.external_attr >> 16) == declared["mode"],
                 "archive member equals entire original independent anchor")
            mode = custody.installed_mode(declared)
            wanted = dict(bytes=info.file_size, sha256=expected.hexdigest(), mode=mode)
            members[str(path.relative_to(prefix))] = wanted
            if not path.is_file() or path.is_symlink():
                mismatches.append(dict(member=info.filename, expected=wanted, actual="absent or symlink"))
                continue
            actual = dict(bytes=path.stat().st_size, sha256=digest(path), mode=stat.S_IMODE(path.stat().st_mode))
            if actual != wanted:
                mismatches.append(dict(member=info.filename, expected=wanted, actual=actual))
    need(not mismatches, ("whole fixed wheel member bytes/modes", mismatches[:20], len(mismatches)))
    need(len(members) == 12567 and sum(row["bytes"] for row in members.values()) == 751277549,
         "complete original 12,567-member wheel population")
    private_inodes, actual_files, dependency_files = set(), set(), 0
    for directory, subdirs, files in os.walk(prefix):
        need(not any((Path(directory) / name).is_symlink() for name in subdirs), "ordinary private directories")
        for name in files:
            path = Path(directory) / name
            current = path.lstat()
            need(stat.S_ISREG(current.st_mode) and (current.st_nlink == 1 or exact_current_wheel_alias(path, current)), "ordinary private file with only the four exact wheel aliases")
            inode = current.st_dev, current.st_ino
            need(inode not in private_inodes, "unique private file inode")
            private_inodes.add(inode)
            relative = str(path.relative_to(prefix))
            actual_files.add(relative)
            need(not name.endswith((".pyc", ".pyo")), "no retained bytecode may shadow verified source")
            if relative in copied:
                source = copied[relative]
                need(inode != (source["source_device"], source["source_inode"]), "private file is independent of public source")
                if relative not in members:
                    need(current.st_size == source["bytes"] and digest(path) == source["sha256"],
                         "entire copied Python/support dependency byte identity")
                    dependency_files += 1
            else:
                need(relative in members or relative == "strict-oracle.lock", "no unexplained private installation file")
    need(set(copied) <= actual_files and set(members) <= actual_files, "entire installed source population")
    canonical = json.dumps(members, sort_keys=True, separators=(",", ":")).encode()
    return dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION", prefix=str(prefix),
                python=str(prefix / "bin/python3.12"), wheel=dict(path=str(wheel), bytes=WHEEL_BYTES, sha256=WHEEL_SHA256),
                wheel_members=len(members), wheel_member_bytes=sum(row["bytes"] for row in members.values()),
                wheel_member_inventory_sha256=hashlib.sha256(canonical).hexdigest(),
                complete_wheel_member_bytes_and_modes_verified=True,
                original_custodian_sha256=custody_sha, original_wheel_anchor_sha256=custody.WHEEL_MEMBERS,
                original_immutable_member_and_installed_mode_predicates_used=True,
                pip_rewritten_RECORD_checked_as_copied_installation_metadata=True,
                copied_manifest_sha256=digest(copied_manifest), installation_files=len(actual_files),
                copied_dependency_and_python_files=dependency_files,
                all_regular_files=True, all_single_link=False, all_other_private_files_single_link=True,
                exact_preserved_wheel_aliases=exact_current_wheel_alias_proof(), all_private_inodes_unique=True,
                public_installation_not_reused=True, native_executed=False, torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.prefix, args.wheel, args.copied_manifest)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
