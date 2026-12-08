#!/usr/bin/env python3
"""Reject any changed898 parent and prove the complete native log inverse."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(parent):
    spec = importlib.util.spec_from_file_location("half_log_control_project", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    baseline = p.predecessor(parent)
    candidate = p.apply_extension(baseline)
    source = p.verify(parent, candidate)
    before, after = p.bodies(baseline), p.bodies(candidate)
    assert after.keys() == before.keys() | p.NEW_NAMES and len(after) == 901
    assert sum(before[n] == after[n] for n in before) == 897
    rows = []

    def rejects(name, operation):
        try:
            operation()
        except (ValueError, AssertionError) as error:
            rows.append({"name": name, "refused": True, "message": str(error)})
        else:
            raise AssertionError("source admission accepted " + name)

    for name in sorted(p.contract()["native_dependencies"]):
        body = before[name]
        rejects("missing-" + name, lambda body=body: p.apply_extension(baseline.replace(body, b"", 1)))
        changed = body.replace(b"block ", b"block  ", 1)
        assert changed != body
        rejects("changed-" + name, lambda body=body, changed=changed: p.apply_extension(baseline.replace(body, changed, 1)))
    rejects("already-projected", lambda: p.apply_extension(candidate))
    rejects("duplicate-dispatcher", lambda: p.apply_extension(baseline + before["unary"]))
    rejects("missing-dispatcher", lambda: p.apply_extension(baseline.replace(before["unary"], b"", 1)))
    rejects("extra-unreviewed-parent-bytes", lambda: p.apply_extension(baseline + b"\n"))
    rejects("modified-candidate", lambda: p.verify(parent, candidate + b"\n"))
    original_contract = p.contract
    for filename in ("log.hepta", "unary.hepta"):
        altered = copy.deepcopy(original_contract())
        altered["kernel_files"][filename] = "0" * 64
        p.contract = lambda value=altered: value
        rejects("wrong-kernel-pin-" + filename, lambda: p.apply_extension(baseline))
    p.contract = original_contract
    assert p.verify(parent, baseline, old=True)["functions"] == 898
    return {"schema": "heptatorch.half-log-source-controls.v1", "status": "PASS_SOURCE_CONTROLS_ONLY",
            "negative_controls": rows, "controls": len(rows), "source": source,
            "full898_predecessor_required": True, "native_execution_performed": False}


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
