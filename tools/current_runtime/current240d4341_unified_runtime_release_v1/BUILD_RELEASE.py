#!/usr/bin/env python3
"""Package all113 verified source files, validated client16 and exact native image."""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time
import zipfile

PROFILE = {"bytes": 86249, "sha256": "c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"}
RUNTIME = {"bytes": 16237479, "sha256": "240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}
IMAGE = {"bytes": 16384000, "sha256": "dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4"}
CAPTURE_INDEX = {"bytes": 4485, "sha256": "304fbbeb6107a3f03de583dc5ee0f016f217d1fb2069253f5dc0c4f50184603e"}
ENTRY = {"bytes": 11421, "sha256": "5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f"}
LICENSE = {"bytes": 3624, "sha256": "56949dad217187f33c66bd498606b9408143c23f3f4066ea17a3fd86cc0ba8de"}
NOTICE = {"bytes": 414, "sha256": "f4f96374ea60ea4722994cf2abab0ed9d7b02945492906785297c952bb6f302f"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def physical(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "ordinary input path")
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode), "regular input required")
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read(path, expected, watched):
    before = physical(path)
    raw = path.read_bytes()
    need(before == physical(path) and pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
         "whole frozen input: " + str(path))
    watched[str(path)] = (before, pin(raw))
    return raw


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
    need(path.read_bytes() == raw, "complete output readback")
    return {"path": str(path), **pin(raw), "git_blob_sha": git(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("package", "client", "image", "capture-index", "entry", "license", "notice", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    start, cpu = time.monotonic(), time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(90)
    os.nice(max(0, 19 - os.nice(0)))
    watched = {}
    profile_raw = read(args.package / "PROFILE.json", PROFILE, watched)
    profile = json.loads(profile_raw)
    need(profile["source_counts"] == {"functions": 4671, "blocks": 45335, "instructions": 215204, "units_planned": 64}
         and profile["runtime_qualified"] is False and profile["full_pytorch_rewrite_complete"] is False,
         "fixed complete source population and qualification")
    expected = dict(profile["files"])
    for name in ("builder", "stack_inspector"):
        row = profile[name]
        need(row["path"] not in expected, "unique extra source helper")
        expected[row["path"]] = {k: row[k] for k in ("bytes", "sha256")}
    expected["PROFILE.json"] = PROFILE
    paths = list(args.package.rglob("*"))
    need(all(not p.is_symlink() for p in paths), "no source symlinks")
    need(len(expected) == 113 and {p.relative_to(args.package).as_posix() for p in paths if p.is_file()} == set(expected),
         "all113 exact source members")
    need(expected["source82/tools/current_runtime/source/runtime.hepta"] == RUNTIME, "fixed entire HIA runtime")
    sources = {"package/" + name: (args.package / name, row, 0o644) for name, row in expected.items()}
    index_raw = read(args.capture_index, CAPTURE_INDEX, watched)
    client_rows = [r for r in json.loads(index_raw)["files"] if r["path"].startswith("basis/client/heptatorch/")]
    need(len(client_rows) == 16 and {p.relative_to(args.client).as_posix() for p in args.client.rglob("*") if p.is_file()}
         == {r["path"].removeprefix("basis/client/heptatorch/") for r in client_rows},
         "complete recursive client16")
    need(all(not p.is_symlink() for p in args.client.rglob("*")), "no client symlinks")
    for row in client_rows:
        name = row["path"].removeprefix("basis/client/heptatorch/")
        need(name and not Path(name).is_absolute() and all(p not in (".", "..") for p in Path(name).parts), "canonical client path")
        sources["client/heptatorch/" + name] = (args.client / name, row, 0o644)
    sources["bin/heptatorch"] = (args.image, IMAGE, 0o755)
    sources["LICENSE"] = (args.license, LICENSE, 0o644)
    sources["NOTICE"] = (args.notice, NOTICE, 0o644)
    need(len(sources) == 132 and not args.output.exists(), "complete new release identity")
    args.output.mkdir(parents=True, exist_ok=False)
    archive_path = args.output / "HeptaTorch_current240d4341_unified_runtime_release_v1.zip"
    rows = []
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, (path, expected_pin, mode) in sorted(sources.items()):
            raw = read(path, expected_pin, watched)
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
            rows.append({"path": name, **pin(raw), "git_blob_sha": git(raw), "mode": mode})
    body = archive_path.read_bytes()
    with zipfile.ZipFile(archive_path) as archive:
        need(len(archive.infolist()) == 132, "complete ZIP population")
        for row in rows:
            raw = archive.read(row["path"])
            need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")} and git(raw) == row["git_blob_sha"],
                 "whole CRC and content readback")
            row["crc32"] = archive.getinfo(row["path"]).CRC
    archive_pin, parts = pin(body), []
    for offset in range(0, len(body), 196608):
        chunk = body[offset:offset + 196608]
        name = "parts/part-%04d.json" % len(parts)
        raw = enc({"schema": "heptatorch.offline-release-part.v1", "archive_sha256": archive_pin["sha256"],
                   "offset": offset, "decoded": pin(chunk), "base64": base64.b64encode(chunk).decode()})
        record = put(args.output / name, raw)
        parts.append({"path": name, **pin(raw), "git_blob_sha": record["git_blob_sha"], "offset": offset, "decoded": pin(chunk)})
    manifest = {"schema": "heptatorch.offline-runtime-release.v1", "name": "current240d4341_unified_runtime_release_v1",
                "platform": {"os": "linux", "machine": "x86_64"}, "source_runtime": RUNTIME,
                "source_profile": PROFILE, "source_counts": profile["source_counts"], "image": IMAGE,
                "source_file_count": 113, "client_file_count": 16, "file_count": 132,
                "decoded_bytes": sum(r["bytes"] for r in rows), "archive": archive_pin, "parts": parts, "files": rows,
                "original14_limits": profile["original14_limits"],
                "source_commit": None,
                "source_binding": "complete 240d 113-file package and exact runtime/profile hashes; publication handled separately",
                "native_build_original_report": {"bytes": 201866, "sha256": "3984d1df8a7362122ccb61abf5670ccd1e345e09a4185d089c81500173909526"},
                "source_package_unchanged": True, "client_from_complete_240d_unified16_binding": CAPTURE_INDEX,
                "compiler_bootstrap_commit": None, "compiler_toolchain": profile["toolchain"],
                "source_compiler_binding_profile": PROFILE,
                "new_compiler_machine_equivalence_and_application_acceptance_are_separate": True,
                "network_required_to_install": False, "historical_artifact_required_to_install": False,
                "full_PyTorch": False, "default_full_contract_qualification_changed": False}
    manifest_raw = enc(manifest)
    manifest_row = put(args.output / "MANIFEST.json", manifest_raw)
    template_path = Path(__file__).with_name("INSTALL_TEMPLATE.py")
    template = template_path.read_bytes()
    text = template.decode()
    need(text.count("EXPECTED_MANIFEST = None") == 1, "one exact installer manifest binding")
    installer = text.replace("EXPECTED_MANIFEST = None", "EXPECTED_MANIFEST = " + repr(pin(manifest_raw))).encode()
    ast.parse(installer)
    need(installer.decode().replace("EXPECTED_MANIFEST = " + repr(pin(manifest_raw)), "EXPECTED_MANIFEST = None") == text,
         "whole installer binding inverse")
    installer_row = put(args.output / "INSTALL.py", installer)
    entry_raw = read(args.entry, ENTRY, watched)
    old = new = "EXPECTED_PROFILE = " + json.dumps(PROFILE, separators=(",", ":"))
    need(entry_raw.decode().count(new) == 1, "exact source ENTRY profile binding")
    entry = entry_raw
    entry_row = put(args.output / "ENTRY.py", entry)
    relation = {"schema": "heptatorch.offline-release.control-bindings.v1",
                "installer": {"before": pin(template), "after": pin(installer), "before_utf8": text,
                              "after_utf8": installer.decode(), "only_manifest_identity_changed": True},
                "entry": {"before": ENTRY, "after": pin(entry), "before_utf8": entry_raw.decode(),
                          "after_utf8": entry.decode(), "before_literal": old, "after_literal": new,
                          "original_source_and_build_algorithms_unchanged": True},
                "whole_forward_and_reverse_inverses": True}
    put(args.output / "CONTROL_BINDINGS.json", enc(relation))
    for path, (before, expected_pin) in watched.items():
        p = Path(path)
        need(physical(p) == before and pin(p.read_bytes()) == expected_pin and physical(p) == before,
             "all complete original inputs retained")
    report = {"schema": "heptatorch.offline-release.build.v1", "status": "PASS_COMPLETE_SELF_CONTAINED132",
              "archive": archive_pin, "manifest": manifest_row, "installer": installer_row, "entry": entry_row,
              "source_files": 113, "client_files": 16, "payload_files": 132, "decoded_bytes": manifest["decoded_bytes"],
              "all_complete_original_inputs_unchanged": True, "native_executed": False, "compiler_executed": False,
              "CPU_seconds": time.process_time() - cpu, "wall_seconds": time.monotonic() - start,
              "limits": {"CPU_seconds": 60, "wall_seconds": 90, "AS_bytes": 512 << 20, "nice": 19}}
    put(args.output / "BUILD_REPORT.json", enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)
    signal.alarm(0)


if __name__ == "__main__":
    main()
