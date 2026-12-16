#!/usr/bin/env python3
"""Reproduce every complete original source inverse and live original numerical predicate."""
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
LEDGER_SHA = "e71e51c7858e89b2f12478804bcaafed9a1c37829ed937d1984bee8409a7bd6d"
SCOPE_SHA = "090dc0ba94207e212f33d879b64cf457d21da8c41bfe32500060d198417f8033"
OLD_MIGRATION = "reports/capacity2409_triangle_v1/source-migration.json"
OLD_MIGRATION_SHA = "d88c5b4aa992a718a7895ea0f8407fbddaf218a4cfc6fb04a3cb9a0fa7b73f45"
CHECKER_SHA = "e30217d4d47e6b250caa3ad86de9ac103a7ac48eb05f7c43a029d8d60aa64658"
BINDING_PATH = "tests/nested_options_int32_public_ad_capacity_v1/binding.py"
BINDING_SHA = "fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050"


def need(ok, message):
    if not ok:
        raise ValueError("Int32 retained triangle source: " + str(message))


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(expected is None or identity(raw)["sha256"] == expected, "whole module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "entire loaded producer remains unchanged")
    return value


scope = module(HERE / "scope.py", "retained_triangle_exact_scope", SCOPE_SHA)


def definitions(raw):
    text = raw.decode()
    tree = ast.parse(text)
    compile(tree, "<complete-retained-source>", "exec", dont_inherit=True, optimize=0)
    return {node.name: ast.get_source_segment(text, node) for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def inverse(row, original, actual):
    need(identity(original) == row["parent"] and identity(actual) == row["derived"],
         "whole independently fixed parent and current source identities")
    body, positions = original, []
    for edit in row["edits"]:
        need(set(edit) == {"before", "after", "count"} and type(edit["count"]) is int
             and edit["count"] > 0, "explicit positive whole-source edit")
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and after and before != after and body.count(before) == count,
             "complete original edit preimage")
        cursor = 0
        for _ in range(count):
            position = body.index(before, cursor)
            body = body[:position] + after + body[position + len(before):]
            positions.append((position, before, after))
            cursor = position + len(after)
    need(body == actual, "entire current source equals the specified original derivation")
    restored = actual
    for position, before, after in reversed(positions):
        need(restored[position:position + len(after)] == after, "complete inverse span")
        restored = restored[:position] + before + restored[position + len(after):]
    need(restored == original, "every original source byte recovered")
    return dict(parent=row["parent"], current=row["derived"], literal_edits=len(row["edits"]),
                complete_original_source_inverse=True)


def check():
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_file() and not path.is_symlink(), "ordinary complete source input")
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(before.st_nlink == 1 and len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete single-link source stable through read")
        fact = identity(raw)
        need(expected is None or all(fact[k] == v for k, v in expected.items()),
             "independent complete source identity: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all source observations identical")
        return raw

    need(sorted(p.name for p in HERE.iterdir() if p.is_file()) == sorted(scope.OWN_FILES)
         and len(scope.OWN_FILES) == 20
         and sum(name.endswith(".py") for name in scope.OWN_FILES) == 18,
         "complete explicit twenty-file receiving census")
    for name in scope.OWN_FILES:
        raw = read(HERE / name)
        if name.endswith(".py"):
            compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    read(HERE / "scope.py", dict(sha256=SCOPE_SHA))
    ledger = json.loads(read(HERE / "source-inverses.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-retained-triangle.complete-original-source-inverses.v1"
         and ledger["functions"] == 2409 and ledger["profile"] == scope.PROFILE
         and len(ledger["entries"]) == 11, "all eleven complete original producer inverses")
    checker = module(ROOT / "tests/capacity2409_triangle_v1/check.py",
                     "retained_triangle_original_live_code_checker", CHECKER_SHA)
    original_to_current, checked_code, rejected = {}, 0, []
    def reject(label, action):
        try:
            action()
        except (ValueError, AssertionError, SyntaxError, KeyError, TypeError):
            rejected.append(label)
        else:
            raise ValueError("changed whole source accepted: " + label)
    for index, row in enumerate(ledger["entries"]):
        original = read(ROOT / row["parent_path"], row["parent"])
        current = read(ROOT / row["path"], row["derived"])
        proof = inverse(row, original, current)
        old_def, new_def = definitions(original), definitions(current)
        allowed = set(row["allowed_changed_definitions"])
        need(set(old_def) == set(new_def) and
             {name for name in old_def if old_def[name] != new_def[name]} == allowed,
             "only explicitly declared complete definitions change: " + row["name"])
        old = module(ROOT / row["parent_path"], "retained_original_" + str(index))
        new = module(ROOT / row["path"], "retained_current_" + str(index))
        for name in sorted(set(old_def) - allowed):
            checked_code += checker.actual_definition(getattr(old, name), getattr(new, name),
                                                        row["name"] + ":" + name)
        proof["unchanged_complete_definitions"] = sorted(set(old_def) - allowed)
        proof["changed_complete_definitions"] = sorted(allowed)
        original_to_current[row["name"]] = proof
        reject(row["name"] + ":original-truncation",
               lambda row=row, original=original, current=current: inverse(row, original[:-1], current))
        reject(row["name"] + ":current-one-byte-corruption",
               lambda row=row, original=original, current=current:
                   inverse(row, original, bytes([current[0] ^ 1]) + current[1:]))
        wrong = copy.deepcopy(row)
        wrong["derived"]["sha256"] = "0" * 64
        reject(row["name"] + ":changed-whole-derived-pin",
               lambda wrong=wrong, original=original, current=current: inverse(wrong, original, current))
    need(len(rejected) == 33, "all33 complete-source identity/refusal controls")

    old_migration = json.loads(read(ROOT / OLD_MIGRATION, dict(sha256=OLD_MIGRATION_SHA)))
    receiving = {}
    need(len(old_migration["entries"]) == 13, "all thirteen complete old numerical receiving files")
    for row in old_migration["entries"]:
        receiving[row["path"]] = inverse(row, read(ROOT / row["parent_path"], row["parent"]),
                                         read(ROOT / row["path"], row["derived"]))
    read(ROOT / BINDING_PATH, dict(sha256=BINDING_SHA))
    native = module(HERE / "native.py", "retained_int32_actual_predicates")
    for path in native.producer_paths():
        read(path)
    need(native.s.observer.WIDTH == {0:4, 1:1, 2:8, 4:8, 5:2, 6:2, 7:4}
         and native.s.observer.base.WIDTH == native.s.observer.WIDTH,
         "complete true-view and underlying physical readers agree on all seven widths")
    old_triangle = module(ROOT / "tests/rankn_triangle_v1/cases.py", "retained_old_triangle_recipes")
    old_rows = [r for r in old_triangle.cases() if r["input"]["dtype"] == 2]
    rows = native.cases.cases()
    need(len(rows) == len(old_rows) == 804
         and native.cases.digest(rows) == scope.TRIANGLE_POPULATION,
         "complete independently frozen804 Int32 triangular population")
    coverage = native.cases.coverage(rows)
    need(coverage["categories"] == {"geometry":660, "ranks":126, "rank-errors":18, "raw-bool":0}
         and coverage["dtype_ids"] == [7] and coverage["ranks"] == list(range(65))
         and coverage["retained_view_inputs"] == 126, "every original geometry/rank and true retained input")
    for original, current in zip(old_rows, rows):
        need(current["id"].replace("d7-", "d2-", 1) == original["id"]
             and all(current[k] == original[k] for k in ("category", "action", "diagonal", "retained_view"))
             and all(current["input"][k] == original["input"][k]
                     for k in ("shape", "strides", "offset", "storage_elements"))
             and current["input"]["dtype"] == 7 and current["input"]["width"] == 4,
             "all original64-bit triangular geometry with explicitly four-byte Int32 data")
    expanded = module(HERE / "expand_reference.py", "retained_added_expand_recipes")
    previous = module(ROOT / "tests/rankn_expand_v1/reference.py", "retained_old_expand_recipes")
    extra_rows, old_expand = expanded.cases(), previous.cases()
    need(extra_rows[:2676] == old_expand and len(extra_rows) == 3836
         and expanded.digest(extra_rows) == scope.EXPAND_REFERENCE_POPULATION,
         "all original2676 actual recipes preserved byte-for-byte as ordered prefix")
    need(sum(row["input"]["dtype"] == 7 for row in extra_rows) == 446
         and sum(row["input"]["dtype"] == 7 and row["action"] == 2 for row in extra_rows) == 119
         and sum(row["input"]["dtype"] != 7 and row["action"] == 2
                 and row["other"]["dtype"] == 7 for row in extra_rows) == 714,
         "all Int32 source and both mixed target directions")
    old_fixed = module(ROOT / "tests/rankn_expand_v1/fixed_cases.py", "retained_old_fixed_expand")
    fixed = native.s.fixed.cases()
    need(fixed[:138] == old_fixed.cases() and len(fixed) == 161
         and sum(row["input"]["dtype"] == 7 for row in fixed) == 23,
         "every original fixed mathematical fixture plus complete Int32 fixture layer")
    review = module(HERE / "expand_review.py", "retained_full_expand_geometry_reader")
    counts = {"1":{"success":0, "error":0}, "2":{"success":0, "error":0}}
    for row in extra_rows:
        result = review.geometry(row["input"]["shape"], row["input"]["strides"],
                                 row["sizes"] if row["action"] == 1 else row["other"]["shape"])
        counts[str(row["action"])]["success" if result is not None else "error"] += 1
    need(counts == scope.EXPAND_REFERENCE_COUNTS == review.COUNTS,
         "all planned geometry domains before any actual Torch observation")
    need(review.self_test()["examples"] == 18, "all original source-rule edge controls")
    shared_reader = module(HERE / "expand_replay.py", "retained_expand_actual_shared_serializer")
    shared_abi = shared_reader.shared_payload_abi()
    need(shared_abi["status"] == "PASS_COMPLETE_EXPAND3997_SHARED_PAYLOAD_ABI"
         and shared_abi["cases"] == 3997
         and shared_abi["source_identical_foreign_Payload_controls"] == ["producer", "physical-reader"]
         and shared_abi["complete_shared_transport_source"]["complete_original_source_inverse"] is True
         and shared_abi["payload_conversion_used"] is False,
         "complete actual packet population, unchanged physical reader and both original class refusals")
    result = dict(schema="heptatorch.int32-retained-triangle.source-preflight.v1",
        status="PASS_COMPLETE_INT32_RETAINED_TRIANGLE_SOURCE_PREFLIGHT",
        functions=2409, profile=scope.PROFILE, own_files=scope.OWN_FILES,
        own_python_source_count=18, original_source_inverses=original_to_current,
        complete_shared_payload_abi=shared_abi,
        original4944_receiving_inverses=receiving, actual_original_callable_code_checks=checked_code,
        rejected_source_control_count=len(rejected), rejected_source_controls=rejected,
        triangle_cases=804, triangle_coverage=coverage,
        expand_reference_cases=3836, expand_fixed_cases=161, expand_native_cases=3997,
        original_expand_native_cases=2814, fresh_geometry_counts=counts,
        Int32_source_old_target_cases=119, old_source_Int32_target_cases=714,
        original4944_and_resource12_still_required=True,
        all_original64_bit_geometry_and_true_view_Owner_predicates_preserved=True,
        full_numerical_execution_still_required=True, native_executed=False, Torch_executed=False,
        complete_inputs=inputs, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every full source unchanged after complete preflight")
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = check()
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
            stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "own_python_source_count",
        "actual_original_callable_code_checks", "rejected_source_control_count",
        "triangle_cases", "expand_reference_cases", "expand_native_cases")}, sort_keys=True))


if __name__ == "__main__":
    main()
