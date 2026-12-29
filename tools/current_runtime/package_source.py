#!/usr/bin/env python3
"""Export a complete indexed HIA assembly for the existing portable builder.

All source/client bytes stay unchanged. The portable archive uses relative
member names and the r50 loader's package format, also used by r51. Packaging
does not establish semantic or native qualification.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

GROUPS = {"source82": "source82", "client14": "client14",
          "canonical_client14": "canonical-client14"}
COUNTS = {"source82": 82, "client14": 14, "canonical_client14": 14}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def read(path, expected=None):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlinked input")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "regular input required")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) == getattr(current, k)
             for k in fields), "input changed during read")
    if expected is not None:
        need(identity(raw) == {k: expected[k] for k in ("bytes", "sha256")},
             "complete input identity differs: " + str(path))
    return raw


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--native", type=Path)
    parser.add_argument("--build-record", type=Path)
    args = parser.parse_args(argv)
    need(bool(args.native) == bool(args.build_record), "supply both native and build record")
    out = Path(os.path.abspath(args.output))
    need(not out.exists() and not any(p.is_symlink() for p in (out, *out.parents)),
         "fresh ordinary output required")
    index_raw = read(args.source_index)
    original = json.loads(index_raw, object_pairs_hook=unique)
    payloads, sources = {}, {}
    for group, directory in GROUPS.items():
        need(len(original[group]) == COUNTS[group], "complete 82 + 14 + 14 assembly required")
        for name, row in original[group].items():
            relative = PurePosixPath(name)
            need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
                 "normalized indexed name required")
            member = directory + "/" + name
            need(member not in payloads, "duplicate source member")
            sources[member] = row
            payloads[member] = read(row["path"], row)
    package = {"schema": "heptatorch.current96-r50.source.v1",
               "files": {name: identity(raw) for name, raw in sorted(payloads.items())}}
    report = {"schema": "heptatorch.portable-source-export.v1",
              "source_index": {"path": str(args.source_index), **identity(index_raw)},
              "source_files": len(payloads), "source_bytes": sum(map(len, payloads.values())),
              "complete_SOURCE_admission": None, "compiler_executed": False,
              "native_executed": False, "full_pytorch_rewrite_complete": False}
    if args.native:
        build_raw = read(args.build_record)
        build = json.loads(build_raw, object_pairs_hook=unique)
        native = read(args.native)
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
             and build["all_inputs_unchanged"] is True,
             "completed fresh original build required")
        need(len(build["units"]) == 64 and len(build["processes"]) == 65
             and all(type(p["exit_code"]) is int and p["exit_code"] == 0
                     and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"] == 0
                     for p in build["processes"]),
             "all 64 compiler processes and linker must complete")
        need(build["source_sha256"] == original["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"],
             "native build uses another runtime")
        manifest = json.loads(payloads["source82/tools/current_runtime/source/manifest.json"],
                              object_pairs_hook=unique)
        need(len(manifest["units"]) == 64, "complete portable unit population")
        for unit, compiled in zip(manifest["units"], build["units"]):
            name = "source82/tools/current_runtime/source/" + unit["path"]
            need(unit["name"] == compiled["name"]
                 and identity(payloads[name])["sha256"] == unit["sha256"] == compiled["source_sha256"],
                 "portable partition differs from the compiled unit")
        need(identity(native) == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]},
             "native image differs from build record")
        package["native"] = identity(native)
        report.update(native=identity(native), build_record=identity(build_raw))
    out.mkdir(parents=True)
    archive_path = out / "SOURCE.tar.xz"
    with tarfile.open(archive_path, "w:xz", format=tarfile.USTAR_FORMAT, preset=6) as archive:
        for name, raw in sorted(payloads.items()):
            member = tarfile.TarInfo(name)
            member.size, member.mode, member.mtime = len(raw), 0o644, 0
            archive.addfile(member, io.BytesIO(raw))
    package["archive"] = {"path": "SOURCE.tar.xz", **identity(read(archive_path))}
    write_json(out / "SOURCE_INDEX.json", package)
    loader_path = Path(__file__).with_name("r50.py")
    spec = importlib.util.spec_from_file_location("_portable_source_loader", loader_path)
    loader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loader)
    _, _, _, restored = loader.load_package(out)
    need(restored == payloads, "portable loader did not reconstruct every source byte")
    for member, row in sources.items():
        need(read(row["path"], row) == payloads[member], "source changed during export")
    need(read(args.source_index) == index_raw, "source index changed during export")
    if args.native:
        need(read(args.native) == native and read(args.build_record) == build_raw,
             "native build inputs changed during export")
    report.update(status="PASS_COMPLETE_PORTABLE_SOURCE_EXPORT", archive=package["archive"],
                  portable_index=identity(read(out / "SOURCE_INDEX.json")),
                  all110_source_bytes_unchanged=True, original_loader_readback=True)
    write_json(out / "PACKAGE_REVIEW.json", report)
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
