#!/usr/bin/env python3
"""Restore the complete activation history and replay every recorded native frame."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from qualify import child, pin, save, validate_frozen

ARCHIVE = {"bytes": 10078928, "sha256": "6c0d04641c91aed0901e8a935598db4d57ea2ee4b091f90237b26bca03820a4e"}
INVENTORY = {"bytes": 15217160, "sha256": "54086c50b521410f6f7c9799ddb8e98b3f87908a60d39416f16af96a32da3d22"}
FILES = 70767
CONTENT_BYTES = 1064434782


def restore(evidence, output):
    descriptor = json.loads((evidence / "archive.json").read_bytes())
    assert descriptor["archive"] == ARCHIVE and descriptor["inventory"] == INVENTORY
    assert descriptor["files"] == FILES and descriptor["content_bytes"] == CONTENT_BYTES
    parts = []
    for index, item in enumerate(descriptor["parts"]):
        assert item["path"] == "records.tar.xz.part" + str(index).zfill(3)
        raw = (evidence / item["path"]).read_bytes()
        assert pin(raw) == {key: item[key] for key in ("bytes", "sha256")}, item["path"]
        parts.append(raw)
    assert len(parts) == 5
    raw = b"".join(parts)
    assert pin(raw) == ARCHIVE
    output.mkdir(parents=True, exist_ok=False)
    rows, names, total, inventory = [], set(), 0, None
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert member.isfile() and not name.is_absolute() and name.parts
            assert str(name) == member.name and ".." not in name.parts and "\\" not in member.name
            assert member.name not in names and inventory is None
            names.add(member.name)
            content = archive.extractfile(member).read()
            assert len(content) == member.size
            target = output / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                assert stream.write(content) == len(content)
            total += len(content)
            if member.name == "inventory.json":
                assert pin(content) == INVENTORY
                inventory = json.loads(content)
            else:
                rows.append({"path": member.name, **pin(content)})
    assert len(names) == FILES and total == CONTENT_BYTES
    assert inventory["schema"] == "heptatorch.gelu2944.scientific-records.v1"
    assert inventory["files"] == rows
    validate_frozen(output / "frozen")
    return {"files": len(names), "content_bytes": total, "archive": ARCHIVE, "inventory": INVENTORY}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--evidence", type=Path, default=HERE / "evidence")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--materialize-only", action="store_true",
                        help="Validate and restore all original bytes without running the offline observers")
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    restored = output / "restored"
    inventory = restore(args.evidence.resolve(strict=True), restored)
    if args.materialize_only:
        report = {"status": "PASS_ARCHIVE_INTEGRITY", **inventory, "restored": str(restored),
                  "new_native_execution": False, "new_torch_execution": False}
        save(output / "report.json", report)
        print(json.dumps(report, sort_keys=True))
        return 0
    frozen = restored / "frozen"
    source = frozen / "source"
    reference = frozen / "reference/actual-v1"
    plan = json.loads((source / "frozen-plan.json").read_bytes())
    command = [sys.executable, "-I", "-S", "-B"]
    rows = []
    for label in ("baseline", "candidate-v2", "candidate-v3"):
        record = restored / label
        profile = json.loads((record / "profile.json").read_bytes())
        profile["bindings"] = str(restored / "baseline/client/heptatorch")
        assert len(profile["modules"]) == 12
        for name, expected in profile["modules"].items():
            assert pin((Path(profile["bindings"]) / name).read_bytes()) == expected, (label, name)
        control = output / label
        control.mkdir()
        save(control / "profile.json", profile)
        original = json.loads((record / "native-v1/report.json").read_bytes())
        expected_comparison = json.loads((record / "strict-comparison-v1/report.json").read_bytes())
        assert original["cases"] == original["sessions"] == 2944
        assert original["frames"] == 270972 and original["all_sessions_clean"]
        assert original["native_executed"] and not original["Torch_executed"]
        assert not original["body_failure_cases"]
        image = {key: profile["products"]["image"][key] for key in ("bytes", "sha256")}
        for case in plan["cases"]:
            transport = json.loads((record / "native-v1/cases" / case["id"] / "trace/transport.json").read_bytes())
            assert transport["binary_before"] == transport["binary_after"] == image
            assert not transport["automatic_request_retry"]
        replay_terminal = child(control, "replay", command + [str(source / "run.py"),
                                "--profile", str(control / "profile.json"), "--plan", str(source / "frozen-plan.json"),
                                "--observer", str(source / "observer.py"), "--replay", str(record / "native-v1"),
                                "--output", str(control / "replay")], 300)
        assert replay_terminal["exit_code"] == 0 and not replay_terminal["timed_out"]
        assert replay_terminal["stderr"]["bytes"] == 0, (label, replay_terminal)
        replay = json.loads((control / "replay/report.json").read_bytes())
        assert replay["cases"] == replay["sessions"] == 2944 and replay["frames"] == 270972
        assert not replay["native_executed"] and not replay["Torch_executed"]
        comparison_terminal = child(control, "compare", command + [str(source / "compare.py"),
                                    "--reference", str(reference), "--native", str(control / "replay"),
                                    "--plan", str(source / "frozen-plan.json"),
                                    "--output", str(control / "comparison")], 120)
        assert comparison_terminal["exit_code"] in (0, 1) and not comparison_terminal["timed_out"]
        assert comparison_terminal["stderr"]["bytes"] == 0
        comparison = json.loads((control / "comparison/report.json").read_bytes())
        assert comparison == expected_comparison, label
        assert comparison_terminal["exit_code"] == (0 if comparison["passed"] == 2944 else 1)
        rows.append({"label": label, "image": image, "passed": comparison["passed"],
                     "failed_ids": comparison["failed_ids"], "cases": 2944, "sessions": 2944,
                     "frames": replay["frames"], "comparison_fields": comparison["compared_fields"],
                     "historical_comparison_unchanged": True, "replay_terminal": replay_terminal,
                     "comparison_terminal": comparison_terminal})
    assert rows[1]["passed"] == 2936 and rows[2]["passed"] == 2944
    assert rows[2]["comparison_fields"] == 1403244
    report = {"schema": "heptatorch.gelu2944.complete-history-replay.v1", "status": "PASS",
              **inventory, "populations": rows, "sessions": 8832, "frames": 812916,
              "historical_failures_preserved": True, "new_native_execution": False,
              "new_torch_execution": False, "whole_pytorch_rewrite_complete": False,
              "default_changed": False}
    save(output / "report.json", report)
    print(json.dumps({"status": report["status"], "files": FILES, "sessions": 8832,
                      "frames": 812916, "passed_by_population": {r["label"]: r["passed"] for r in rows},
                      "new_native_execution": False, "new_torch_execution": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
