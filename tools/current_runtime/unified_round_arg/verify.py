#!/usr/bin/env python3
"""Read back the archived common853 execution; perform no new native runs."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    a = parser.parse_args()
    index = json.loads((a.evidence / "archive.json").read_text())
    members = json.loads((a.evidence / "members.json").read_text())
    pieces = []
    for part in index["parts"]:
        raw = (a.evidence / part["path"]).read_bytes()
        assert len(raw) == part["bytes"] and sha(raw) == part["sha256"]
        pieces.append(raw)
    packed = b"".join(pieces)
    assert len(packed) == index["bytes"] and sha(packed) == index["sha256"]
    assert sha((a.evidence / "members.json").read_bytes()) == index["members_sha256"]
    with tarfile.open(fileobj=io.BytesIO(packed), mode="r:xz") as archive:
        actual = archive.getmembers()
        assert len(actual) == len(members)
        for member, expected in zip(actual, members):
            assert member.isfile() and member.name == expected["path"]
            raw = archive.extractfile(member).read()
            assert len(raw) == expected["bytes"] and sha(raw) == expected["sha256"]
        run = json.loads(archive.extractfile("qualification-v1/run.json").read())
        assert run["status"] == "SCOPED_PASS" and len(run["suites"]) == 13
        builds = [json.loads(archive.extractfile(f"build{n}/native/build.json").read()) for n in (1, 2)]
        assert builds[0]["source_sha256"] == builds[1]["source_sha256"] == run["source_sha256"]
        assert builds[0]["native_sha256"] == builds[1]["native_sha256"] == run["native_sha256"]
        assert [(u["name"], u["object_sha256"]) for u in builds[0]["units"]] == [(u["name"], u["object_sha256"]) for u in builds[1]["units"]]
        inner_files = 0
        for suite in run["suites"]:
            assert suite["exit_code"] == 0 and suite["status"] == "SCOPED_PASS"
            assert suite["native_sha256"] == run["native_sha256"]
            entry = suite["archive"]
            raw = archive.extractfile("qualification-v1/archives/" + entry["path"]).read()
            assert len(raw) == entry["bytes"] and sha(raw) == entry["sha256"]
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as nested:
                actual_inner = nested.getmembers()
                assert [m.name for m in actual_inner] == [r["path"] for r in entry["members"]]
                for member, expected in zip(actual_inner, entry["members"]):
                    payload = nested.extractfile(member).read()
                    assert member.isfile() and len(payload) == expected["bytes"] and sha(payload) == expected["sha256"]
                    inner_files += 1
                receipt = nested.extractfile("qualification.json").read()
                assert sha(receipt) == suite["qualification_sha256"]
                observed = json.loads(receipt)
                assert observed["status"] == "SCOPED_PASS" and observed["native_sha256"] == run["native_sha256"]
                assert observed["source_sha256"] == run["source_sha256"]
    result = {"status": "ARCHIVED_EXECUTION_READBACK_VERIFIED", "native_execution_performed_now": False,
              "members": len(members), "nested_members": inner_files, "suites": len(run["suites"]),
              "matrix_cases": run["matrix_cases"], "actual_resource_controls": run["actual_resource_controls"],
              "source_sha256": run["source_sha256"], "native_sha256": run["native_sha256"],
              "archive_sha256": index["sha256"], "canonical_credit": False}
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
