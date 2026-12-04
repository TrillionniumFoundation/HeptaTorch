#!/usr/bin/env python3
"""Archive completed native builds and original executions, then read every byte."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--builds", type=Path, required=True)
    p.add_argument("--executions", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    assert a.repository.is_dir() and a.builds.is_dir() and a.executions.is_dir()
    success = json.loads((a.executions / "run-b/qualification.json").read_bytes())
    original_failure = json.loads((a.executions / "run-a/failure.json").read_bytes())
    assert success["status"] == "SCOPED_PASS" and original_failure["status"] == "FAIL"
    roots = {"builds": a.builds.resolve(), "executions": a.executions.resolve(),
             "source": a.repository.resolve() / "tools/current_runtime/rounding_gradients"}
    selected = {}
    originals = {}

    def insert(path, member):
        path = path.resolve()
        assert path.is_file() and not path.is_symlink()
        assert member not in selected or selected[member] == path
        selected[member] = path
        originals[str(path)] = member

    for prefix, root in roots.items():
        for path in sorted(root.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                insert(path, prefix + "/" + path.relative_to(root).as_posix())

    pins = dict(success["input_pins"])
    for name in ("common854", "candidate-a", "candidate-b"):
        receipt = json.loads((a.builds / name / "native/build.json").read_bytes())
        assert receipt["status"] == "PASS_NATIVE_BUILD_ONLY"
        for path, row in receipt["inputs"].items():
            if path in pins:
                assert pins[path] == row["sha256"]
            pins[path] = row["sha256"]
    for original, wanted in sorted(pins.items()):
        path = Path(original)
        raw = path.read_bytes()
        assert digest(raw) == wanted, original
        if str(path.resolve()) not in originals:
            insert(path, "inputs/" + wanted + "/" + path.name)

    a.output.mkdir(parents=True, exist_ok=False)
    archive = a.output / "rounding-gradients.tar.xz"
    members = []
    with tarfile.open(archive, "w:xz", preset=6) as tf:
        for member, path in sorted(selected.items()):
            raw = path.read_bytes()
            mode = stat.S_IMODE(path.stat().st_mode)
            record = {"name": member, "bytes": len(raw), "sha256": digest(raw),
                      "mode": mode, "original_path": str(path)}
            item = tarfile.TarInfo(member)
            item.size = len(raw)
            item.mode = mode
            tf.addfile(item, io.BytesIO(raw))
            members.append(record)
    by_name = {row["name"]: row for row in members}
    seen = set()
    with tarfile.open(archive, "r:xz") as tf:
        for member in tf:
            assert member.isfile() and member.name in by_name and member.name not in seen
            row = by_name[member.name]
            raw = tf.extractfile(member).read()
            assert len(raw) == member.size == row["bytes"]
            assert member.mode == row["mode"] and digest(raw) == row["sha256"]
            assert selected[member.name].read_bytes() == raw
            seen.add(member.name)
    assert seen == set(by_name)
    manifest = {"schema": "heptatorch.rounding-gradients-archive.v1",
                "status": "PASS_COMPLETE_ARCHIVE_READBACK", "archive": archive.name,
                "archive_bytes": archive.stat().st_size, "archive_sha256": digest(archive.read_bytes()),
                "members": members, "member_count": len(members),
                "uncompressed_bytes": sum(row["bytes"] for row in members),
                "native_sha256": success["native_sha256"], "source_sha256": success["source_sha256"],
                "original_failed_run_preserved": True, "successful_run": "executions/run-b",
                "all_bytes_and_modes_read_back": True,
                "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    (a.output / "archive-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (a.output / "qualification.json").write_bytes((a.executions / "run-b/qualification.json").read_bytes())
    (a.output / "cold-reproduction.json").write_bytes((a.executions / "cold-reproduction.json").read_bytes())
    print(json.dumps({key: value for key, value in manifest.items() if key != "members"}, sort_keys=True))


if __name__ == "__main__":
    main()
