#!/usr/bin/env python3
"""Exercise complete-source rejection and both independent sibling inverses."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def load_projection():
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("extension_integration_controls_project", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    p = load_projection()
    candidate, base, stages = p.compose(parent)
    admission = p.verify(parent, candidate)
    before, after = p.bodies(base), p.bodies(candidate)
    assert len(before) == 898 and len(after) == p.FUNCTIONS
    assert after.keys() == before.keys() | p.ADDED
    assert {name for name in before if before[name] != after[name]} == p.CHANGED
    assert sum(before[name] == after[name] for name in before) == 898 - len(p.CHANGED)
    assert admission["complete901_inverse_verified"] and admission["complete906_inverse_verified"]
    rejected = []

    def reject(label, operation):
        try:
            operation()
        except ValueError as error:
            rejected.append({"control": label, "error": str(error)})
        else:
            raise AssertionError("invalid integration input was accepted: " + label)

    reject("modified fixed858 parent", lambda: p.compose(parent + b"\n"))
    reject("modified exact898 source", lambda: p.extend_base(base + b"\n"))
    reject("fixed858 passed as898", lambda: p.extend_base(parent))
    reject("duplicate complete extension", lambda: p.extend_base(candidate))
    reject("only Half-log901 passed as898", lambda: p.extend_base(stages["half-log901"]))
    reject("only LeakyReLU906 passed as898", lambda: p.extend_base(stages[p.LEAKY_STAGE]))
    reject("candidate truncation", lambda: p.verify(parent, candidate[:-1]))
    reject("extra function with preserved prefix", lambda: p.verify(parent, candidate + after["native_half_log"]))
    reject("unchanged898 substituted for candidate", lambda: p.verify(parent, base))
    reject("only Half-log901 substituted for candidate", lambda: p.verify(parent, stages["half-log901"]))
    reject("only LeakyReLU906 substituted for candidate", lambda: p.verify(parent, stages[p.LEAKY_STAGE]))
    for name in ("unary", "leaky_relu_previous_unary", "native_half_log_word",
                 "native_f32_leaky_relu_backward", "record_body", "gradient_direct",
                 "to_original_incoming_describe"):
        body = after[name]
        changed = body.replace(b"\n", b"\n  # changed actual native body\n", 1)
        reject("changed composed function " + name,
               lambda raw=candidate.replace(body, changed, 1): p.verify(parent, raw))
    reject("unknown historical predecessor", lambda: p.predecessor(parent, "replacement"))
    reject("unregistered component", lambda: p.load("unregistered/project.py"))

    original_pins = p.pins
    locked = original_pins()
    for relative in ("native_view_integration/project.py", "native_view_integration/input-pins.json",
                     "half_log/project.py", "half_log/log.hepta", "half_log/source-contract.json",
                     "leaky_relu_f32/project.py", "leaky_relu_f32/forward.hepta",
                     "leaky_relu_f32/backward.hepta"):
        changed = dict(locked)
        changed[relative] = "0" * 64
        p.pins = lambda value=changed: value
        try:
            reject("changed dependency pin " + relative, lambda: p.project(parent))
        finally:
            p.pins = original_pins

    # Exercise the actual read admission against a symlink without modifying
    # any original component or its independently retained source contract.
    original_runtime = p.RUNTIME
    with tempfile.TemporaryDirectory(prefix="native-extension-source-control-") as tmp:
        path = Path(tmp)
        relative = "half_log/log.hepta"
        link = path / relative
        link.parent.mkdir(parents=True)
        link.symlink_to(original_runtime / relative)
        p.RUNTIME = path
        try:
            reject("symlinked native kernel", lambda: p.pinned(relative))
        finally:
            p.RUNTIME = original_runtime

    # Original replay adapters enter through three exact old source stages.
    # Each entry must construct the identical complete combined source.
    inherited = p.load("native_integration/project.py").compose(parent)[1]
    replay_entries = {}
    for stage, function in (("sign-frac", p.from_sign_frac),
                            ("half-scalar", p.from_half_scalar),
                            ("half-rank2", p.from_half_rank2)):
        raw = inherited[stage]
        assert function(raw) == candidate
        reject("changed original replay entry " + stage,
               lambda fn=function, value=raw: fn(value + b"\n"))
        replay_entries[stage] = {"original_sha256": p.sha(raw),
                                 "composed_sha256": p.sha(candidate),
                                 "complete_source_equal": True}
    old_view = p.load("native_view_integration/project.py")
    predecessors = {}
    for name in ("abs", "activation"):
        actual = p.predecessor(parent, name)
        assert actual == old_view.predecessor(parent, name)
        assert actual != base and actual != candidate
        predecessors[name] = {"sha256": p.sha(actual), "unchanged_original_source": True}
    assert p.predecessor(parent) == base
    # Keep all original thirty-two controls above, and test the new native
    # transition plus the complete executed Python closure below.
    assert len(rejected) == 32
    for name in ("dview_output_value", "native_previous_dview_output_value",
                 "native_nonoverlap_view_index"):
        body = after[name]
        changed = body.replace(b"\n", b"\n  # changed actual native view body\n", 1)
        reject("changed composed function " + name,
               lambda raw=candidate.replace(body, changed, 1): p.verify(parent, raw))

    for relative in sorted(p.REQUIRED_RUNTIME_INPUTS):
        changed = dict(locked)
        changed[relative] = "0" * 64
        p.pins = lambda value=changed: value
        try:
            reject("changed executed closure pin " + relative, p.input_inventory)
        finally:
            p.pins = original_pins

    repository_manifest = p.repository_pins()
    expected_inventory = p.input_inventory()
    assert expected_inventory[str(p.HERE / "input-pins.json")] == p.sha(
        (p.HERE / "input-pins.json").read_bytes())
    assert expected_inventory[str(p.RUNTIME / p.EXTERNAL_MANIFEST)] == locked[p.EXTERNAL_MANIFEST]
    for relative, digest in repository_manifest.items():
        assert expected_inventory[str(p.REPOSITORY / relative)] == digest

    # Work on ordinary copies outside the checkout. These controls exercise
    # actual filesystem reads, expected digests, missing files and symlinks;
    # no original observer, kernel, oracle or active execution input changes.
    original_repository = p.REPOSITORY
    with tempfile.TemporaryDirectory(prefix="native-extension-repository-control-") as tmp:
        repository = Path(tmp).resolve() / "repository"
        repository.mkdir()
        copies = {}
        for relative in repository_manifest:
            raw = (original_repository / relative).read_bytes()
            path = repository / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            copies[relative] = raw
        p.REPOSITORY = repository
        try:
            actual = p.input_inventory()
            for relative, digest in repository_manifest.items():
                assert actual[str(repository / relative)] == digest
            for relative, raw in copies.items():
                path = repository / relative
                path.write_bytes(raw + b"\n# actual changed review input\n")
                reject("modified actual repository input " + relative, p.input_inventory)
                path.write_bytes(raw)
                path.unlink()
                reject("missing actual repository input " + relative, p.input_inventory)
                path.write_bytes(raw)

            reject("unregistered repository module",
                   lambda: p.repository_pinned("tests/unregistered.py"))
            for relative in ("../escape.py", "/tmp/escape.py", "./tests/half_logical/reference.py",
                             "tests//half_logical/reference.py", "tests\\half_logical\\reference.py"):
                reject("unsafe repository input path " + relative,
                       lambda value=relative: p.repository_pinned(value))

            relative = "tests/half_logical/reference.py"
            path = repository / relative
            path.unlink()
            path.symlink_to(original_repository / relative)
            reject("symlinked repository leaf", lambda: p.repository_pinned(relative))
            path.unlink()
            path.write_bytes(copies[relative])

            package = repository / "tests/half_logical"
            ordinary = package.with_name("half_logical-ordinary")
            package.rename(ordinary)
            package.symlink_to(ordinary.name, target_is_directory=True)
            reject("symlinked repository parent inside repository",
                   lambda: p.repository_pinned(relative))
            package.unlink()
            ordinary.rename(package)

            path.unlink()
            path.mkdir()
            reject("repository input replaced by directory", lambda: p.repository_pinned(relative))
            path.rmdir()
            path.write_bytes(copies[relative])

            root_link = Path(tmp) / "repository-link"
            root_link.symlink_to(repository, target_is_directory=True)
            p.REPOSITORY = root_link
            reject("symlinked repository namespace root", lambda: p.repository_pinned(relative))
            p.REPOSITORY = repository
            assert all(p.repository_pinned(name) == raw for name, raw in copies.items())
        finally:
            p.REPOSITORY = original_repository

    # A syntactically valid but incomplete external registry must also fail.
    # The altered manifest exists only in this separate temporary runtime;
    # its test digest is bound so rejection reaches the actual inventory gate.
    with tempfile.TemporaryDirectory(prefix="native-extension-external-manifest-control-") as tmp:
        runtime = Path(tmp).resolve()
        manifest_path = runtime / p.EXTERNAL_MANIFEST
        manifest_path.parent.mkdir(parents=True)
        for label, altered in (
            ("missing required repository checker", {k: v for k, v in repository_manifest.items()
                                                      if k != "tests/half_logical/reference.py"}),
            ("unregistered extra repository checker", {**repository_manifest,
                                                       "tests/unregistered.py": "0" * 64}),
        ):
            raw = (json.dumps(altered, sort_keys=True) + "\n").encode()
            manifest_path.write_bytes(raw)
            changed = {**locked, p.EXTERNAL_MANIFEST: p.sha(raw)}
            p.pins = lambda value=changed: value
            p.RUNTIME = runtime
            try:
                reject(label, p.repository_pins)
            finally:
                p.pins = original_pins
                p.RUNTIME = original_runtime
    p.check_inputs()
    return {"schema": "heptatorch.native-extension-integration-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_admission": admission,
            "functions": p.FUNCTIONS, "source_sha256": p.sha(candidate),
            "rejections": rejected, "rejected_mutations": len(rejected),
            "original_controls_retained": 32,
            "repository_inputs_verified": len(repository_manifest),
            "entire_loading_inventory_verified": len(expected_inventory),
            "original_replay_entries": replay_entries, "original_predecessors": predecessors,
            "original27_qualification_pending": True, "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("source-control output must be new")
    result = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "functions", "source_sha256", "rejected_mutations")}))
