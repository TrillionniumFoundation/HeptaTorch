#!/usr/bin/env python3
"""Whole-source derivation and independent typed3104 reference preflight; no Torch or native execution."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, reason):
    if not ok:
        raise ValueError("typed3104 reference preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete source unchanged during import")
    return value


def rederive(record, source=None, target=None):
    source = (ROOT / record["source"]).read_bytes() if source is None else source
    target = (ROOT / record["target"]).read_bytes() if target is None else target
    need(identity(source) == record["source_identity"]
         and identity(target) == record["target_identity"], "entire old and new source identities")
    current = source.decode()
    for edit in record["edits"]:
        need(current.count(edit["before"]) == edit["count"], "exact complete forward edit census")
        current = current.replace(edit["before"], edit["after"])
    need(current.encode() == target, "entire derived source exactly equals the declared new source")
    for edit in reversed(record["edits"]):
        need(current.count(edit["after"]) == edit["count"], "exact complete inverse edit census")
        current = current.replace(edit["after"], edit["before"])
    need(current.encode() == source, "entire original source exactly recovered")
    for raw in (source, target):
        ast.parse(raw)
        compile(raw, "<whole-source-preflight>", "exec", dont_inherit=True, optimize=0)
    return dict(source=record["source"], target=record["target"],
                source_identity=record["source_identity"], target_identity=record["target_identity"],
                edits=len(record["edits"]), whole_forward=True, whole_inverse=True)


def definitions(raw):
    text = raw.decode()
    tree = ast.parse(raw)
    return {node.name: ast.get_source_segment(text, node)
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "host Python -I -S -B without optimization")
    ledger_path = HERE / "reference-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.typed-triangle60011-v2.reference-whole-source-derivation.v1"
         and len(ledger["whole_source_inverses"]) == 5
         and ledger["source_only"] is True and ledger["actual_reference_required"] is True
         and ledger["native_qualification_transferred"] is False, "exact source-only admission scope")
    proofs = [rederive(record) for record in ledger["whole_source_inverses"]]
    need([proof["edits"] for proof in proofs] == [8, 12, 6, 15, 15],
         "all56 whole-source derivation edits present")
    negative = []
    for record in ledger["whole_source_inverses"]:
        source, target = (ROOT / record["source"]).read_bytes(), (ROOT / record["target"]).read_bytes()
        for kind in ("source-byte", "target-byte", "missing-edit", "wrong-edit-census"):
            changed = copy.deepcopy(record)
            old, new = source, target
            if kind == "source-byte":
                old += b"\n"
            elif kind == "target-byte":
                new += b"\n"
            elif kind == "missing-edit":
                changed["edits"].pop()
            else:
                changed["edits"][0]["count"] += 1
            try:
                rederive(changed, old, new)
            except ValueError:
                negative.append(dict(target=record["target"], mutation=kind, rejected=True))
            else:
                raise ValueError("complete source derivation corruption accepted")
    need(len(negative) == 20, "all20 actual-source and complete-inverse corruptions rejected")
    helper = ledger["exact_probe_helpers"]
    old_raw, new_raw = (ROOT / helper["source"]).read_bytes(), (ROOT / helper["target"]).read_bytes()
    need(identity(old_raw) == helper["source_identity"], "entire frozen actual48 probe helper source")
    old_defs, new_defs = definitions(old_raw), definitions(new_raw)
    need(len(helper["names"]) == 8
         and all(old_defs[name] == new_defs[name] for name in helper["names"]),
         "all eight complete original process/custody helper definitions unchanged")
    segment = old_raw.decode().split("def need(ok, reason):", 1)[1].split("def recipes():", 1)[0]
    segment = "def need(ok, reason):" + segment
    need(identity(segment.encode()) == helper["complete_contiguous_bodies_identity"]
         and segment in new_raw.decode(), "the complete contiguous helper region remains byte-identical")
    for name, expected in ledger["current_maths_and_source_identities"].items():
        raw = (HERE / name).read_bytes()
        need(identity(raw) == expected, "complete independent model and reference admission source")
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)

    admission = module(HERE / "reference_admission.py", "typed3104_preflight_complete_reference_admission")
    files = {}
    for path in admission.producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        expected = admission.ORIGINAL_PINS.get(relative)
        need(expected is None or identity(raw)["sha256"] == expected, "complete frozen producer pin")
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        files[relative] = identity(raw)
    fixtures = module(HERE / "cases.py", "typed3104_complete_public_recipes")
    old_cases = module(HERE / "original/cases3040.py", "typed3104_complete_original3040")
    model = module(HERE / "model.py", "typed3104_complete_independent_math")
    reader = module(HERE / "reference_rows.py", "typed3104_complete_snapshot_reader")
    recipes = fixtures.cases()
    need(len(recipes) == 3104 and recipes[:3040] == old_cases.cases(),
         "all original3040 public recipes preserved without one field change")
    need(len({row["id"] for row in recipes}) == 3104
         and [row["index"] for row in recipes] == list(range(3104)),
         "complete unique population in original order")
    complete = fixtures.coverage(recipes)
    need(complete["native_sessions"] == 194 and complete["backward_calls"] == 24832
         and complete["new_typed_backward_calls"] == 18624
         and complete["original221_backward_calls"] == 6208
         and complete["actual_lifetime_phases"] == 49664,
         "entire independent public population and unmodified call denominators")
    exhaustive = [row for row in recipes if row["category"] == "all65536"]
    need(len(exhaustive) == 24, "all24 exhaustive raw16 inputs")
    for row in exhaustive:
        need(model.logical(row["seeds"][0]) == list(range(65536))
             and model.logical(row["seeds"][1]) == [(value + 32768) & 65535 for value in range(65536)],
             "every raw16 pattern in both complete guarded seed populations")
    for row in recipes:
        need(len(row["backward_opcodes"]) == len(row["backward_versions"]) == len(row["seed_indices"]) == 8
             and row["backward_versions"] == [3, 3, 1, 3, 3, 1, 3, 3]
             and row["keeps"] == [1] * 8
             and len(fixtures.phase_names(row)) == 16,
             "every original interface call, compatibility call and lifetime phase remains present")
    controls = model.controls(reader.validate_snapshot)
    need(ledger_path.read_bytes() == ledger_raw
         and all(identity((ROOT / path).read_bytes()) == fact for path, fact in files.items()),
         "all complete source files unchanged after full derivation and population controls")
    return dict(status="PASS_COMPLETE_TYPED3104_REFERENCE_SOURCE_AND_MODEL_CONTROLS",
        cases=3104, coverage=complete, population_sha256=fixtures.digest(recipes),
        whole_source_inverses=proofs, whole_source_edits=56, source_corruptions=negative,
        unchanged_complete_probe_helpers=helper["names"], pure_model_controls=controls,
        exact_original3040_recipes_preserved=True, complete_inputs=files,
        all_inputs_unchanged=True, actual_Torch_executed=False,
        native_built=False, native_executed=False, native_qualified=False,
        actual_reference_and_all_native_lifetimes_still_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "cases", "coverage", "whole_source_edits", "actual_Torch_executed", "native_executed")},
        sort_keys=True))


if __name__ == "__main__":
    main()
