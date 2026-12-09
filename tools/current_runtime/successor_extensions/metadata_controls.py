#!/usr/bin/env python3
"""Verify the complete recovered full33 wrapper derivations without native execution."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "canonical972_extensions"
LEGACY_INPUTS = "79f72d8c1f4c0c6679bfe990c5ef9e3501f50d11d3d53e8eb2faea1ef6febb03"
EXCLUDED = {"project.py", "build_admission.py", "source_controls.py"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "single-link regular wrapper source")
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete fixed wrapper source: " + str(path))
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(read(path), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def inverse(actual, edits):
    value = actual
    for item in reversed(edits):
        before, after = item["before"].encode(), item["after"].encode()
        need(value.count(after) == item["count"], "exact declared complete inverse site")
        value = value.replace(after, before)
    return value


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node).encode() for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def replay_declared(original, edits):
    value = original
    for item in edits:
        before, after = item["before"].encode(), item["after"].encode()
        need(before and before != after and value.count(before) == item["count"],
             "every original multi-generation derivation site")
        value = value.replace(before, after)
    need(inverse(value, edits) == original, "complete multi-generation original source inverse")
    return value


def run():
    need(not sys.flags.optimize and sys.flags.isolated, "isolated unoptimized source-only controls")
    restorer = load(HERE / "restore_wrappers.py", "full33_explicit_wrapper_reconstruction")
    frozen = json.loads(read(HERE / "legacy-inputs.json", LEGACY_INPUTS))
    declared = json.loads(read(HERE / "successor-derivations.json"))
    names = sorted(name for name in frozen["files"] if name.endswith(".py") and name not in EXCLUDED)
    need(names == sorted(declared["files"]) and len(names) == 21, "all21 frozen full33 wrapper source roles")
    reports, rejected = {}, []
    for name in names:
        original = read(ORIGINAL / name, frozen["files"][name])
        wanted, edits = restorer.derive(original, name)
        actual = read(HERE / name)
        need(actual == wanted and inverse(actual, edits) == original, "complete explicit wrapper inverse: " + name)
        entry = declared["files"][name]
        need(entry["original_sha256"] == sha(original) and entry["adapted_sha256"] == sha(actual)
             and entry["replacements"] == edits, "exact declared wrapper identity and edit list")
        old, new = definitions(original), definitions(actual)
        need(old.keys() == new.keys(), "all complete original definitions retained")
        old_asserts = [ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(original)) if isinstance(n, ast.Assert)]
        new_asserts = [ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(actual)) if isinstance(n, ast.Assert)]
        need(old_asserts == new_asserts, "every original explicit assert AST unchanged")
        compile(actual, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        reports[name] = dict(original_sha256=sha(original), adapted_sha256=sha(actual),
            whole_file_inverse_verified=True, original_assertions_unchanged=len(old_asserts),
            changed_definitions=[key for key in old if old[key] != new[key]],
            unchanged_definition_sha256={key:sha(body) for key, body in old.items() if new[key] == body},
            explicit_metadata_replacements=edits)
        for index, item in enumerate(edits):
            damaged = actual.replace(item["after"].encode(), b"", 1)
            try:
                need(inverse(damaged, edits) == original, "complete original source inverse")
            except (ValueError, AssertionError):
                rejected.append(dict(file=name, removed_successor_site=index))
            else:
                raise AssertionError("deleted successor source site admitted")
    ancestry = {}
    original_declared = json.loads(read(ORIGINAL / "derivations.json", frozen["files"]["derivations.json"]))
    current_declared = json.loads(read(HERE / "derivations.json"))
    need(original_declared["files"].keys() == current_declared["files"].keys(),
         "all20 original multi-generation wrapper derivations")
    for name, old_entry in original_declared["files"].items():
        entry = current_declared["files"][name]
        expected_edits = old_entry["replacements"] + declared["files"][name]["replacements"]
        need(entry["replacements"] == expected_edits
             and entry["original_path"] == old_entry["original_path"]
             and entry["original_sha256"] == old_entry["original_sha256"],
             "unmodified older derivation followed by explicit successor metadata changes")
        raw = read(ROOT / entry["original_path"], entry["original_sha256"])
        actual = read(HERE / name, entry["adapted_sha256"])
        need(replay_declared(raw, entry["replacements"]) == actual,
             "whole original operator/coordinator wrapper lineage: " + name)
        ancestry[name] = dict(original_sha256=sha(raw), adapted_sha256=sha(actual),
            whole_file_inverse_verified=True, complete_older_derivations_retained=True)
    old_owner = json.loads(read(ORIGINAL / "runner-derivation.json", frozen["files"]["runner-derivation.json"]))
    new_owner = json.loads(read(HERE / "runner-derivation.json"))
    need(new_owner["replacements"] == old_owner["replacements"] + declared["files"]["owner_observer.py"]["replacements"],
         "all original owner derivations followed by the explicit1009 count")
    raw_owner = read(ROOT / old_owner["original_path"], old_owner["original_sha256"])
    need(replay_declared(raw_owner, new_owner["replacements"]) == read(HERE / "owner_observer.py", new_owner["adapted_sha256"]),
         "all140 original owner numerical/reference/physical/replay predicates retained")
    threshold = load(HERE / "threshold_source_admission.py", "full33_threshold_alias_derivation")
    _, source_bridge = threshold.derive()
    physical = load(HERE / "threshold_readback.py", "full33_threshold_physical_reader_derivation")
    _, physical_bridge = physical.derive()
    return dict(schema="heptatorch.successor-extensions.metadata-source-controls.v2",
        status="PASS_METADATA_SOURCE_CONTROLS_ONLY", functions=1009, objects=21,
        wrappers=reports, older_wrapper_lineage=ancestry, rejected_removed_sites=rejected,
        complete_original140_owner_observer_inverse=True, threshold_source_bridge=source_bridge,
        threshold_physical_reader_derivation=physical_bridge,
        original33_coordinators_and_observers_preserved=True,
        original_numeric_matrices_executed=False, native_execution_performed=False, Torch_executed=False,
        earlier_lost_execution_reports_reconstructed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], wrappers=len(report["wrappers"]),
        removed_sites_rejected=len(report["rejected_removed_sites"]), native_execution_performed=False)), flush=True)


if __name__ == "__main__":
    main()
