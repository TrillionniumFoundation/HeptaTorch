#!/usr/bin/env python3
"""Retain exact unknown-command behavior on both sides of sparse opcode138."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

PARENT = "4fc2db538e1508197f681867c5dab67dce546fae2f213563afff8d813fbac829"
WIRE = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert __debug__ and sha(a.parent) == PARENT
    candidate_hash = sha(a.candidate)
    path = a.repository / "tests/integer_tensor_review/wire/protocol.py"
    assert sha(path) == WIRE
    spec = importlib.util.spec_from_file_location("count_dispatch_wire", path)
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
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
                before_parent, before_candidate = parent.owner(), candidate.owner()
                expected, actual = parent.exchange(packet), candidate.exchange(packet)
                assert wire.parse(expected)[0] == wire.parse(actual)[0] == 4
                assert before_parent == parent.owner() and before_candidate == candidate.owner()
                assert expected == actual
                rows.append({"opcode": opcode, "token": token, "reserved": reserved,
                             "status": 4, "byte_identical_response": True, "complete_owner_preserved": True})
    parent.run([(41, left)])
    candidate.run([(41, right)])
    parent.finish()
    candidate.finish()
    assert sha(a.parent) == PARENT and sha(a.candidate) == candidate_hash
    report = {"status": "PASS", "parent_sha256": PARENT, "candidate_sha256": candidate_hash,
              "cases": len(rows), "full_owner_preserved": True, "rows": rows}
    (a.output / "dispatch.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
