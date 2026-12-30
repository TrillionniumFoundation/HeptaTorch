"""Stream every immutable official Torch wheel member before and after calls.

This adds complete installed-member checks to the unchanged actual collector.
It does not claim the separate eleven-predicate snapshot-pool custody profile:
the index-installed reference has no PEP 610 direct_url.json, and no second
physical copy of the 700 MB installation is created by this reader.
"""
import base64
import csv
import gzip
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat

ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
WHEEL_BYTES = 209530490
WHEEL_NAME = "torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"


def need(value, message):
    if not value:
        raise ValueError(message)


def stable(path, keep=False):
    path = Path(path).absolute()
    initial = path.lstat()
    need(stat.S_ISREG(initial.st_mode) and not path.is_symlink()
         and path.resolve(strict=True) == path, "complete regular physical input: " + str(path))
    digest, count, chunks = hashlib.sha256(), 0, []
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
            count += len(chunk)
            if keep:
                chunks.append(chunk)
    final = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(initial) == fields(final) and count == final.st_size,
         "physical input changed during complete stream: " + str(path))
    record = dict(path=str(path), bytes=count, sha256=digest.hexdigest(),
                  mode=stat.S_IMODE(final.st_mode), device=final.st_dev, inode=final.st_ino,
                  mtime_ns=final.st_mtime_ns, ctime_ns=final.st_ctime_ns)
    return record, b"".join(chunks) if keep else None


def compressed(path, raw):
    with Path(path).open("xb") as target, gzip.GzipFile(fileobj=target, mode="wb", mtime=0) as stream:
        stream.write(raw)
    return stable(path)[0]


def anchor(repository):
    record, raw = stable(repository / "compatibility/pytorch-official-wheel-members.json", True)
    need(record["sha256"] == ANCHOR, "independent complete original wheel-member manifest")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1"
         and value["wheel"]["sha256"] == WHEEL and value["wheel"]["bytes"] == WHEEL_BYTES
         and value["member_count"] == len(value["members"]) == 13337
         and value["file_count"] == 12568 and value["directory_count"] == 769
         and len(value["shared_libraries"]) == 12, "entire official wheel census")
    return value, record, raw


def custody(repository):
    path = repository / "tests/pinned_reference_custody.py"
    record, raw = stable(path, True)
    need(record["sha256"] == CUSTODY, "whole original mapped-wheel reader")
    spec = importlib.util.spec_from_file_location("typed_classify_original_wheel_custody", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def observe(repository, output, torch, wheel, pip_report, phase):
    manifest, anchor_identity, anchor_raw = anchor(repository)
    wheel_identity, _ = stable(wheel)
    need(wheel_identity["sha256"] == WHEEL and wheel_identity["bytes"] == WHEEL_BYTES,
         "complete original official wheel archive")
    distribution = importlib.metadata.distribution("torch")
    root = Path(distribution.locate_file("")).resolve(strict=True)
    need(Path(distribution._path).resolve() == root / manifest["dist_info"]
         and Path(torch.__file__).resolve() == root / "torch/__init__.py"
         and distribution.version == str(torch.__version__) == "2.15.0+cpu",
         "actual imported Torch and exact distribution are the same installation")
    original_record = manifest["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: row for name, row in manifest["members"].items()
                if row["kind"] == "file" and name != original_record}
    need(len(expected) == 12567, "every immutable wheel file except pip-rewritten RECORD")
    members = {}
    for name, wanted in expected.items():
        relative = PurePosixPath(name)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
             "canonical immutable wheel member")
        member, _ = stable(root / name)
        need(member["bytes"] == wanted["bytes"] and member["sha256"] == wanted["sha256"]
             and member["mode"] == wanted["mode"] & ~0o022,
             "actual installed file equals original official wheel member: " + name)
        members[name] = member
    installed_record_identity, installed_record = stable(root / original_record, True)
    record_rows = list(csv.reader(io.StringIO(installed_record.decode())))
    need(all(len(row) == 3 for row in record_rows)
         and len({row[0] for row in record_rows}) == len(record_rows), "complete unique installed RECORD")
    record_map = {row[0]: row[1:] for row in record_rows}
    for name, wanted in expected.items():
        encoded = base64.urlsafe_b64encode(bytes.fromhex(wanted["sha256"])).rstrip(b"=").decode()
        need(record_map.get(name) == ["sha256=" + encoded, str(wanted["bytes"])],
             "installed RECORD binds every actual immutable member: " + name)
    pip_identity, pip_raw = stable(pip_report, True)
    pip = json.loads(pip_raw)
    installs = [entry for entry in pip["install"] if entry.get("metadata", {}).get("name") == "torch"]
    need(len(installs) == 1, "one original Torch installation provenance record")
    entry = installs[0]
    need(entry["metadata"]["version"] == "2.15.0+cpu" and entry["requested"] is True
         and entry["download_info"]["url"] == manifest["wheel"]["url"]
         and entry["download_info"]["archive_info"]["hashes"]["sha256"] == WHEEL,
         "original requested official URL/version/archive SHA installation")
    extra = {}
    for name in ("INSTALLER", "REQUESTED", "direct_url.json"):
        path = root / manifest["dist_info"] / name
        if path.exists():
            identity, raw = stable(path, True)
            extra[name] = dict(identity=identity, utf8=raw.decode())
        else:
            extra[name] = None
    need(extra["INSTALLER"] is not None and extra["INSTALLER"]["utf8"] == "pip\n",
         "original pip installer marker")
    maps = Path("/proc/self/maps").read_bytes()
    custody(repository)._verify_mapped_torch_entities(
        maps, dict(distribution_root=str(root), members=members), manifest)
    snapshot = dict(schema="heptatorch.typed-classify.immutable-installation.v1",
                    distribution_root=str(root), anchor=anchor_identity, wheel=wheel_identity,
                    pip_report=pip_identity, installed_record=installed_record_identity,
                    installed_metadata=extra, members=members, immutable_files=len(members),
                    immutable_bytes=sum(row["bytes"] for row in members.values()))
    encoded = (json.dumps(snapshot, sort_keys=True, separators=(",", ":")) + "\n").encode()
    files = dict(inventory=compressed(output / ("installation-" + phase + ".json.gz"), encoded),
                 installed_record=compressed(output / ("installed-RECORD-" + phase + ".csv.gz"), installed_record))
    maps_path = output / ("installation-" + phase + ".maps")
    maps_path.write_bytes(maps)
    files["maps"] = stable(maps_path)[0]
    if phase == "before":
        files["official_manifest"] = compressed(output / "official-wheel-members.json.gz", anchor_raw)
        (output / "original-pip-install.json").write_bytes(pip_raw)
        files["pip_report"] = stable(output / "original-pip-install.json")[0]
    return snapshot, files


def begin(repository, output, torch, wheel, pip_report):
    repository, output = Path(repository).resolve(), Path(output).resolve()
    before, files = observe(repository, output, torch, wheel, pip_report, "before")
    return dict(repository=repository, output=output, wheel=wheel, pip_report=pip_report,
                before=before, before_files=files, pid=os.getpid())


def finish(state, torch):
    after, files = observe(state["repository"], state["output"], torch,
                           state["wheel"], state["pip_report"], "after")
    need(state["pid"] == os.getpid() and after == state["before"],
         "every original immutable Torch file and metadata unchanged across actual operations")
    return dict(status="PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER",
                complete_immutable_files=after["immutable_files"],
                complete_immutable_bytes=after["immutable_bytes"],
                original_wheel_sha256=WHEEL, official_manifest_sha256=ANCHOR,
                original_record_is_pip_rewritten=True, actual_installed_RECORD_all_immutable_rows_verified=True,
                mapped_Torch_entities_verified_by_complete_original_reader=True,
                all_physical_entities_before_after_equal=True,
                full_eleven_predicate_snapshot_pool_custody=False,
                before=state["before_files"], after=files)
