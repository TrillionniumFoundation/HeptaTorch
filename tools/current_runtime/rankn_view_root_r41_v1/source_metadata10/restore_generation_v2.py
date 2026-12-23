#!/usr/bin/env python3
"""Restore fixed source33 bytes into a separate generation; retain all loss history."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import time

PINS = {
 "incident-r1/reconciliation.json": (1086982, "18fafefb3bb90b0723c97723fd73e35a22daa3dd32e6983ed1ea79212035dbf0"),
 "incident-r2/reconciliation.json": (1086905, "b85f231e1165b4aec332ee70b6ea650492234659d2d2d282deaca1880290b87a"),
 "incident-r2/report.json": (660758, "6807978852d8931e9bbeb5bdec4d9467900e8c6414ad3ecf1e8e04dc6600a656"),
 "incident-r1/saved-original-recovery-plan-v2.json": (661575, "5807262cdb040b89980189be340ac68a667c223e0a515a996988abbcbc133474"),
 "incident-r1/content-origin-plan-v1.json": (477585, "a94bc814cc22dadfc7345e6be9e63ba14539b0f13c164dcaaadcc0fe462b3514"),
}
WHEEL = (209530490, "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def p9(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    assert path.is_absolute() and path.resolve(strict=True) == path
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        assert p9(os.fstat(fd)) == p9(before)
        pieces = []
        while True:
            piece = os.read(fd, 1024 * 1024)
            if not piece:
                break
            pieces.append(piece)
        raw = b"".join(pieces)
        assert p9(before) == p9(os.fstat(fd)) == p9(path.lstat())
    finally:
        os.close(fd)
    row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode),
               physical9=p9(before))
    if expected is not None:
        assert (row["bytes"], row["sha256"]) == (expected["bytes"], expected["sha256"])
    return raw, row


def write(path, raw, mode=0o600):
    assert mode & 0o7000 == 0
    path.parent.mkdir(parents=True, exist_ok=True)
    assert path.parent.resolve(strict=True) == path.parent
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    after, row = read(path)
    assert after == raw and row["mode"] == mode
    return row


def dump(path, value):
    return write(path, (json.dumps(value, indent=2, sort_keys=True) + "\n").encode())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "old-consumer", "new-consumer", "provenance", "wheel", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    assert all(x.is_absolute() for x in vars(a).values())
    assert a.new_consumer == Path("/home/qq/heptatorch-c491-active-source33-v1")
    assert not a.new_consumer.exists() and not a.output.exists()
    assert not a.new_consumer.is_relative_to(a.repository)
    a.output.mkdir(parents=True)
    a.new_consumer.mkdir()
    source_records, attempts, copied, events = {}, {}, {}, []
    loaded = {}
    for name, pin in PINS.items():
        raw, row = read(a.provenance / name, dict(bytes=pin[0], sha256=pin[1]))
        source_records[str(a.provenance / name)] = row
        loaded[name] = json.loads(raw)
    history = loaded["incident-r2/reconciliation.json"]
    assert len(history) == 979
    assert sum(r["category"] == "unchanged" for r in history.values()) == 421
    assert sum(r["category"] == "missing" for r in history.values()) == 558
    catalog_pin = loaded["incident-r2/report.json"]["catalog"]
    raw, row = read(a.provenance / "catalog.json", catalog_pin)
    source_records[str(a.provenance / "catalog.json")] = row
    catalog = json.loads(raw)
    assert set(catalog) == set(history)
    assert all(catalog[path] == row["expected"] for path, row in history.items())
    saved = loaded["incident-r1/saved-original-recovery-plan-v2.json"]["files"]
    content = loaded["incident-r1/content-origin-plan-v1.json"]["rows"]
    alternate = a.repository / "build/default-promotion-v25-original-gates/candidate"
    external = {
        a.repository / "build/full-v25-error-grad-r2-public/source/tools/current_runtime/build.py":
            (18797, "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),
        a.repository / "build/full-v25-error-grad-r2-public/source/tools/stack_budget/inspect_stack.py":
            (4962, "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
    }
    assert {Path(path) for path, row in history.items()
            if row["category"] == "missing" and not Path(path).is_relative_to(a.old_consumer)} == set(external)
    tar_cache = {}

    def original_payload(origin, expected):
        if origin["type"] == "file":
            raw, row = read(Path(origin["path"]), expected)
            source_records[origin["path"]] = row
            return raw, dict(origin=origin, source_at_read=row)
        archive = origin["archive"]
        if archive not in tar_cache:
            raw, row = read(Path(archive), dict(bytes=origin["archive_bytes"], sha256=origin["archive_sha256"]))
            source_records[archive] = row
            entries = {}
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as tf:
                for member in tf:
                    if not member.isfile():
                        continue
                    name = PurePosixPath(member.name)
                    assert not name.is_absolute() and ".." not in name.parts and member.name not in entries
                    entries[member.name] = tf.extractfile(member).read()
            tar_cache[archive] = entries
        raw = tar_cache[archive][origin["member"]]
        assert len(raw) == expected["bytes"] and sha(raw) == expected["sha256"]
        return raw, dict(origin=origin, archive_at_read=source_records[archive])

    def candidates(old, expected):
        result = [dict(type="file", path=str(old))]
        if old.is_relative_to(a.old_consumer):
            relative = str(old.relative_to(a.old_consumer))
            if relative == "build/pytorch-reference-wheel.whl":
                result.append(dict(type="file", path=str(a.wheel)))
            for version in ("exact-derived-originals-v1", "exact-derived-originals-v2"):
                path = a.provenance / version / expected["sha256"]
                if path.is_file():
                    result.append(dict(type="file", path=str(path)))
        plan = content.get(str(old), {})
        origins = plan.get("origins", [])
        result.extend(sorted(origins, key=lambda r:
                             (r["type"] != "file", str(r.get("path","")).startswith(str(a.old_consumer)))))
        previous = saved.get(str(old), {})
        if previous.get("alternative"):
            result.append(dict(type="file", **previous["alternative"]))
        if old.is_relative_to(a.old_consumer):
            relative = old.relative_to(a.old_consumer)
            result.extend([dict(type="file", path=str(a.repository / relative)),
                           dict(type="file", path=str(alternate / relative))])
        return result

    def choose(old, expected):
        errors = []
        for origin in candidates(old, expected):
            try:
                raw, provenance = original_payload(origin, expected)
                attempts[str(old)] = errors
                return raw, provenance
            except (OSError, AssertionError, KeyError, ValueError) as error:
                errors.append(dict(origin=origin, error_type=type(error).__name__,
                                   error=str(error), observed_unix_ns=time.time_ns()))
        attempts[str(old)] = errors
        dump(a.output / "unresolved.json", dict(path=str(old), expected=expected, attempts=errors))
        raise RuntimeError("no exact original available: " + str(old))

    # Restore accepted consumer bytes independently of the old entities' continued existence.
    for path, expected in catalog.items():
        old = Path(path)
        if not old.is_relative_to(a.old_consumer):
            continue
        relative = old.relative_to(a.old_consumer)
        raw, provenance = choose(old, expected)
        target = a.new_consumer / relative
        row = write(target, raw, expected["mode"])
        copied[str(relative)] = dict(previously_accepted=True, old_path=path,
                                    old_record=expected, origin=provenance, current=row)

    # Preserve available extra consumer files; no old qualification is claimed for these extras.
    for folder, dirs, files in os.walk(a.old_consumer, followlinks=False):
        dirs[:] = [n for n in dirs if not (Path(folder) / n).is_symlink()]
        for name in files:
            old = Path(folder) / name
            relative = old.relative_to(a.old_consumer)
            target = a.new_consumer / relative
            if target.exists():
                continue
            try:
                raw, row = read(old)
            except FileNotFoundError as error:
                events.append(dict(event="extra_source_disappeared", path=str(old), error=str(error)))
                continue
            source_records[str(old)] = row
            current = write(target, raw, row["mode"])
            copied[str(relative)] = dict(previously_accepted=False, old_path=str(old),
                                        origin_record=row, current=current)

    # Only these two explicitly authorized external fixed tools may be recreated at old paths.
    external_events = {}
    for target, pin in external.items():
        expected = catalog[str(target)]
        assert (expected["bytes"], expected["sha256"]) == pin
        existed = target.exists()
        if existed:
            raw, current = read(target, expected)
            assert current["mode"] == expected["mode"]
            provenance = dict(existing_exact=True)
        else:
            raw, provenance = choose(target, expected)
            current = write(target, raw, expected["mode"])
        external_events[str(target)] = dict(old_missing_record=expected, new_record=current,
                                           existed_before_recovery=existed, origin=provenance,
                                           observed_unix_ns=time.time_ns(),
                                           historical_identity_continuity_claimed=False)

    fixed_archives = {
      "validation/cat-metadata10-reference/manifest.json":
        ("reference/manifest.json",6792,"d5f16ae61310927b5f2ea38235740d72cd3bdfdb8e9f7d8db5768f508379cf2b"),
      "validation/cat-metadata10-reference/complete.tar.xz":
        ("reference/complete.tar.xz",2170176,"858e5d2b60aed8ee881c8b1b524c161b676e261f1176efe207b00e8af8e4b9ba"),
      "validation/current-runtime270-source/manifest.json":
        ("current270/manifest.json",2214,"45e251c6cd275797c5bf121a7e190c5e89232e2f6592ae95bed37369a313ecef"),
      "validation/current-runtime270-source/complete.tar.xz":
        ("current270/complete.tar.xz",51596,"47afac432997a33aa5b874c2c088fa1b238262903f7d2c230abc2be34a2ad40a"),
    }
    for relative,(where,size,digest) in fixed_archives.items():
        path=a.provenance/where
        raw, record=read(path,dict(bytes=size,sha256=digest));source_records[str(path)]=record
        target=a.new_consumer/relative
        if target.exists():
            actual,current=read(target,dict(bytes=size,sha256=digest));assert actual==raw
        else:
            current=write(target,raw,0o644)
        copied[relative]=dict(fixed_original_archive=True,origin=str(path),current=current)
    fixture=a.new_consumer/"tests/current_runtime_fixtures.py"
    raw,record=read(fixture,dict(bytes=11914,sha256="a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"))
    spec=importlib.util.spec_from_file_location("_new_generation_original_fixture_restorer",fixture)
    F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
    F.restore_current270(a.new_consumer,a.output/"checked-original-owner-package")
    current, mapping, current_all = {}, {}, {}
    for path, expected in catalog.items():
        old=Path(path)
        target=a.new_consumer/old.relative_to(a.old_consumer) if old.is_relative_to(a.old_consumer) else old
        raw,row=read(target,expected);assert row["mode"]==expected["mode"]
        current[str(target)]=row
        mapping[path]=dict(path=str(target),expected_bytes_sha_mode={k:expected[k] for k in ("bytes","sha256","mode")},
                          old_physical9=expected["physical9"],new_physical9=row["physical9"],
                          missing_in_last_snapshot=history[path]["category"]=="missing")
    for path in sorted(a.new_consumer.rglob("*")):
        if path.is_file():
            raw,row=read(path);current_all[str(path)]=row
    for path,row in {**current_all,**current}.items():
        unused,after=read(Path(path),row);assert after==row
    source_postcheck=[]
    for path,before in source_records.items():
        try:
            unused,after=read(Path(path),before)
            outcome=dict(path=path,at_read=before,after=after,unchanged=before==after)
        except (OSError,AssertionError) as error:
            outcome=dict(path=path,at_read=before,unchanged=False,error=repr(error))
        source_postcheck.append(outcome)
    dump(a.output/"input-path-mapping.json",mapping)
    dump(a.output/"current-accepted-inputs.json",current)
    dump(a.output/"all-new-consumer-files.json",current_all)
    dump(a.output/"copy-origins.json",copied)
    dump(a.output/"source-attempts.json",attempts)
    dump(a.output/"source-postcheck.json",source_postcheck)
    dump(a.output/"external-two-tools.json",external_events)
    report=dict(schema="heptatorch.source33.new-consumer-generation.r3",
                status="PASS_EXACT_CONTENT_NEW_IDENTITIES",old_consumer=str(a.old_consumer),
                new_consumer=str(a.new_consumer),original_accepted_inputs=979,
                historical_snapshot_counts=dict(original_unchanged=421,original_missing=558),
                old_missing_consumer_files=556,old_missing_external_tools=2,
                new_consumer_files=len(current_all),new_generation_all_inputs_rechecked=True,
                all_original_bytes_sha_and_modes_preserved=True,
                historical_identity_continuity_claimed=False,
                old_consumer_written=False,external_paths_recreated=list(external_events),
                original_expected_controls_reference_unchanged=True,
                source_changes_observed=sum(not x["unchanged"] for x in source_postcheck),
                available_extra_source_events=events,
                original_owner_package_restorer_executed=True,
                owner_package_programs_executed=False,native_executed=False,Torch_executed=False,
                completed_unix_ns=time.time_ns())
    dump(a.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","new_consumer","original_accepted_inputs","new_consumer_files","source_changes_observed")}),flush=True)


if __name__ == "__main__":
    main()
