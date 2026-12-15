#!/usr/bin/env python3
"""Preserve the full2366 predecessor checks and prove the capacity/gate source inverses."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CURRENT = ROOT / "tools/current_runtime"
DIRECTORY = CURRENT / "nested_options_triangle_capacity_v1"
OWN = (
    "tools/current_runtime/nested_options_triangle_capacity_v1/compose.py",
    "tools/current_runtime/nested_options_triangle_capacity_v1/derive.py",
    "tools/current_runtime/nested_options_triangle_capacity_v1/build.py",
    "tests/nested_options_triangle_capacity_v1/binding.py",
    "tests/nested_options_triangle_capacity_v1/preflight.py",
)
GATE_LEDGER_SHA = "22c4a571119ea44caa67bee3df07e4d394f2c69fa8bd3dc186d4a4daacc678c0"
GATE_FILES = ("README.md", "admission.py", "check.py", "collect.py", "counts_control.py",
              "derive.py", "edits.json", "launch.py", "native.py", "qualify.py",
              "reference_custody.py", "replay.py", "verify.py")
PARENT_PREFLIGHT = ROOT / "tests/nested_options_triangle_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "971ce04210e9822d87026ed6a2111d30b1ff494383492b01e78394e064a35548"


def need(ok, reason):
    if not ok:
        raise ValueError("capacity2366 source preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, capture, expected=None):
    path = Path(path).resolve(strict=True)
    raw = capture(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(capture(path) == raw, "complete imported source unchanged")
    return value


def gate_sources(capture):
    raw = capture(DIRECTORY / "gate-inverses.json", dict(sha256=GATE_LEDGER_SHA))
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.triangle-capacity.complete-receiving-gate-inverses.v1"
         and ledger["old_namespace"] == "tests/nested_triangle_forward_v1"
         and ledger["new_namespace"] == "tests/nested_triangle_capacity_v1"
         and ledger["functions"] == 2366 and tuple(ledger["entries"]) == GATE_FILES,
         "all thirteen whole physical receiving files")
    current_dir = ROOT / "tests/nested_triangle_capacity_v1"
    need(sorted(p.name for p in current_dir.iterdir() if p.is_file()) == sorted(GATE_FILES),
         "exact complete receiving file census")
    proofs = {}
    for name, row in ledger["entries"].items():
        need(row["parent_path"] == "tests/nested_triangle_forward_v1/" + name
             and row["path"] == "tests/nested_triangle_capacity_v1/" + name,
             "exact complete original and receiving source locations")
        original = capture(ROOT / row["parent_path"], row["parent"])
        actual = capture(ROOT / row["path"], row["derived"])
        body, positions = original, []
        for edit in row["edits"]:
            need(set(edit) == {"before", "after", "count"}
                 and type(edit["count"]) is int and edit["count"] > 0,
                 "positive exact complete receiving substitution")
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(before and after and before != after and body.count(before) == count,
                 "entire receiving source preimage")
            cursor = 0
            for _ in range(count):
                position = body.index(before, cursor)
                body = body[:position] + after + body[position + len(before):]
                positions.append((position, before, after))
                cursor = position + len(after)
        need(body == actual, "complete receiving source equals declared whole derivation")
        inverse = actual
        for position, before, after in reversed(positions):
            need(inverse[position:position + len(after)] == after, "entire exact inverse span")
            inverse = inverse[:position] + before + inverse[position + len(after):]
        need(inverse == original, "every original receiving-source byte recovered")
        if name.endswith(".py"):
            for label, source in (("original", original), ("current", actual)):
                compile(ast.parse(source, filename=name + ":" + label), name + ":" + label,
                        "exec", dont_inherit=True, optimize=0)
        proofs[name] = dict(original=row["parent"], derived=row["derived"],
            substitutions=len(row["edits"]), complete_original_source_inverse=True)
    return proofs


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    records = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1
             and len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in fields),
             "ordinary whole unchanged input")
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole complete expected input: " + str(path))
        need(records.setdefault(str(path), fact) == fact, "unchanged repeated input")
        return raw

    need({p.name for p in DIRECTORY.glob("*.py")} == {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact complete five-file capacity source/build/admission package")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-triangle.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_TRIANGLE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["original2360_explicit_python_source_count"] == 24
         and parent["rejected_source_control_count"] == 6
         and parent["frozen_native_functions"] == 5
         and parent["frozen_direct_helpers"] == 21
         and parent["final_functions"] == 2366 and parent["parent_functions"] == 2360
         and parent["source_only"] is True
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "complete independently executed original2366 preflight retained")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    capture(PARENT_PREFLIGHT, dict(sha256=PARENT_PREFLIGHT_SHA))
    composer = load(DIRECTORY / "compose.py", "capacity_source_complete_composer", capture)
    for relative, pin in composer.MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    _, _, owner_support, _ = composer.owner_support(capture)
    need(len(owner_support["complete_functions"]) == 10
         and owner_support["actual_transaction_route"] == ["step", "tensor_step", "step_impl", "entry"]
         and owner_support["complete_original_owner_unit_unchanged"],
         "all actual separately compiled Owner transaction functions before reconstruction")
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "capacity_source_exact_patch", capture)
    original, replacement, policies, static = patch.source_check()
    for relative, fact in static["complete_inputs"].items():
        capture(ROOT / relative, fact)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "capacity_source_hia_parser", capture)
    parser_module = load(CURRENT / "typed_owned_sgd_v1/compose.py", "capacity_source_ssa_parser", capture)
    need(list(primitives.functions(original)) == list(primitives.functions(replacement)) ==
         ["storage_capacity"] and len(policies) == 11
         and static["complete_function_inverse"] and static["functions_added"] == 0
         and static["literal_source_edits"] == 1,
         "complete one-function planner and ten full preserved policy roots")
    parser_module.check_ssa("storage_capacity", replacement)
    fixture = composer.HEADER + b"".join(policies.values())
    rejected = []

    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("changed complete source accepted: " + label)

    reject("wrong-complete-parent-hash", lambda: patch.apply(fixture, 11, "0" * 64))
    reject("wrong-complete-function-census", lambda: patch.apply(fixture, 12, identity(fixture)["sha256"]))
    changed_policy = policies["so_state_migrate"].replace(b"block ", b"block  ", 1)
    broken = fixture.replace(policies["so_state_migrate"], changed_policy, 1)
    need(broken != fixture, "actual complete policy mutation")
    reject("changed-preserved-policy-with-correct-whole-hash",
           lambda: patch.apply(broken, 11, identity(broken)["sha256"]))
    reject("truncated-replacement-function", lambda: primitives.functions(replacement[:-4]))
    reject("duplicate-replacement-function", lambda: primitives.functions(replacement + replacement))
    reject("unparsed-replacement-suffix", lambda: primitives.functions(replacement + b"# hidden\n"))
    need(len(rejected) == 6, "six complete source identity/census/policy/parser refusals")
    builder = load(DIRECTORY / "derive.py", "capacity_source_full_builder", capture)
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"],
         "full original2366 cold coordinator remains intact")
    compile(ast.parse(body), "<capacity2366-entire-builder>", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "capacity_source_full_binding", capture)
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 12
         and binding.BINDING_DERIVATION[
             "all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.PROFILES ==
             {"nestedtrianglecapacity_2366": {"functions": 2366, "prefix": "hianestedtrianglecapacity"}},
         "entire original2366 artifact/cold reader with one explicit capacity profile")
    compile(ast.parse(binding._derived), "<capacity2366-entire-binding>", "exec",
            dont_inherit=True, optimize=0)
    gates = gate_sources(capture)
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "all whole static inputs unchanged")
    report = dict(schema="heptatorch.nested-triangle-capacity.preflight.v1",
        status="PASS_COMPLETE_CAPACITY2366_SOURCE_PREFLIGHT",
        functions=2366, parent_functions=2366, changed_function="storage_capacity", functions_added=0,
        own_python_source_count=5, original2366_preflight=identity(parent_raw),
        complete_capacity_static_proof=static, complete_builder_derivation=builder_proof,
        complete_separately_compiled_owner_support=owner_support,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_receiving_gate_files=13, complete_receiving_gate_inverses=gates,
        whole_original_gate_derivations_required=5, original_gate_negative_controls_required=19,
        original_forward_cases=4944, original_resource_sessions=12,
        original_address_limit_bytes=20 << 20, original_actual_allocation_failures=36,
        original_same_process_recoveries=12, original_resource_predicates_changed=False,
        rejected_source_controls=rejected, rejected_source_control_count=len(rejected),
        complete_inputs=records, entire_parent_reconstruction_still_required=True,
        source_only=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "complete_receiving_gate_files",
         "rejected_source_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
