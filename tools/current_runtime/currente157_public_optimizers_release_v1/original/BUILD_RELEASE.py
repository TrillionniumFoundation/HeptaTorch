#!/usr/bin/env python3
"""Package all113 verified source files, validated client14 and exact native image."""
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

PROFILE = {"bytes": 129472, "sha256": "6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"}
RUNTIME = {"bytes": 15869210, "sha256": "8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"}
IMAGE = {"bytes": 16445440, "sha256": "663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"}
CAPTURE_INDEX = {"bytes": 4624, "sha256": "937073c9546031e0b322f2a421e88ccfe044a3361d25f606df5554aa1c0e74bc"}
ENTRY = {"bytes": 11421, "sha256": "a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}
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
    need(profile["source_counts"] == {"functions": 4540, "blocks": 44506, "instructions": 210363, "units_planned": 64}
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
    need(len(client_rows) == 14 and {p.name for p in args.client.glob("*.py")} == {Path(r["path"]).name for r in client_rows},
         "complete actually validated client14")
    for row in client_rows:
        name = Path(row["path"]).name
        sources["client/heptatorch/" + name] = (args.client / name, row, 0o644)
    sources["bin/heptatorch"] = (args.image, IMAGE, 0o755)
    sources["LICENSE"] = (args.license, LICENSE, 0o644)
    sources["NOTICE"] = (args.notice, NOTICE, 0o644)
    need(len(sources) == 130 and not args.output.exists(), "complete new release identity")
    args.output.mkdir(parents=True, exist_ok=False)
    archive_path = args.output / "HeptaTorch_current8b83_mov32_f64_rank64_sgd_duplicates_release_v1.zip"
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
        need(len(archive.infolist()) == 130, "complete ZIP population")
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
    manifest = {"schema": "heptatorch.offline-runtime-release.v1", "name": "current8b83_mov32_f64_rank64_sgd_duplicates_release_v1",
                "platform": {"os": "linux", "machine": "x86_64"}, "source_runtime": RUNTIME,
                "source_profile": PROFILE, "source_counts": profile["source_counts"], "image": IMAGE,
                "source_file_count": 113, "client_file_count": 14, "file_count": 130,
                "decoded_bytes": sum(r["bytes"] for r in rows), "archive": archive_pin, "parts": parts, "files": rows,
                "original14_limits": profile["original14_limits"],
                "source_commit": None,
                "source_binding": "complete root v2 113-file package and exact runtime/profile hashes; publication handled separately",
                "native_build_original_report": {"bytes": 215980, "sha256": "55c7c8e5924e6e7836a3d1d873413c078f9d6c164f6fb522ea13740c833958b8"},
                "source_package_unchanged": True, "client_from_complete_F64_rank64_native20_and_duplicate_SGD_binding": CAPTURE_INDEX,
                "compiler_bootstrap_commit": "4310ce67f0f5d4b2e80e3161e37452e92800f6fe",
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
    old = 'EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}'
    new = "EXPECTED_PROFILE = " + json.dumps(PROFILE, separators=(",", ":"))
    need(entry_raw.decode().count(old) == 1, "one exact original entry binding")
    entry = entry_raw.decode().replace(old, new).encode()
    need(entry.decode().replace(new, old).encode() == entry_raw
         and pin(entry) == {"bytes": 11422, "sha256": "7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e"},
         "exact separately bound new-compiler source entry")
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
    report = {"schema": "heptatorch.offline-release.build.v1", "status": "PASS_COMPLETE_SELF_CONTAINED130",
              "archive": archive_pin, "manifest": manifest_row, "installer": installer_row, "entry": entry_row,
              "source_files": 113, "client_files": 14, "payload_files": 130, "decoded_bytes": manifest["decoded_bytes"],
              "all_complete_original_inputs_unchanged": True, "native_executed": False, "compiler_executed": False,
              "CPU_seconds": time.process_time() - cpu, "wall_seconds": time.monotonic() - start,
              "limits": {"CPU_seconds": 60, "wall_seconds": 90, "AS_bytes": 512 << 20, "nice": 19}}
    put(args.output / "BUILD_REPORT.json", enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)
    signal.alarm(0)


if __name__ == "__main__":
    main()
