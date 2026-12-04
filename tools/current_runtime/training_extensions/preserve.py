#!/usr/bin/env python3
"""Preserve explicit completed execution roots and verify every archived byte."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def preserve(roots, success_path, build_directories, output):
    success = json.loads(success_path.read_bytes())
    if success["status"] not in ("SCOPED_PASS", "PASS_COMBINED_NATIVE_EXECUTION"):
        raise ValueError("the named completed qualification did not pass")
    selected = {}
    original_paths = {}

    def add(path, name):
        if path.is_symlink() or not path.is_file():
            raise ValueError("only regular source/evidence files are accepted: " + str(path))
        path = path.absolute()
        member = PurePosixPath(name)
        if member.is_absolute() or ".." in member.parts or name in selected:
            raise ValueError("duplicate or unsafe archive member: " + name)
        selected[name] = path
        original_paths[str(path)] = name

    for prefix, root in roots.items():
        if root.is_file():
            add(root, prefix + "/" + root.name)
        else:
            for path in sorted(root.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    add(path, prefix + "/" + path.relative_to(root).as_posix())
    pins = dict(success.get("input_pins", {}))
    for directory in build_directories:
        receipt = json.loads((directory / "build.json").read_bytes())
        if receipt["status"] != "PASS_NATIVE_BUILD_ONLY":
            raise ValueError("incomplete native build")
        for path, row in receipt["inputs"].items():
            if path in pins and pins[path] != row["sha256"]:
                raise ValueError("inconsistent input identities")
            pins[path] = row["sha256"]
    for original, pin in sorted(pins.items()):
        path = Path(original)
        if sha(path.read_bytes()) != pin:
            raise ValueError("bound input changed: " + original)
        if str(path.absolute()) not in original_paths:
            name = "inputs/" + pin + "/" + path.name
            if name in selected:
                if selected[name].read_bytes() != path.read_bytes():
                    raise ValueError("input identity collision")
            else:
                add(path, name)
    output.mkdir(parents=True, exist_ok=False)
    archive = output / "evidence.tar.xz"
    members = []
    with tarfile.open(archive, "w:xz", preset=6) as stream:
        for name, path in sorted(selected.items()):
            raw = path.read_bytes()
            mode = stat.S_IMODE(path.stat().st_mode)
            item = tarfile.TarInfo(name)
            item.size, item.mode = len(raw), mode
            stream.addfile(item, io.BytesIO(raw))
            members.append({"name": name, "original_path": str(path), "bytes": len(raw),
                            "sha256": sha(raw), "mode": mode})
    expected = {row["name"]: row for row in members}
    seen = set()
    with tarfile.open(archive, "r:xz") as stream:
        for item in stream:
            if not item.isfile() or item.name not in expected or item.name in seen:
                raise ValueError("unexpected archive member")
            row = expected[item.name]
            raw = stream.extractfile(item).read()
            if (len(raw), sha(raw), item.mode) != (row["bytes"], row["sha256"], row["mode"]):
                raise ValueError("archive bytes or mode changed")
            if raw != selected[item.name].read_bytes():
                raise ValueError("original evidence changed during preservation")
            seen.add(item.name)
    if seen != expected.keys():
        raise ValueError("incomplete archive readback")
    result = {"schema": "heptatorch.native-extension-evidence.v1",
              "status": "PASS_COMPLETE_ARCHIVE_READBACK", "archive": archive.name,
              "archive_sha256": sha(archive.read_bytes()), "archive_bytes": archive.stat().st_size,
              "source_sha256": success["source_sha256"], "native_sha256": success["native_sha256"],
              "successful_report_original_path": str(success_path),
              "successful_report_sha256": sha(success_path.read_bytes()),
              "members": members, "member_count": len(members),
              "uncompressed_bytes": sum(row["bytes"] for row in members),
              "all_bytes_and_modes_read_back": True,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    (output / "archive-manifest.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    (output / "qualification.json").write_bytes(success_path.read_bytes())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", required=True, help="archive-prefix=absolute-source-directory")
    parser.add_argument("--success", type=Path, required=True)
    parser.add_argument("--build", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    roots = {}
    for entry in args.root:
        name, raw = entry.split("=", 1)
        if name in roots:
            raise ValueError("duplicate archive root")
        roots[name] = Path(raw).absolute()
    report = preserve(roots, args.success.absolute(), args.build, args.output.absolute())
    print(json.dumps({key: value for key, value in report.items() if key != "members"}, sort_keys=True))


if __name__ == "__main__":
    main()
