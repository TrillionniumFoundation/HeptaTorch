#!/usr/bin/env python3
"""Archive and verify fresh executions after loss of the pre-restart evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def validate(one, two, mixed, add):
    assert one["status"] == two["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert one["objects_reused"] == two["objects_reused"] == 0
    assert len(one["units"]) == len(two["units"]) == 16
    assert [unit["object_sha256"] for unit in one["units"]] == [unit["object_sha256"] for unit in two["units"]]
    assert one["source_sha256"] == two["source_sha256"] == mixed["source_sha256"] == add["source_sha256"]
    assert one["source_sha256"] == "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
    assert one["native_sha256"] == two["native_sha256"] == mixed["native_sha256"] == add["native_sha256"]
    for item in (mixed, add):
        assert item["status"] == "SCOPED_PASS" and item["native_executed"] and item["pytorch_executed"]
        assert len(item["oracle_checks"]) == 11 and all(item["oracle_checks"].values())
    assert mixed["mixed_cases"] == 950 and mixed["chain_cases"] == mixed["fanout_cases"] == 475
    assert mixed["retained_cases"] == 50 and mixed["retained_backward_rounds"] == 150
    assert mixed["frames"] == 21931 and mixed["mixed_elements"] == 39100
    assert add["cases"] == 686 and add["elements"] == 32864 and add["frames"] == 11007


def failure_check(report, context, image, forward):
    assert report["status"] == "FAIL"
    assert context["left"] == "trunc" and context["mode"] == "fanout" and context["fixture"] == 2
    assert context["right"] == ("trunc" if forward else "abs")
    assert context["stage"] == ("forward" if forward else "gradient")
    assert context["actual_hex"] == "0000c07f"
    assert context["expected_hex"] == ("2143c57f" if forward else "0000c0ff")
    assert context["input_hex"] == "2143c57f" and context["seed_hex"] == "0000807f"
    assert context["native_sha256"] == image["native_sha256"]


def archive(a):
    def read(root, name):
        return json.loads((root / name).read_bytes())
    one, two = read(a.build1, "native/build.json"), read(a.build2, "native/build.json")
    mixed, add = read(a.mixed, "qualification.json"), read(a.add, "qualification.json")
    validate(one, two, mixed, add)
    failure_check(read(a.forward_failure, "failure.json"), read(a.forward_failure, "failure-context.json"),
                  read(a.parent, "native/build.json"), True)
    failure_check(read(a.backward_failure, "failure.json"), read(a.backward_failure, "failure-context.json"),
                  read(a.add_build, "native/build.json"), False)
    files = {}
    for name, root in (("build1", a.build1), ("build2", a.build2), ("mixed", a.mixed), ("add", a.add),
                       ("expanded858", a.parent), ("forward-only-fix", a.add_build),
                       ("reproduced-forward-failure", a.forward_failure),
                       ("reproduced-backward-failure", a.backward_failure)):
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("symlink in retained evidence: " + str(path))
            if path.is_file():
                files[name + "/" + path.relative_to(root).as_posix()] = path
    for item in (mixed, add):
        for name, expected in item["input_pins"].items():
            path = Path(name)
            assert sha(path) == expected
            files["executed-inputs/" + expected + "/" + path.name] = path
    for path in a.source_review:
        assert json.loads(path.read_bytes())["status"] == "PASS_SOURCE_REVIEW"
        files["independent-source-review/" + path.name] = path
    files["recovery/RECOVERY_20261204.md"] = a.recovery_record
    files["archive-tool/mixed_evidence.py"] = Path(__file__).resolve()
    a.output.mkdir(parents=True, exist_ok=False)
    archive_path = a.output / "evidence.tar.xz"
    inventory = []
    with tarfile.open(archive_path, "w:xz", preset=3) as target:
        for name, original in sorted(files.items()):
            info = target.gettarinfo(str(original), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with original.open("rb") as stream:
                target.addfile(info, stream)
            inventory.append({"path": name, "bytes": original.stat().st_size, "sha256": sha(original)})
    report = {"schema": "heptatorch.unified-mixed-add-recovery-archive.v1", "status": "RETAINED_ACTUAL_EXECUTION",
              "archive_sha256": sha(archive_path), "archive_bytes": archive_path.stat().st_size,
              "member_count": len(inventory), "members": inventory,
              "source_sha256": mixed["source_sha256"], "native_sha256": mixed["native_sha256"],
              "native_units": len(one["units"]), "two_cold_build_objects_match": True,
              "fresh_execution_after_restart": True, "pre_restart_archive_retained": False,
              "mixed_cases": mixed["mixed_cases"], "retained_cases": mixed["retained_cases"],
              "retained_backward_rounds": mixed["retained_backward_rounds"],
              "add_cases": add["cases"], "add_elements": add["elements"],
              "frames": mixed["frames"] + add["frames"],
              "reproduced_failures_retained": ["reproduced-forward-failure", "reproduced-backward-failure"],
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "archive.json", report)
    save(a.output / "summary.json", {"schema": "heptatorch.unified-mixed-add-recovery-summary.v1",
                                    "fresh_execution_after_restart": True, "mixed": mixed, "add": add})
    print(json.dumps({key: report[key] for key in ("status", "archive_sha256", "archive_bytes", "member_count")}, sort_keys=True))


def verify(directory):
    report = json.loads((directory / "archive.json").read_bytes())
    path = directory / "evidence.tar.xz"
    assert sha(path) == report["archive_sha256"] and path.stat().st_size == report["archive_bytes"]
    expected = {row["path"]: row for row in report["members"]}
    assert len(expected) == len(report["members"]) == report["member_count"]
    selected = {"build1/native/build.json", "build2/native/build.json", "mixed/qualification.json", "add/qualification.json",
                "reproduced-forward-failure/failure.json", "reproduced-forward-failure/failure-context.json",
                "reproduced-backward-failure/failure.json", "reproduced-backward-failure/failure-context.json",
                "expanded858/native/build.json", "forward-only-fix/native/build.json"}
    records = {}
    with tarfile.open(path, "r:xz") as source:
        seen = set()
        for member in source:
            assert member.isfile() and member.name not in seen and member.name in expected
            seen.add(member.name)
            raw = source.extractfile(member).read()
            assert len(raw) == member.size == expected[member.name]["bytes"]
            assert digest(raw) == expected[member.name]["sha256"]
            if member.name in selected:
                records[member.name] = json.loads(raw)
        assert seen == expected.keys()
    one, two = records["build1/native/build.json"], records["build2/native/build.json"]
    mixed, add = records["mixed/qualification.json"], records["add/qualification.json"]
    validate(one, two, mixed, add)
    failure_check(records["reproduced-forward-failure/failure.json"],
                  records["reproduced-forward-failure/failure-context.json"], records["expanded858/native/build.json"], True)
    failure_check(records["reproduced-backward-failure/failure.json"],
                  records["reproduced-backward-failure/failure-context.json"], records["forward-only-fix/native/build.json"], False)
    assert report["native_sha256"] == one["native_sha256"] and report["source_sha256"] == one["source_sha256"]
    assert report["frames"] == mixed["frames"] + add["frames"]
    assert report["fresh_execution_after_restart"] and report["pre_restart_archive_retained"] is False
    summary = json.loads((directory / "summary.json").read_bytes())
    assert summary["mixed"] == mixed and summary["add"] == add
    result = {"schema": "heptatorch.unified-mixed-add-recovery-archive-readback.v1", "status": "PASS_RETAINED_EVIDENCE",
              "archive_sha256": report["archive_sha256"], "member_count": report["member_count"],
              "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
              "two_cold_build_objects_match": True, "fresh_forward_and_backward_counterexamples_retained": True,
              "pre_restart_archive_retained": False, "mixed_cases": 950, "retained_cases": 50,
              "add_cases": 686, "frames": 32938, "new_native_execution": False, "canonical_credit": False}
    save(directory / "verification.json", result)
    print(json.dumps(result, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    make = sub.add_parser("archive")
    for name in ("build1", "build2", "mixed", "add", "parent", "add-build", "forward-failure", "backward-failure",
                 "recovery-record", "output"):
        make.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    make.add_argument("--source-review", type=lambda value: Path(value).resolve(), action="append", required=True)
    read = sub.add_parser("verify")
    read.add_argument("directory", type=Path)
    a = p.parse_args()
    if a.command == "archive":
        archive(a)
    else:
        verify(a.directory)


if __name__ == "__main__":
    main()
