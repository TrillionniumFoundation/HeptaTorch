#!/usr/bin/env python3
"""Create an independent predecessor copy with two exact reference restorations.

The untouched predecessor manifest fixes both missing large-file identities.
This storage step restores their complete bytes from explicit existing files
into a fresh copy, then rereads every destination. No native gate is relaxed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat

PARENT = "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
REFERENCE = "87f62ad29561b5db03cd7eeda90eb4de21978a66325f2de9ad5a396728865853"
MISSING = {
    "candidate/build/pytorch-reference-wheel.whl":
        (209530490, "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3", 0o600),
    "candidate/build/pytorch-reference-installed/torch/lib/libtorch_cpu.so":
        (440280512, "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170", 0o755),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original35 exact reference restoration: " + message)


def identity(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mode,
            value.st_mtime_ns, value.st_ctime_ns)


def inspect(path):
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "canonical regular complete input: " + str(path))
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
    need(identity(path.lstat()) == identity(before) and size == before.st_size, "input unchanged throughout complete read")
    return dict(bytes=size, sha256=digest.hexdigest(), mode=before.st_mode & 0o777,
                nlink=before.st_nlink, identity=list(identity(before)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("predecessor", "output", "wheel", "library"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source, output = args.predecessor.resolve(strict=True), args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical output")
    need(not output.is_relative_to(source) and not source.is_relative_to(output), "disjoint immutable predecessor and destination")
    profile = json.loads((source / "candidate/tools/current_runtime/successor_admission/actual-profile.json").read_bytes())
    need((profile["source_sha256"], profile["functions"], profile["units"]) == (PARENT, 1247, 25), "exact fixed1247 predecessor")
    reference_path = source / "unique-reference-preparation.json"
    reference_raw = reference_path.read_bytes()
    need(sha(reference_raw) == REFERENCE, "complete original reference custody manifest")
    reference = json.loads(reference_raw)
    need(len(reference["physical_copies"]) == 12570, "all12570 fixed reference obligations")
    references = {}
    for row in reference["physical_copies"]:
        path = Path(row["destination_path"])
        need(path.is_absolute() and path.is_relative_to(source), "every reference inside fixed preparation")
        relative = str(path.relative_to(source))
        need(relative not in references and ".." not in Path(relative).parts, "unique ordinary reference destination")
        references[relative] = row
    recoveries = dict(zip(MISSING, (args.wheel.resolve(strict=True), args.library.resolve(strict=True)), strict=True))
    recovery_rows = {}
    for relative, expected in MISSING.items():
        need(relative in references and not (source / relative).exists(), "exactly declared missing reference")
        row, origin = references[relative], recoveries[relative]
        need((row["bytes"], row["sha256"], row["mode"]) == expected, "recovery identity equals original manifest")
        need(not origin.is_relative_to(output), "recovery is an existing independent input")
        observed = inspect(origin)
        need((observed["bytes"], observed["sha256"], observed["mode"]) == expected, "complete original recovery bytes and mode")
        recovery_rows[relative] = dict(source_path=str(origin), original_missing_destination=str(source / relative),
                                       original_manifest_row=row, source_observation=observed)
    files, directories, total_bytes = {}, {}, 0
    for directory, dirs, names in os.walk(source, followlinks=False):
        directory = Path(directory)
        for name in sorted(dirs):
            path, info = directory / name, (directory / name).lstat()
            need(stat.S_ISDIR(info.st_mode) and not path.is_symlink(), "ordinary predecessor directories")
            directories[path.relative_to(source)] = info.st_mode & 0o777
        for name in sorted(names):
            path, info = directory / name, (directory / name).lstat()
            need(stat.S_ISREG(info.st_mode) and path.resolve(strict=True) == path, "ordinary predecessor files")
            files[str(path.relative_to(source))] = (path, info)
            total_bytes += info.st_size
    need(set(references) - set(files) == set(MISSING), "no additional reference silently omitted")
    for relative, origin in recoveries.items():
        files[relative] = (origin, origin.lstat())
        total_bytes += origin.stat().st_size
    need(set(references) <= set(files), "all fixed references will be copied completely")
    disk_parent = output.parent
    while not disk_parent.exists():
        disk_parent = disk_parent.parent
    need(shutil.disk_usage(disk_parent).free >= total_bytes + len(files) * 4096 + (64 << 20), "space for complete unique copy")
    output.mkdir(parents=True)
    for relative, _ in sorted(directories.items(), key=lambda item: len(item[0].parts)):
        (output / relative).mkdir()
    copies, target_ids = [], set()
    for relative, (origin, before) in sorted(files.items()):
        destination = output / relative
        need(identity(origin.lstat()) == identity(before), "source unchanged before copying")
        digest, size = hashlib.sha256(), 0
        destination.parent.mkdir(parents=True, exist_ok=True)
        with origin.open("rb") as left, destination.open("xb") as right:
            for chunk in iter(lambda: left.read(1 << 20), b""):
                digest.update(chunk)
                right.write(chunk)
                size += len(chunk)
        need(identity(origin.lstat()) == identity(before) and size == before.st_size, "source unchanged while copying")
        os.chmod(destination, before.st_mode & 0o777)
        checked = inspect(destination)
        target_id = tuple(checked["identity"][:2])
        need(checked["nlink"] == 1 and target_id != (before.st_dev, before.st_ino) and target_id not in target_ids,
             "independent unique physical destination for every file")
        target_ids.add(target_id)
        need((checked["bytes"], checked["sha256"], checked["mode"]) == (size, digest.hexdigest(), before.st_mode & 0o777),
             "every destination byte independently read back")
        row = dict(relative=relative, bytes=size, sha256=digest.hexdigest(), mode=checked["mode"],
                   independent_file_identity=True, restored_missing_reference=relative in recoveries)
        if relative in references:
            need(all(row[key] == references[relative][key] for key in ("bytes", "sha256", "mode")), "fixed expected reference unchanged")
        copies.append(row)
    for relative, mode in sorted(directories.items(), key=lambda item: -len(item[0].parts)):
        os.chmod(output / relative, mode)
    need(reference_path.read_bytes() == reference_raw, "original reference manifest unchanged after staging")
    for relative, row in recovery_rows.items():
        need(inspect(recoveries[relative]) == row["source_observation"], "all recovery sources unchanged")
    report = dict(schema="heptatorch.rankn1466-original35.exact-reference-restoration.v1",
        status="PASS_COMPLETE_UNIQUE_PREDECESSOR_COPY_WITH_EXACT_RESTORATIONS_ONLY",
        predecessor=str(source), output=str(output), files=len(copies), bytes=total_bytes,
        original_reference_manifest_sha256=REFERENCE, fixed_reference_files=12570,
        restored_missing_reference_files=2, restorations=recovery_rows, copies=copies,
        all_destination_bytes_and_modes_reread=True, every_destination_unique=True,
        predecessor_modified=False, expected_reference_bytes_changed=False,
        current1466_preparation_performed=False, native_executed=False, numerical_qualification_transferred=False)
    (output / "unique-predecessor-copy.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "files", "bytes", "fixed_reference_files", "restored_missing_reference_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
