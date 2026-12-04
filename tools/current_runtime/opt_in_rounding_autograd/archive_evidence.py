#!/usr/bin/env python3
"""Archive full rounding AD build/execution bytes and read every member back."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    return sha(path.read_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "build", "second-build", "qualification",
                 "retained", "retained-failure", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    first = json.loads((a.build / "native/build.json").read_bytes())
    second = json.loads((a.second_build / "native/build.json").read_bytes())
    report = json.loads((a.qualification / "qualification.json").read_bytes())
    retained = json.loads((a.retained / "qualification.json").read_bytes())
    failure = json.loads((a.retained_failure / "failure.json").read_bytes())
    assert first["status"] == second["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert report["status"] == retained["status"] == "SCOPED_PASS" and failure["status"] == "FAIL"
    assert all(report["oracle_checks"].values()) and all(retained["oracle_checks"].values())
    assert first["source_sha256"] == second["source_sha256"] == report["source_sha256"] == retained["source"]["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"] == report["native_sha256"] == retained["native_sha256"]
    assert [u["object_sha256"] for u in first["units"]] == [u["object_sha256"] for u in second["units"]]
    assert report["autograd_cases"] == report["no_grad_cases"] == 189
    assert report["seeded_backward_rounds"] == 756 and len(report["graph_compositions"]) == 75
    assert len(report["actual_resource_controls"]) == 3 and retained["cases"] == 6
    files = {}
    roots = {"parent854": a.parent, "build1": a.build, "build2": a.second_build,
             "qualification": a.qualification, "retained": a.retained, "retained-failure": a.retained_failure}
    for prefix, root in roots.items():
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("unexpected evidence symlink: " + str(path))
            if path.is_file():
                files[prefix + "/" + path.relative_to(root).as_posix()] = path
    # Preserve the exact invoked qualification and transitive pinned helpers.
    paths = set(report["input_pins"]) | set(retained["input_pins"])
    paths.update(str(p) for p in (a.repository / "tools/current_runtime/opt_in_rounding_autograd").glob("*.*"))
    paths.update(str(a.repository / name) for name in (
        "tests/integer_tensor_review/wire/protocol.py", "tests/integer_tensor_review/wire/owner_client.py",
        "tests/half_logical/native.py", "tests/pytorch_oracle.py", "compatibility/pytorch-oracle-lock.json",
        "compatibility/upstream-lock.json"))
    for value in sorted(paths):
        path = Path(value)
        if path.is_relative_to(a.repository):
            files["inputs/" + path.relative_to(a.repository).as_posix()] = path
        else:
            files["inputs/external/" + digest(path) + "/" + path.name] = path
    members = []
    archive = a.output / "evidence.tar.xz"
    with tarfile.open(archive, "w:xz", preset=6) as target:
        for name, path in sorted(files.items()):
            info = target.gettarinfo(str(path), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                target.addfile(info, stream)
            members.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path)})
    expected = {row["path"]: row for row in members}
    readback = []
    with tarfile.open(archive, "r:xz") as source:
        for member in source:
            assert member.isfile() and member.name in expected
            raw = source.extractfile(member).read()
            row = expected[member.name]
            assert len(raw) == member.size == row["bytes"] and sha(raw) == row["sha256"]
            readback.append(member.name)
    assert len(readback) == len(expected) and set(readback) == set(expected)
    summary = {"schema": "heptatorch.rounding-autograd-archive.v1", "status": "RETAINED_ACTUAL_EXECUTION",
               "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
               "native_units": len(first["units"]), "two_cold_build_objects_match": True,
               "autograd_cases": 189, "no_grad_cases": 189, "seeded_backward_rounds": 756,
               "graph_compositions": 75, "resource_controls": 3,
               "retained_cases": retained["cases"], "retained_backward_rounds": retained["seeded_backward_rounds"],
               "frames": report["frames"] + retained["frames"],
               "original_retained_harness_failure_preserved": True,
               "all_original_oracle_checks_passed": True,
               "archive_sha256": digest(archive), "archive_bytes": archive.stat().st_size,
               "members": members, "member_count": len(members),
               "complete_archive_readback_passed": True, "canonical_credit": False}
    (a.output / "archive.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    (a.output / "summary.json").write_text(json.dumps({k: v for k, v in summary.items() if k != "members"}, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "members"}, sort_keys=True))


if __name__ == "__main__":
    main()
