#!/usr/bin/env python3
"""Reject altered938 threshold source and require the entire repaired933 inverse."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
EXPECTED_CONTROLS = 454


def run(parent):
    assert not sys.flags.optimize
    spec = importlib.util.spec_from_file_location("threshold_source_controls_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    baseline = project.predecessor(parent)
    candidate = project.apply_extension(baseline)
    admission = project.verify(parent, candidate)
    before, after = project.bodies(baseline), project.bodies(candidate)
    assert len(before) == 933 and len(after) == 938
    assert after.keys() == before.keys() | project.ADDED
    assert {name for name in before if before[name] != after[name]} == project.CHANGED
    assert sum(before[name] == after[name] for name in before) == 928
    rows = []

    def rejects(name, action):
        try:
            action()
        except (ValueError, AssertionError) as error:
            rows.append(dict(name=name, refused=True, message=str(error)))
        else:
            raise AssertionError("threshold source admission accepted " + name)

    locked = project.contract()
    assert len(locked["native_dependencies"]) == 29
    assert len(locked["predecessor_inputs"]) == 363
    assert len(locked["repository_inputs"]) == 6
    assert len(locked["local_inputs"]) == 5
    for name in sorted(locked["native_dependencies"]):
        body = before[name]
        changed = body.replace(b"block ", b"block  ", 1)
        assert changed != body
        rejects("missing-native-" + name, lambda body=body: project.apply_extension(baseline.replace(body, b"", 1)))
        rejects("changed-native-" + name,
                lambda body=body, changed=changed: project.apply_extension(baseline.replace(body, changed, 1)))
    rejects("changed-fixed858-parent", lambda: project.predecessor(parent + b"\n"))
    rejects("already-projected", lambda: project.apply_extension(candidate))
    rejects("duplicate-dispatcher", lambda: project.apply_extension(baseline + before["partial_apply_node"]))
    rejects("extra-parent-byte", lambda: project.apply_extension(baseline + b"\n"))
    rejects("modified-candidate", lambda: project.verify(parent, candidate + b"\n"))
    original_contract = project.contract
    try:
        for field in ("kernel_files", "predecessor_inputs", "repository_inputs", "local_inputs"):
            for name in locked[field]:
                altered = copy.deepcopy(locked)
                altered[field][name] = "0" * 64
                project.contract = lambda value=altered: value
                rejects("wrong-" + field + "-pin-" + name, lambda: project.verify_inputs(project.REPOSITORY))
        altered = copy.deepcopy(locked)
        altered["candidate_sha256"] = "0" * 64
        project.contract = lambda value=altered: value
        rejects("wrong-complete-candidate-pin", lambda: project.apply_extension(baseline))
    finally:
        project.contract = original_contract
    for relative in ("../outside.py", "/absolute.py"):
        rejects("unsafe-input-path-" + relative,
                lambda relative=relative: project.pinned_file(project.REPOSITORY, relative, "0" * 64))
    with tempfile.TemporaryDirectory(prefix="threshold-source-path-controls-") as temporary:
        root = Path(temporary)
        target = project.REPOSITORY / "tests/half_logical/native.py"
        digest = project.sha(target.read_bytes())
        (root / "linked.py").symlink_to(target)
        (root / "linked-directory").symlink_to(target.parent, target_is_directory=True)
        rejects("symlink-input-file", lambda: project.pinned_file(root, "linked.py", digest))
        rejects("symlink-input-parent", lambda: project.pinned_file(root, "linked-directory/native.py", digest))
    changes = [
        ("schema", "changed"),
        ("parent_sha256", "0" * 64),
        ("predecessor_sha256", "0" * 64),
        ("predecessor_functions", 932),
        ("candidate_functions", 937),
        ("operations", {"threshold": {"wire": 65543, "graph": 63}}),
        ("kernel_files", {name: digest for name, digest in locked["kernel_files"].items() if name != "backward.hepta"}),
        ("saved_parameter_offsets", [184, 176]),
        ("predecessor_inputs", {name: digest for name, digest in locked["predecessor_inputs"].items()
                                if name != project.PARENT_PROJECT}),
    ]
    original_here = project.HERE
    try:
        with tempfile.TemporaryDirectory(prefix="threshold-source-metadata-controls-") as temporary:
            project.HERE = Path(temporary)
            for field, value in changes:
                altered = copy.deepcopy(locked)
                altered[field] = value
                (project.HERE / "source-contract.json").write_text(json.dumps(altered))
                rejects("changed-contract-" + field, project.contract)
    finally:
        project.HERE = original_here
    assert len(rows) == EXPECTED_CONTROLS
    assert project.verify(parent, candidate) == admission
    return dict(schema="heptatorch.parameterized-threshold-f32-source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", controls=len(rows), negative_controls=rows,
        source=admission, full933_predecessor_required=True, unchanged_predecessor_functions=928,
        native_execution_performed=False, pytorch_executed=False, numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.parent_source.read_bytes())
    with args.output.open("x") as target:
        json.dump(report, target, indent=2, sort_keys=True)
        target.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "controls")}))


if __name__ == "__main__":
    main()
