#!/usr/bin/env python3
"""Compare exact unknown-command responses around138 on freshly bound native images."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
WIRE = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
LOGICAL = "0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917"
PROJECT = "139b7b355d20dd153f33b220755dd4109246f06e8c49f80ac6362671c705d137"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, expected):
    assert sha(path) == expected, str(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "parent-source", "parent-build-report", "candidate",
                 "runtime-source", "build-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = parser.parse_args()
    assert __debug__
    wire = load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "recovered_count_dispatch_wire", WIRE)
    project = load(HERE / "project_recovered.py", "recovered_count_dispatch_project", PROJECT)
    logical = load(a.repository / "tools/current_runtime/verify_existing_logical/qualify.py", "recovered_count_dispatch_build", LOGICAL)
    source = project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes())
    parent_args = SimpleNamespace(candidate=a.parent, runtime_source=a.parent_source, build_report=a.parent_build_report)
    before_admission = logical.source_admission(parent_args)
    after_admission = logical.source_admission(a)
    parent_hash, candidate_hash = sha(a.parent), sha(a.candidate)
    watched = {str(path): sha(path) for path in (Path(__file__), HERE / "project_recovered.py", HERE / "source-contract.recovery.json")}
    a.output.mkdir(parents=True, exist_ok=False)
    parent = wire.Session(a.parent, directory=a.output / "parent")
    candidate = wire.Session(a.candidate, directory=a.output / "candidate")
    left = parent.run([wire.tensor((2,), (1.0, 2.0))])[0]["value"]
    right = candidate.run([wire.tensor((2,), (1.0, 2.0))])[0]["value"]
    assert left == right
    rows = []
    for opcode in (134, 135, 137):
        for token in (0, 1, left):
            for reserved in (0, 1):
                packet = wire.packet([(opcode, token, 0, 0, 0, 0, 0, reserved)])
                owner_parent, owner_candidate = parent.owner(), candidate.owner()
                expected, actual = parent.exchange(packet), candidate.exchange(packet)
                assert wire.parse(expected)[0] == wire.parse(actual)[0] == 4
                assert owner_parent == parent.owner() and owner_candidate == candidate.owner()
                assert expected == actual
                rows.append({"opcode": opcode, "token": token, "reserved": reserved, "status": 4,
                             "byte_identical_response": True, "complete_owner_preserved": True,
                             "parent_owner_sha256": hashlib.sha256(owner_parent["bytes"]).hexdigest(),
                             "candidate_owner_sha256": hashlib.sha256(owner_candidate["bytes"]).hexdigest(),
                             "response_sha256": hashlib.sha256(actual).hexdigest()})
    parent.run([(41, left)])
    candidate.run([(41, right)])
    parent.finish()
    candidate.finish()
    assert sha(a.parent) == parent_hash and sha(a.candidate) == candidate_hash
    assert project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes()) == source
    assert logical.source_admission(parent_args) == before_admission and logical.source_admission(a) == after_admission
    assert all(sha(path) == digest for path, digest in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("parent", "candidate")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] for r in receipts)
    report = {"status": "SCOPED_PASS", "native_executed": True, "pytorch_executed": False,
              "canonical_credit": False, "historical_pass_credit": False,
              "parent_sha256": parent_hash, "candidate_sha256": candidate_hash,
              "source_admission": source, "parent_build_admission": before_admission,
              "candidate_build_admission": after_admission, "cases": len(rows),
              "frames": sum(r["frames"] for r in receipts), "full_owner_preserved": True,
              "input_pins": watched, "rows": rows,
              "transport_sha256": {name: {direction: sha(a.output / name / (direction + ".frames.bin"))
                               for direction in ("requests", "responses")} for name in ("parent", "candidate")}}
    (a.output / "dispatch.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("rows", "source_admission", "parent_build_admission", "candidate_build_admission")}, sort_keys=True))


if __name__ == "__main__":
    main()
