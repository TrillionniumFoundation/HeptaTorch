#!/usr/bin/env python3
"""Bind two native builds and the complete actual abs qualification in one archive."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build1", "build2", "qualification", "parent-build", "failed-build", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    first = json.loads((a.build1 / "native/build.json").read_bytes())
    second = json.loads((a.build2 / "native/build.json").read_bytes())
    report = json.loads((a.qualification / "qualification.json").read_bytes())
    parent = json.loads((a.parent_build / "build.json").read_bytes())
    failure = json.loads((a.failed_build / "native/build.json").read_bytes())
    assert first["status"] == second["status"] == parent["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert first["source_sha256"] == second["source_sha256"] == report["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"] == report["native_sha256"]
    assert first["objects_reused"] == second["objects_reused"] == 0
    assert [u["object_sha256"] for u in first["units"]] == [u["object_sha256"] for u in second["units"]]
    assert parent["native_sha256"] == report["parent_native_sha256"]
    assert report["status"] == "SCOPED_PASS" and all(report["oracle_checks"].values())
    assert failure["status"] == "FAIL"
    files = {}
    for prefix, root in (("build1", a.build1), ("build2", a.build2),
                         ("qualification", a.qualification), ("parent", a.parent_build),
                         ("original-compiler-refusal", a.failed_build)):
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("symlink in retained evidence: " + str(path))
            if path.is_file():
                files[prefix + "/" + path.relative_to(root).as_posix()] = path
    for name, digest in report["input_pins"].items():
        path = Path(name)
        assert sha(path) == digest
        files["executed-inputs/" + digest + "/" + path.name] = path
    archive = a.output / "evidence.tar.xz"
    inventory = []
    with tarfile.open(archive, "w:xz", preset=3) as target:
        for name, path in sorted(files.items()):
            info = target.gettarinfo(str(path), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                target.addfile(info, stream)
            inventory.append({"path": name, "bytes": path.stat().st_size, "sha256": sha(path)})
    receipt = {"schema": "heptatorch.abs-f32-autograd-archive.v1", "status": "RETAINED_ACTUAL_EXECUTION",
               "archive_sha256": sha(archive), "archive_bytes": archive.stat().st_size,
               "members": inventory, "member_count": len(inventory),
               "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
               "two_cold_build_objects_match": True, "native_units": len(first["units"]),
               "qualification_sha256": sha(a.qualification / "qualification.json"),
               "original_failures_retained": ["original-compiler-refusal"], "canonical_credit": False}
    (a.output / "archive.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    (a.output / "summary.json").write_bytes((a.qualification / "qualification.json").read_bytes())
    print(json.dumps({k: receipt[k] for k in ("status", "archive_sha256", "archive_bytes", "member_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
