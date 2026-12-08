#!/usr/bin/env python3
"""Check complete919 preservation and reject altered parameterized Hardtanh inputs."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def run(parent):
    if sys.flags.optimize:
        raise ValueError("source controls require assertions")
    spec = importlib.util.spec_from_file_location("parameterized_hardtanh_control_project", HERE / "project.py")
    project = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(project)
    baseline = project.predecessor(parent)
    candidate = project.apply_extension(baseline)
    admission = project.verify(parent, candidate)
    before, after = project.bodies(baseline), project.bodies(candidate)
    assert len(after) == 927 and after.keys() == before.keys() | project.ADDED
    assert {name for name in before if before[name] != after[name]} == project.CHANGED
    assert sum(before[name] == after[name] for name in before) == 914
    rows = []

    def rejects(name, action):
        try:
            action()
        except (ValueError, AssertionError) as error:
            rows.append({"name": name, "refused": True, "message": str(error)})
        else:
            raise AssertionError("source admission accepted " + name)

    for name in sorted(project.contract()["native_dependencies"]):
        body = before[name]
        changed = body.replace(b"block ", b"block  ", 1)
        assert changed != body
        rejects("missing-" + name, lambda body=body: project.apply_extension(baseline.replace(body, b"", 1)))
        rejects("changed-" + name,
                lambda body=body, changed=changed: project.apply_extension(baseline.replace(body, changed, 1)))
    rejects("changed-fixed-parent", lambda: project.predecessor(parent + b"\n"))
    rejects("already-projected", lambda: project.apply_extension(candidate))
    rejects("duplicate-dispatcher", lambda: project.apply_extension(baseline + before["unary"]))
    rejects("extra-parent-bytes", lambda: project.apply_extension(baseline + b"\n"))
    rejects("modified-candidate", lambda: project.verify(parent, candidate + b"\n"))
    original_contract = project.contract
    try:
        for filename in project.KERNELS:
            altered = copy.deepcopy(original_contract())
            altered["kernel_files"][filename] = "0" * 64
            project.contract = lambda value=altered: value
            rejects("wrong-kernel-pin-" + filename, lambda: project.apply_extension(baseline))
        for relative in original_contract()["inputs"]:
            altered = copy.deepcopy(original_contract())
            altered["inputs"][relative] = "0" * 64
            project.contract = lambda value=altered: value
            rejects("wrong-input-pin-" + relative, lambda: project.predecessor(parent))
        for relative in original_contract()["repository_inputs"]:
            altered = copy.deepcopy(original_contract())
            altered["repository_inputs"][relative] = "0" * 64
            project.contract = lambda value=altered: value
            rejects("wrong-repository-pin-" + relative, lambda: project.predecessor(parent))
        for relative in original_contract()["local_inputs"]:
            altered = copy.deepcopy(original_contract())
            altered["local_inputs"][relative] = "0" * 64
            project.contract = lambda value=altered: value
            rejects("wrong-local-pin-" + relative, lambda: project.predecessor(parent))
    finally:
        project.contract = original_contract
    for relative in ("../outside.py", "/absolute.py"):
        rejects("unsafe-relative-input-" + relative,
                lambda relative=relative: project.pinned_file(project.REPOSITORY, relative, "0" * 64))
    with tempfile.TemporaryDirectory(prefix="parameterized-hard-source-controls-") as temporary:
        root = Path(temporary)
        target = project.REPOSITORY / "tests/half_logical/native.py"
        digest = project.sha(target.read_bytes())
        (root / "linked.py").symlink_to(target)
        (root / "linked-directory").symlink_to(target.parent, target_is_directory=True)
        rejects("symlink-input-file", lambda: project.pinned_file(root, "linked.py", digest))
        rejects("symlink-input-parent", lambda: project.pinned_file(root, "linked-directory/native.py", digest))
    original_here = project.HERE
    locked = original_contract()
    metadata_changes = [
        ("schema", "changed"),
        ("parent_sha256", "0" * 64),
        ("predecessor_sha256", "0" * 64),
        ("predecessor_functions", 918),
        ("candidate_functions", 926),
        ("operations", {"hardtanh": {"wire": 65541, "graph": 61, "bound_format": "binary64-pair"}}),
        ("kernel_files", {name: digest for name, digest in locked["kernel_files"].items()
                          if name != "bounds.hepta"}),
        ("saved_bound_offsets", [176, 192]),
    ]
    try:
        with tempfile.TemporaryDirectory(prefix="parameterized-hard-metadata-") as temporary:
            project.HERE = Path(temporary)
            for key, value in metadata_changes:
                altered = copy.deepcopy(locked)
                altered[key] = value
                (project.HERE / "source-contract.json").write_text(json.dumps(altered))
                rejects("changed-contract-" + key, project.contract)
    finally:
        project.HERE = original_here
    assert len(rows) == 83
    assert project.verify(parent, candidate) == admission
    return {"schema": "heptatorch.parameterized-hardtanh-f32-source-controls.v1",
            "status": "PASS_SOURCE_CONTROLS_ONLY", "controls": len(rows),
            "negative_controls": rows, "source": admission,
            "full919_predecessor_required": True, "native_execution_performed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.parent_source.read_bytes())
    with args.output.open("x") as target:
        json.dump(report, target, indent=2, sort_keys=True)
        target.write("\n")
    print(json.dumps({"status": report["status"], "controls": report["controls"]}))


if __name__ == "__main__":
    main()
