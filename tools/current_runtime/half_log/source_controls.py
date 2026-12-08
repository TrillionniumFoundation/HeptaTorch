#!/usr/bin/env python3
"""Reject any changed898 parent and prove the complete native log inverse."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import tempfile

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
    assert len(rows) == 81
    repository_inputs = original_contract()["repository_inputs"]
    repository = p.REPOSITORY
    with tempfile.TemporaryDirectory(prefix="half-log-input-controls-") as tmp:
        copied = Path(tmp).resolve() / "repository"
        copied.mkdir()
        files = {}
        for relative, digest in repository_inputs.items():
            raw = (repository / relative).read_bytes()
            target = copied / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            files[relative] = raw
        admitted = p.verify_inputs(copied)
        assert all(admitted[copied / relative] == raw for relative, raw in files.items())
        for relative, raw in files.items():
            target = copied / relative
            target.write_bytes(raw + b"\n# actual changed input\n")
            rejects("modified-repository-input-" + relative, lambda: p.verify_inputs(copied))
            target.write_bytes(raw)
            target.unlink()
            rejects("missing-repository-input-" + relative, lambda: p.verify_inputs(copied))
            target.write_bytes(raw)
        for relative in ("../escape.py", "/tmp/escape.py", "./tests/half_logical/reference.py",
                         "tests//half_logical/reference.py", "tests\\half_logical\\reference.py"):
            rejects("unsafe-repository-path-" + relative,
                    lambda value=relative: p.pinned_file(copied, value, "0" * 64))

        relative = "tests/half_logical/reference.py"
        target = copied / relative
        target.unlink()
        target.symlink_to(repository / relative)
        rejects("symlink-repository-leaf", lambda: p.verify_inputs(copied))
        target.unlink()
        target.write_bytes(files[relative])
        package = copied / "tests/half_logical"
        ordinary = package.with_name("half_logical-ordinary")
        package.rename(ordinary)
        package.symlink_to(ordinary.name, target_is_directory=True)
        rejects("symlink-repository-parent-inside-root", lambda: p.verify_inputs(copied))
        package.unlink()
        ordinary.rename(package)
        target.unlink()
        target.mkdir()
        rejects("repository-file-replaced-by-directory", lambda: p.verify_inputs(copied))
        target.rmdir()
        target.write_bytes(files[relative])
        link = Path(tmp) / "repository-link"
        link.symlink_to(copied, target_is_directory=True)
        rejects("symlink-repository-root", lambda: p.verify_inputs(link))
        assert all(p.verify_inputs(copied)[copied / name] == raw for name, raw in files.items())

    for label, entries in (
        ("missing-required-repository-checker", {k: v for k, v in repository_inputs.items()
                                                if k != "tests/half_logical/reference.py"}),
        ("extra-unregistered-repository-checker", {**repository_inputs,
                                                  "tests/unregistered.py": "0" * 64}),
    ):
        altered = copy.deepcopy(original_contract())
        altered["repository_inputs"] = entries
        p.contract = lambda value=altered: value
        try:
            rejects(label, p.verify_inputs)
        finally:
            p.contract = original_contract
    p.verify_inputs()
    return {"schema": "heptatorch.half-log-source-controls.v1", "status": "PASS_SOURCE_CONTROLS_ONLY",
            "negative_controls": rows, "controls": len(rows), "source": source,
            "original_controls_retained": 81, "repository_inputs_verified": len(repository_inputs),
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
