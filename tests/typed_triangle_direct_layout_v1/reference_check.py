#!/usr/bin/env python3
"""Whole-source inverses and direct-layout104 public reference preflight; no Torch or native execution."""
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
        raise ValueError("direct-layout104 reference preflight: " + reason)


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
    need(ledger["schema"] == "heptatorch.typed-triangle-direct-layout.reference-whole-source-derivation.v1"
         and len(ledger["whole_source_inverses"]) == 7
         and ledger["source_only"] is True and ledger["actual_reference_required"] is True
         and ledger["native_qualification_transferred"] is False, "exact source-only admission scope")
    proofs = [rederive(record) for record in ledger["whole_source_inverses"]]
    need([proof["edits"] for proof in proofs] == [15, 12, 16, 2, 10, 9, 11],
         "complete declared whole-source derivation edit census")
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
    need(len(negative) == 28, "all28 actual-source and complete-inverse corruptions rejected")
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
    fixtures = module(HERE / "cases.py", "direct_layout104_complete_public_recipes")
    model = module(HERE / "model.py", "direct_layout104_complete_independent_math")
    reader = module(HERE / "reference_rows.py", "direct_layout104_complete_snapshot_reader")
    recipes = fixtures.cases()
    need(len(recipes) == 104 and len({row["id"] for row in recipes}) == 104
         and [row["index"] for row in recipes] == list(range(104)),
         "complete unique104 population with96 main graphs and eight migration companions")
    original_probe = fixtures.probe.recipes()
    direct = [value for value in original_probe if value["graph"] == "direct"]
    need(len(original_probe) == 192 and len(direct) == 64
         and sum(value["layout"] not in ("contiguous_exact","contiguous_offset") for value in direct) == 48,
         "all192 original observations and exact64 direct input predecessors,48 non-C")
    for original, row in zip(direct, recipes[:64], strict=True):
        need(row["original_probe_recipe"] == original and row["input"] == fixtures.probe.leaf_recipe(original),
             "every original direct input/geometry byte is preserved")
        expected_seeds = [fixtures.probe.descriptor(original["dtype"], row["input"]["shape"],
            fixtures.probe.values(original["dtype"], original["count"], shift, original["ieee"]))
            for shift in (0,4,1)]
        need([*row["seeds"],row["compat_seed"]] == expected_seeds,
             "every original three-seed raw16 recipe is preserved")
    old_four = fixtures.legacy_population()
    for index, old in enumerate(old_four):
        for action in (1,2):
            row = recipes[96+2*index+action-1]
            need(row["original_probe_recipe"] == old and row["input"] == old["root"]
                 and [*row["seeds"],row["compat_seed"]] == [old["seed"]]*3
                 and row["triangles"][0]["action"] == action,
                 "all four frozen refusal inputs now have two separately declared actual success companions")
    complete = fixtures.coverage(recipes)
    need(complete["native_sessions"] == 16 and complete["backward_calls"] == 832
         and complete["new_typed_backward_calls"] == 832 and complete["original221_backward_calls"] == 0
         and complete["actual_lifetime_phases"] == 1664
         and complete["direct_only_cases"] == 96 and complete["migration_companion_cases"] == 8,
         "entire independent direct-only and migration populations")
    need(sum(fixtures.session_plan(), []) == list(range(104))
         and [len(value) for value in fixtures.session_plan()] == [8]*12+[2]*4,
         "twelve direct-only children plus four exact old-input migration children")
    exhaustive = [row for row in recipes if row["category"] == "all65536"]
    need(len(exhaustive) == 32, "all32 complete two-dtype/eight-layout/two-action raw16 inputs")
    for row in exhaustive:
        need(model.logical(row["seeds"][0]) == list(range(65536))
             and model.logical(row["seeds"][1]) == [(value+32768)&65535 for value in range(65536)]
             and model.logical(row["compat_seed"]) == [value^0x8001 for value in range(65536)],
             "all65536 patterns independently occur in every one of the three actual seeds")
    for row in recipes:
        need(len(row["backward_opcodes"]) == len(row["backward_versions"]) == len(row["seed_indices"]) == 8
             and row["backward_versions"] == [3]*8 and row["backward_targets"] == ["result"]*8
             and row["keeps"] == [1]*8 and row["views"] == [] and "compat_view" not in row
             and row["user_public_view_created"] is False and len(fixtures.phase_names(row)) == 16,
             "every actual call targets a triangle from the true original leaf; no renamed compatibility view")
    controls = model.controls(reader.validate_snapshot)
    need(ledger_path.read_bytes() == ledger_raw
         and all(identity((ROOT / path).read_bytes()) == fact for path, fact in files.items()),
         "all complete source files unchanged after full derivation and population controls")
    return dict(status="PASS_COMPLETE_DIRECT_LAYOUT104_REFERENCE_SOURCE_AND_MODEL_CONTROLS",
        cases=104, coverage=complete, population_sha256=fixtures.digest(recipes),
        whole_source_inverses=proofs, whole_source_edits=sum(proof["edits"] for proof in proofs), source_corruptions=negative,
        unchanged_complete_probe_helpers=helper["names"], pure_model_controls=controls,
        exact_original192_probe_preserved=True, exact_original_four_refusal_inputs_preserved=True, complete_inputs=files,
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
