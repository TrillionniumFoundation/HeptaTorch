#!/usr/bin/env python3
"""Read every retained archive member and cross-check the original build/qualification identities."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    a = p.parse_args()
    manifest = json.loads((a.directory / "archive.json").read_bytes())
    archive = a.directory / "evidence.tar.xz"
    with archive.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == manifest["archive_sha256"]
    assert archive.stat().st_size == manifest["archive_bytes"]
    expected = {r["path"]: r for r in manifest["members"]}
    assert len(expected) == len(manifest["members"]) == manifest["member_count"]
    retained = {}
    with tarfile.open(archive, "r:xz") as source:
        observed = set()
        for member in source:
            assert member.isfile() and member.name not in observed and member.name in expected
            observed.add(member.name)
            raw = source.extractfile(member).read()
            assert len(raw) == expected[member.name]["bytes"] == member.size
            assert digest(raw) == expected[member.name]["sha256"]
            if member.name in {"qualification/qualification.json", "build1/native/build.json",
                              "build2/native/build.json", "parent/build.json",
                              "original-compiler-refusal/native/build.json"}:
                retained[member.name] = json.loads(raw)
        assert observed == expected.keys()
    r = retained["qualification/qualification.json"]
    one, two = retained["build1/native/build.json"], retained["build2/native/build.json"]
    assert one["status"] == two["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert one["source_sha256"] == two["source_sha256"] == r["source_sha256"] == manifest["source_sha256"]
    assert one["native_sha256"] == two["native_sha256"] == r["native_sha256"] == manifest["native_sha256"]
    assert [u["object_sha256"] for u in one["units"]] == [u["object_sha256"] for u in two["units"]]
    assert len(one["units"]) == len(two["units"]) == manifest["native_units"] == 16
    assert retained["parent/build.json"]["native_sha256"] == r["parent_native_sha256"]
    assert retained["original-compiler-refusal/native/build.json"]["status"] == "FAIL"
    assert r["status"] == "SCOPED_PASS" and r["native_executed"] and r["pytorch_executed"]
    assert all(r["oracle_checks"].values()) and r["source_admission"]["graph_operation"] == 54
    assert r["autograd_cases"] == 390 and r["seeded_backward_rounds"] == 906
    assert r["special_scalar_pairs"] == 324 and r["graph_compositions"] == 30
    assert r["round_regression_cases"] == 120 and r["round_regression_elements"] == 194602
    assert r["frames"] == 12106 and len(r["actual_resource_controls"]) == 1
    assert digest((a.directory / "summary.json").read_bytes()) == manifest["qualification_sha256"]
    result = {"schema": "heptatorch.abs-f32-autograd-archive-readback.v1", "status": "PASS_RETAINED_EVIDENCE",
              "archive_sha256": manifest["archive_sha256"], "member_count": len(expected),
              "native_sha256": r["native_sha256"], "two_cold_build_objects_match": True,
              "original_compiler_refusal_retained": True, "new_native_execution": False,
              "canonical_credit": False}
    (a.directory / "verification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
