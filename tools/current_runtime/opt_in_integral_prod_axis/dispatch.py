#!/usr/bin/env python3
"""Preserve the exact unknown-command behavior surrounding new opcode 130."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

PARENT = "ef82340209edc4dfb8d7ed0ecbc65e144fe26078cb29a0ba327798533476e86e"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    p.add_argument("--reproduce-widening-regression", action="store_true")
    a = p.parse_args()
    assert __debug__ and sha(a.parent) == PARENT
    path = a.repository / "tests/integer_tensor_review/wire/protocol.py"
    spec = importlib.util.spec_from_file_location("axis_dispatch_wire", path)
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    a.output.mkdir(parents=True, exist_ok=False)
    parent = wire.Session(a.parent, directory=a.output / "parent")
    candidate = wire.Session(a.candidate, directory=a.output / "candidate")
    left = parent.run([wire.tensor((2,), (1.0, 2.0))])[0]["value"]
    right = candidate.run([wire.tensor((2,), (1.0, 2.0))])[0]["value"]
    assert left == right
    rows = []
    for opcode in range(125, 130):
        for token in (0, 1, left):
            for reserved in (0, 1):
                command = (opcode, token, 0, 0, 0, 0, 0, reserved)
                packet = wire.packet([command])
                before_parent, before_candidate = parent.owner(), candidate.owner()
                expected = parent.exchange(packet)
                actual = candidate.exchange(packet)
                ps, _ = wire.parse(expected)
                cs, _ = wire.parse(actual)
                assert ps == 4 and cs == (7 if a.reproduce_widening_regression else 4)
                assert before_parent == parent.owner() and before_candidate == candidate.owner()
                assert (expected == actual) != a.reproduce_widening_regression
                rows.append({"opcode": opcode, "token": token, "reserved": reserved,
                             "parent_status": ps, "candidate_status": cs,
                             "byte_identical_response": expected == actual})
    parent.run([(41, left)])
    candidate.run([(41, right)])
    parent.finish()
    candidate.finish()
    report = {"status": "REPRODUCED_DISPATCH_REGRESSION" if a.reproduce_widening_regression else "PASS",
              "parent_sha256": PARENT, "candidate_sha256": sha(a.candidate),
              "cases": len(rows), "full_owner_preserved": True, "rows": rows}
    (a.output / "dispatch.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
