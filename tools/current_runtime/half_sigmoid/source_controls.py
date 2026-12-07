#!/usr/bin/env python3
"""Reject changed native dependencies and validate exact Half sigmoid source composition."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(parent):
    spec = importlib.util.spec_from_file_location("half_sigmoid_control_project", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    baseline = p.predecessor(parent)
    candidate = p.apply_extension(baseline)
    source = p.verify(parent, candidate)
    before, after = p.bodies(baseline), p.bodies(candidate)
    assert after.keys() == before.keys() | p.NEW_NAMES
    assert len(after) == 864
    rows = []

    def rejects(name, raw):
        try:
            p.apply_extension(raw)
        except ValueError as error:
            rows.append({"name": name, "refused": True, "message": str(error)})
        else:
            raise AssertionError("source admission accepted " + name)

    for name in sorted(p.DEPENDENCIES):
        body = before[name]
        rejects("missing-" + name, baseline.replace(body, b"", 1))
        changed = body.replace(b"block ", b"block  ", 1)
        assert changed != body
        rejects("changed-" + name, baseline.replace(body, changed, 1))
    rejects("already-projected", candidate)
    rejects("duplicate-dispatcher", baseline + before["unary"])
    rejects("missing-dispatcher", baseline.replace(before["unary"], b"", 1))
    # Unrelated independent kernels remain byte-for-byte intact when composed.
    extra = (b'fn half_sigmoid_independent_control() -> (u64) effects() entry(start)\n'
             b'block start()\n  one:u64 = const() {"value":1}\n  ret(one)\nend\n')
    combined = p.apply_extension(baseline + extra)
    assert p.bodies(combined)["half_sigmoid_independent_control"] == extra
    return {"schema": "heptatorch.half-sigmoid-source-controls.v1", "status": "PASS_SOURCE_CONTROLS_ONLY",
            "negative_controls": rows, "controls": len(rows), "source": source,
            "independent_extension_preserved": True, "native_execution_performed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    result = run(a.parent_source.read_bytes())
    a.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "controls": result["controls"]}))


if __name__ == "__main__":
    main()
