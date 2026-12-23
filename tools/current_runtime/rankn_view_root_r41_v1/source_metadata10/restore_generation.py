#!/usr/bin/env python3
"""Recover byte-identical inputs as a new consumer generation after a recorded loss."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import time

PINS = {
    "reconciliation.json": (1086982, "18fafefb3bb90b0723c97723fd73e35a22daa3dd32e6983ed1ea79212035dbf0"),
    "report.json": (659678, "1db7d32a7fe6711b80bfb83d6d6bb12e7848ec7c0d2f1b85089ac192deedb0f8"),
    "saved-original-recovery-plan-v2.json": (661575, "5807262cdb040b89980189be340ac68a667c223e0a515a996988abbcbc133474"),
    "content-origin-plan-v1.json": (477585, "a94bc814cc22dadfc7345e6be9e63ba14539b0f13c164dcaaadcc0fe462b3514"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def p9(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


class ReadInputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None, old_identity=None):
        path = Path(path)
        before = path.lstat()
        assert path.is_absolute() and path.resolve(strict=True) == path
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            assert p9(before) == p9(os.fstat(fd))
            parts = []
            while True:
                block = os.read(fd, 1024 * 1024)
                if not block:
                    break
                parts.append(block)
            raw = b"".join(parts)
            assert p9(before) == p9(os.fstat(fd)) == p9(path.lstat())
        finally:
            os.close(fd)
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode),
                   physical9=p9(before))
        if expected is not None:
            assert all(row[k] == expected[k] for k in ("bytes", "sha256"))
        if old_identity is not None:
            assert row["physical9"] == old_identity
        assert str(path) not in self.records or self.records[str(path)] == row
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, expected in list(self.records.items()):
            self.read(Path(path), expected, expected["physical9"])


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def new_file(path, raw, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    assert path.parent.resolve(strict=True) == path.parent
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    assert path.read_bytes() == raw and stat.S_IMODE(path.lstat().st_mode) == mode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "old-consumer", "new-consumer", "incident", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    assert all(v.is_absolute() for v in vars(args).values())
    assert args.new_consumer != args.old_consumer
    assert not args.new_consumer.is_relative_to(args.old_consumer)
    assert not args.output.is_relative_to(args.old_consumer)
    assert not args.new_consumer.exists() and not args.output.exists()
    inputs = ReadInputs()
    inputs.read(Path(__file__).absolute())
    plans = {}
    for name, (size, digest) in PINS.items():
        raw = inputs.read(args.incident / name, dict(bytes=size, sha256=digest))
        plans[name] = json.loads(raw)
    incident = plans["reconciliation.json"]
    assert len(incident) == 979
    assert sum(r["category"] == "unchanged" for r in incident.values()) == 422
    assert sum(r["category"] == "missing" for r in incident.values()) == 557
    catalog_row = plans["report.json"]["catalog"]
    catalog = json.loads(inputs.read(Path(catalog_row["path"]), catalog_row))
    assert set(catalog) == set(incident)
    assert all(catalog[p] == r["expected"] for p, r in incident.items())
    allowed_external = {
        args.repository / "build/full-v25-error-grad-r2-public/source/tools/current_runtime/build.py":
            (18797, "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),
        args.repository / "build/full-v25-error-grad-r2-public/source/tools/stack_budget/inspect_stack.py":
            (4962, "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
    }
    missing_external = {Path(p) for p, r in incident.items()
                        if r["category"] == "missing" and not Path(p).is_relative_to(args.old_consumer)}
    assert missing_external == set(allowed_external)
    for path, (size, digest) in allowed_external.items():
        assert catalog[str(path)]["bytes"] == size and catalog[str(path)]["sha256"] == digest
    # Confirm the observed loss before any destination is created.
    existing_external = {}
    for path, row in incident.items():
        p = Path(path)
        if row["category"] == "unchanged":
            inputs.read(p, row["expected"], row["expected"]["physical9"])
        elif p in allowed_external and p.exists():
            raw = inputs.read(p, row["expected"])
            assert stat.S_IMODE(p.stat().st_mode) == row["expected"]["mode"]
            existing_external[path] = dict(inputs.records[path])
        else:
            assert not p.exists() and not p.is_symlink(), "old missing identity unexpectedly reappeared"
    derived = {}
    for name in ("exact-derived-originals-v1/report.json", "exact-derived-originals-v2/report.json"):
        report = json.loads(inputs.read(args.incident / name))
        if "rows" in report:
            for relative, row in report["rows"].items():
                assert row["exact_known_original"] is True
                derived[relative] = Path(row["recovered_path"])
        else:
            assert report["status"] == "PASS_PREVIOUS_FULL_BYTES_AND_SHA"
            derived["tools/current_runtime/promotion-v25-source-lineage.json"] = Path(report["recovered_path"])
    assert len(derived) == 4
    origin_plan = {}
    for path, row in incident.items():
        if row["category"] != "missing":
            continue
        expected = row["expected"]
        saved = plans["saved-original-recovery-plan-v2.json"]["files"][path]
        if saved["status"] == "EXACT_SAVED_ORIGINAL_CONSUMER":
            origin = dict(type="file", **saved["alternative"])
        else:
            content = plans["content-origin-plan-v1.json"]["rows"][path]
            origins = content["origins"]
            if origins:
                origin = next((r for r in origins if r["type"] == "file"), origins[0])
            else:
                relative = str(Path(path).relative_to(args.old_consumer))
                origin = dict(type="derived-known-original", path=str(derived[relative]),
                              bytes=expected["bytes"], sha256=expected["sha256"])
        origin_plan[path] = origin
    tar_cache = {}

    def obtain(origin, expected):
        if origin["type"] in ("file", "derived-known-original"):
            return inputs.read(Path(origin["path"]), expected, origin.get("physical9"))
        archive_path = origin["archive"]
        if archive_path not in tar_cache:
            raw = inputs.read(Path(archive_path),
                              dict(bytes=origin["archive_bytes"], sha256=origin["archive_sha256"]),
                              origin["archive_physical9"])
            wanted = {r["member"] for r in origin_plan.values()
                      if r["type"] == "tar-member" and r["archive"] == archive_path}
            members = {}
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
                for member in archive:
                    if member.name not in wanted:
                        continue
                    name = PurePosixPath(member.name)
                    assert member.isfile() and not name.is_absolute() and ".." not in name.parts
                    assert member.name not in members
                    members[member.name] = archive.extractfile(member).read()
            assert set(members) == wanted
            tar_cache[archive_path] = members
        raw = tar_cache[archive_path][origin["member"]]
        assert len(raw) == expected["bytes"] and sha(raw) == expected["sha256"]
        return raw

    # Verify all recovery payloads against the old independent catalog first.
    recovered = {path: obtain(origin, catalog[path]) for path, origin in origin_plan.items()}
    args.output.mkdir(parents=True)
    args.new_consumer.mkdir(parents=True)
    copied = {}
    embedded_old_root = {}
    old_tree_paths = []
    for folder, dirs, files in os.walk(args.old_consumer, followlinks=False):
        assert all(not (Path(folder) / name).is_symlink() for name in dirs)
        for name in sorted(files):
            old = Path(folder) / name
            relative = old.relative_to(args.old_consumer)
            raw = inputs.read(old)
            before = inputs.records[str(old)]
            target = args.new_consumer / relative
            new_file(target, raw, before["mode"])
            old_tree_paths.append(str(old))
            copied[str(relative)] = dict(origin=str(old), origin_record=before,
                                        previous_accepted_input=str(old) in catalog)
            if str(args.old_consumer).encode() in raw:
                embedded_old_root[str(relative)] = raw.count(str(args.old_consumer).encode())
    external_events = {}
    for path, raw in recovered.items():
        old = Path(path)
        expected = catalog[path]
        if old.is_relative_to(args.old_consumer):
            relative = old.relative_to(args.old_consumer)
            target = args.new_consumer / relative
            new_file(target, raw, expected["mode"])
            copied[str(relative)] = dict(origin=origin_plan[path], old_missing_identity=expected,
                                        previous_accepted_input=True)
        else:
            target = old
            was_present = path in existing_external
            if not was_present:
                new_file(target, raw, expected["mode"])
            actual = ReadInputs()
            actual.read(target, expected)
            assert actual.records[path]["mode"] == expected["mode"]
            external_events[path] = dict(old_missing_identity=expected,
                                        current_identity=actual.records[path],
                                        recovery_origin=origin_plan[path],
                                        existed_before_this_recovery=was_present,
                                        recovery_observed_unix_ns=time.time_ns(),
                                        historical_identity_continuity_claimed=False)
    # Bind a new physical identity for every copied and recovered file.
    current = ReadInputs()
    for relative in sorted(copied):
        current.read(args.new_consumer / relative)
    mapped = {}
    path_mapping = {}
    for old_path, expected in catalog.items():
        old = Path(old_path)
        path = args.new_consumer / old.relative_to(args.old_consumer) if old.is_relative_to(args.old_consumer) else old
        current.read(path, expected)
        actual = current.records[str(path)]
        assert actual["mode"] == expected["mode"]
        mapped[str(path)] = dict(actual)
        path_mapping[old_path] = dict(path=str(path), expected_bytes_sha_mode={k:expected[k] for k in ("bytes","sha256","mode")},
                                     old_physical9=expected["physical9"], new_physical9=actual["physical9"],
                                     old_entity_missing=incident[old_path]["category"]=="missing")
    assert len(mapped) == len(path_mapping) == 979
    inputs.recheck()
    current.recheck()
    # No old consumer file was repopulated, deleted or changed.
    assert sorted(old_tree_paths) == sorted(str(p) for p in args.old_consumer.rglob("*") if p.is_file())
    assert all(not Path(p).exists() for p, r in incident.items()
               if r["category"]=="missing" and Path(p).is_relative_to(args.old_consumer))
    dump(args.output / "copied-consumer-files.json", copied)
    dump(args.output / "input-path-mapping.json", path_mapping)
    dump(args.output / "current-accepted-inputs.json", mapped)
    dump(args.output / "all-new-inputs.json", current.records)
    dump(args.output / "restoration-source-inputs.json", inputs.records)
    dump(args.output / "external-two-tools.json", external_events)
    report = dict(schema="heptatorch.source33.new-consumer-generation.r2",
                  status="PASS_EXACT_CONTENT_NEW_IDENTITIES", old_consumer=str(args.old_consumer),
                  new_consumer=str(args.new_consumer), historical_catalog=catalog_row,
                  original_accepted_inputs=979, old_missing_consumer_files=555,
                  old_missing_external_tools=2, original_intact_files=422,
                  new_consumer_files=len(copied), all_original_bytes_sha_and_modes_preserved=True,
                  historical_physical_identity_continuity_claimed=False,
                  old_consumer_not_repopulated=True, original_controls_expected_reference_unchanged=True,
                  old_consumer_path_literals=embedded_old_root,
                  all_restoration_sources_unchanged=True, all_new_input_identities_rechecked=True,
                  source_or_native_semantics_changed=False, new_native_or_Torch_executed=False,
                  completed_unix_ns=time.time_ns())
    dump(args.output / "report.json", report)
    print(json.dumps({k:report[k] for k in ("status","new_consumer","original_accepted_inputs","new_consumer_files","old_consumer_path_literals")}),flush=True)


if __name__ == "__main__":
    main()
