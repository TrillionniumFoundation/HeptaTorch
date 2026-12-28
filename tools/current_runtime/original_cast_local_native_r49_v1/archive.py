#!/usr/bin/env python3
"""Preserve complete local run files in a content-verified evidence archive."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def identity(stream):
    digest, size = hashlib.sha256(), 0
    for block in iter(lambda: stream.read(1 << 20), b""):
        digest.update(block)
        size += len(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


def file_identity(path):
    if not path.is_file() or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("regular evidence file required: " + str(path))
    with path.open("rb") as stream:
        return identity(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    if output.exists():
        raise ValueError("fresh archive output required")
    files, paths, populations = {}, {}, []
    names = [p.name for p in args.run]
    if len(names) != len(set(names)):
        raise ValueError("distinct run directory names required")
    for directory in args.run:
        directory = directory.absolute()
        if not directory.is_dir() or directory in output.parents or output in directory.parents:
            raise ValueError("separate existing input directory required")
        for path in sorted(directory.rglob("*")):
            if path.is_dir() and not path.is_symlink():
                continue
            name = directory.name + "/" + path.relative_to(directory).as_posix()
            files[name], paths[name] = file_identity(path), path
        report = directory / "REPORT.json"
        if report.exists():
            value = json.loads(report.read_bytes())
            populations.append({"run": directory.name, "status": value["status"],
                                "native": value["native"], "population": value["population"],
                                "client_role": value["client_role"], "counts": value["counts"],
                                "complete_selected_population": value["complete_selected_population"]})
        else:
            note = json.loads((directory / "INTERRUPTED.json").read_bytes())
            populations.append({"run": directory.name, "status": note["status"],
                                "complete_selected_population": False, "interrupted": note})
    output.mkdir(parents=True, exist_ok=False)
    archive = output / "EXECUTIONS.tar.xz"
    with tarfile.open(archive, "x:xz", preset=6) as tar:
        for name, path in paths.items():
            info = tar.gettarinfo(str(path), arcname=name)
            if not info.isfile():
                raise ValueError("archive member must be regular")
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            info.mode = 0o644
            with path.open("rb") as stream:
                tar.addfile(info, stream)
    with tarfile.open(archive, "r:xz") as tar:
        members = tar.getmembers()
        if len(members) != len(files) or {m.name for m in members} != set(files):
            raise ValueError("complete archive inventory differs")
        for member in members:
            if not member.isfile():
                raise ValueError("nonregular readback member")
            with tar.extractfile(member) as stream:
                if identity(stream) != files[member.name]:
                    raise ValueError("complete archive member changed: " + member.name)
    result = {"schema": "heptatorch.original-cast-local-evidence-archive.v1",
              "archive": {"file": archive.name, **file_identity(archive)}, "original_files": files,
              "populations": populations, "complete_readback_verified": True,
              "raw_bytes": sum(p["bytes"] for p in files.values()),
              "archiving_changes_no_execution_status": True, "full_PyTorch_qualification": False}
    with (output / "INDEX.json").open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"status": "PASS_COMPLETE_ARCHIVE_READBACK", "members": len(files),
                      "raw_bytes": result["raw_bytes"], "archive": result["archive"]}, sort_keys=True))


if __name__ == "__main__":
    main()
