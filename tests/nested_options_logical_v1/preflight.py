#!/usr/bin/env python3
"""Parse all candidate producers and replay full source inverses before a native build."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED_NEW_PYTHON = [
    "tests/nested_options_logical_v1/ad_regressions.py",
    "tests/nested_options_logical_v1/adapters.py",
    "tests/nested_options_logical_v1/archive_controls.py",
    "tests/nested_options_logical_v1/binding.py",
    "tests/nested_options_logical_v1/build_bridge.py",
    "tests/nested_options_logical_v1/cases.py",
    "tests/nested_options_logical_v1/coexistence_scope.py",
    "tests/nested_options_logical_v1/coupled.py",
    "tests/nested_options_logical_v1/fresh44.py",
    "tests/nested_options_logical_v1/gate_derivation.py",
    "tests/nested_options_logical_v1/inherit.py",
    "tests/nested_options_logical_v1/integration.py",
    "tests/nested_options_logical_v1/logical.py",
    "tests/nested_options_logical_v1/nested_coupled.py",
    "tests/nested_options_logical_v1/nested_gate.py",
    "tests/nested_options_logical_v1/nested_reference.py",
    "tests/nested_options_logical_v1/nested_training.py",
    "tests/nested_options_logical_v1/preflight.py",
    "tests/nested_options_logical_v1/prepare.py",
    "tests/nested_options_logical_v1/reference.py",
    "tests/nested_options_logical_v1/roll4602.py",
    "tests/nested_options_logical_v1/run.py",
    "tests/nested_options_logical_v1/training.py",
    "tools/current_runtime/nested_options_logical_v1/archive_check.py",
    "tools/current_runtime/nested_options_logical_v1/build.py",
    "tools/current_runtime/nested_options_logical_v1/compose.py",
    "tools/current_runtime/nested_options_logical_v1/derive.py"
]
EXPECTED_NESTED_PYTHON = [
    "tests/nested_dual_options_v1/ad_regressions.py",
    "tests/nested_dual_options_v1/binding.py",
    "tests/nested_dual_options_v1/build_bridge.py",
    "tests/nested_dual_options_v1/cases.py",
    "tests/nested_dual_options_v1/coexistence_scope.py",
    "tests/nested_dual_options_v1/coupled.py",
    "tests/nested_dual_options_v1/fresh44.py",
    "tests/nested_dual_options_v1/gate_derivation.py",
    "tests/nested_dual_options_v1/inherit.py",
    "tests/nested_dual_options_v1/integration.py",
    "tests/nested_dual_options_v1/nested_coupled.py",
    "tests/nested_dual_options_v1/nested_gate.py",
    "tests/nested_dual_options_v1/nested_reference.py",
    "tests/nested_dual_options_v1/nested_training.py",
    "tests/nested_dual_options_v1/prepare.py",
    "tests/nested_dual_options_v1/reference.py",
    "tests/nested_dual_options_v1/roll4602.py",
    "tests/nested_dual_options_v1/run.py",
    "tests/nested_dual_options_v1/training.py",
    "tools/current_runtime/nested_dual_options_v1/build.py",
    "tools/current_runtime/nested_dual_options_v1/compose.py",
    "tools/current_runtime/nested_dual_options_v1/derive.py"
]


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def function_nodes(raw):
    tree = ast.parse(raw)
    return {node.name: ast.dump(node, include_attributes=False) for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    packages = ("nested_options_logical_v1", "rankn_logical_reduce230_v1", "rankn_logical_axes231_v1")
    records = {}
    for package in (*packages, "nested_dual_options_v1"):
        for root in (ROOT / "tools/current_runtime" / package, ROOT / "tests" / package):
            paths = sorted(root.glob("*.py"))
            need(paths, "each complete candidate source package exists")
            for path in paths:
                raw = path.read_bytes()
                ast.parse(raw, filename=str(path), mode="exec")
                records[str(path)] = identity(raw)
    actual_new = {Path(path).relative_to(ROOT).as_posix() for path in records
                  if "/nested_options_logical_v1/" in path}
    need(actual_new == set(EXPECTED_NEW_PYTHON), "complete exact new Python source census")
    actual_nested = {Path(path).relative_to(ROOT).as_posix() for path in records
                     if "/nested_dual_options_v1/" in path}
    need(len(actual_nested) == len(EXPECTED_NESTED_PYTHON) == 22
         and actual_nested == set(EXPECTED_NESTED_PYTHON),
         "complete unchanged original receiving Python source census")
    for package, expected in (("rankn_logical_reduce230_v1", 9), ("rankn_logical_axes231_v1", 10)):
        need(sum("/" + package + "/" in path for path in records) == expected,
             "complete preserved original logical source census")
    current = ROOT / "tools/current_runtime/nested_options_logical_v1"
    composer = load(current / "compose.py", "logical2345_source_preflight")
    for path, digest in composer.MODULES.items():
        need(identity((current.parent / path).read_bytes())["sha256"] == digest,
             "every complete explicitly pinned source constructor/helper")
    builder = load(current / "derive.py", "logical2345_builder_preflight")
    builder_source, builder_proof = builder.derive()
    ast.parse(builder_source, filename=str(current / "build.py") + ":derived")
    need(builder_proof["complete_original_source_inverse"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"],
         "full previous native builder retained")
    binding = load(HERE / "binding.py", "logical2345_artifact_reader_preflight")
    ast.parse(binding._derived, filename=str(HERE / "binding.py") + ":derived")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"],
         "full previous cold-pair and artifact reader retained")
    inherited = load(HERE / "inherit.py", "logical2345_complete_receiving_entries")
    inherited_proofs = {}
    for name in inherited.EDITS:
        _, raw, proof = inherited.derive(name)
        ast.parse(raw, filename=str(HERE / name) + ":complete-derived2345")
        need(proof["complete_original_source_inverse"]
             and proof["complete_existing_nested_and_training_populations_preserved"],
             "complete receiving entry and every original gate retained")
        inherited_proofs[name] = proof
    nested_training = load(HERE / "nested_training.py", "logical2345_complete_nested_training_preflight")
    nested_training_proofs = {}
    for name in nested_training.PINS:
        _, raw, proof = nested_training.derive(name)
        need(proof["whole_original_source_inverse"], "whole original nested training producer")
        ast.parse(raw, filename="complete-nested-training:" + name)
        nested_training_proofs[name] = proof
    nested_gate = load(HERE / "gate_derivation.py", "logical2345_complete_mixed_gate_preflight")
    raw, mixed_gate_proof = nested_gate.derive()
    need(mixed_gate_proof["whole_original_source_inverse"], "whole original mixed88 coordinator")
    ast.parse(raw, filename="complete-original-mixed88-coordinator")
    preparation = load(HERE / "prepare.py", "logical2345_preparation_preflight")
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    original_gate = ROOT / lock["original_package"]
    need({str(path.relative_to(original_gate)) for path in original_gate.rglob("*") if path.is_file()}
         == set(lock["files"]), "every entire original29-file mixed gate")
    for name, wanted in lock["files"].items():
        need(identity((original_gate / name).read_bytes()) == wanted, "whole fixed original mixed-gate source")
    mixed_scope_proofs = {}
    for key, name in (("scope", "scope.py"), ("execution_counts", "frozen/execution_support_v2.py")):
        # The exact original preparation API admits its declared two- and
        # three-field edit tuples. The inherited entry API takes triples.
        raw, proof = preparation.derive((original_gate / name).read_bytes(), lock[key]["edits"])
        need(identity(raw)["sha256"] == lock[key]["after"] and proof["whole_original_source_inverse"],
             "full original mixed scope/count source inverse")
        if key == "scope":
            need(raw == (HERE / "coexistence_scope.py").read_bytes(), "unchanged complete receiving coexistence predicates")
        ast.parse(raw, filename="complete-mixed88:" + name)
        mixed_scope_proofs[key] = proof
    adapters = load(HERE / "adapters.py", "logical2345_population_preflight")
    sources, proofs = adapters.derive()
    for key, raw in sources.items():
        ast.parse(raw, filename=proofs["files"][key]["path"] + ":derived2345")
    for key, changed in (("230-native.py", {"bind_build", "main"}), ("231-native.py", {"main"})):
        row = proofs["files"][key]
        old, new = function_nodes(Path(row["path"]).read_bytes()), function_nodes(sources[key])
        need(set(old) == set(new) and all(old[name] == new[name] for name in old if name not in changed),
             "all native numeric, input/graph, metadata, Owner and refusal functions are AST-identical")
    cleanup_inverse = {}
    for name, expected in (
        ("tests/rankn_logical_reduce230_v1/native.py", "8832d65d9ff50625ee799f9f740843d880e1bbd702e30fe3e079081cb474800f"),
        ("tests/rankn_logical_axes231_v1/native.py", "2b04c48f3bcc692a5199af58fb8026cfd9e17f7db14dd2d10bb24f528091c77a"),
    ):
        restored = (ROOT / name).read_text()
        for current_text, previous in (
            ("        release_view = (147,1,5,view)\n        release_leaf = (147,1,5,leaf)\n", "        release_view = (147,1,5,view)\n"),
            ("        release_view = (211,1,4,view)\n        release_leaf = (211,1,4,leaf)\n", "        release_view = (211,1,4,view)\n"),
            ("+[release_view,release_leaf],label=label+\"-cleanup\")", "+[release_view,(147,1,5,leaf)],label=label+\"-cleanup\")"),
        ):
            need(restored.count(current_text) == 1, "one exact original cleanup substitution")
            restored = restored.replace(current_text, previous, 1)
        need(identity(restored.encode())["sha256"] == expected, "complete original cleanup source inverse")
        cleanup_inverse[name] = expected
    def fixture(name, parameters, body):
        return (f"fn {name}({parameters}) -> (u64) effects(read,write,trap) entry(start)\n"
                f"block start({parameters})\n" + body + "end\n").encode()
    two = fixture("two", "a:u64,b:u64", "  ret(a)\n")
    zero = fixture("zero", "", '  v0:u64 = const() {"value":0}\n  ret(v0)\n')
    declarations = {"two": two, "zero": zero}
    def caller(target, arguments):
        return fixture("caller", "", '  v0:u64 = const() {"value":0}\n'
            + f"  v1:u64 = call({arguments}) " + '{"function":"' + target + '"}\n  ret(v1)\n')
    arity = {}
    for package in packages[1:]:
        parser_module = load(ROOT / "tools/current_runtime" / package / "compose.py", package + "_arity")
        need(parser_module.signatures(declarations) == {"two": ["a:u64", "b:u64"], "zero": []},
             "parameter-list parser ends before return/effects/entry parentheses")
        for target, arguments in (("two", "v0,v0"), ("zero", "")):
            parser_module.check_body("caller", caller(target, arguments), declarations)
        rejected = 0
        for target, arguments in (("two", ""), ("two", "v0"), ("two", "v0,v0,v0"), ("zero", "v0")):
            try:
                parser_module.check_body("caller", caller(target, arguments), declarations)
            except ValueError as error:
                need("complete native call arity:" in str(error), "actual original call-arity rejection")
                rejected += 1
            else:
                raise AssertionError("invalid native arity was admitted")
        need(rejected == 4, "all original native missing/extra-argument controls reject")
        arity[package] = dict(valid=2, rejected=4)
    archive_controls = load(HERE / "archive_controls.py", "logical2345_archive_transport_controls")
    archive_control_report = archive_controls.run()
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "complete Python producer census unchanged")
    report = dict(schema="heptatorch.nested-options-logical.preflight.v1",
        status="PASS_COMPLETE_SOURCE_AST_AND_INVERSES", python_sources=records,
        python_source_count=len(records), builder_derivation=builder_proof,
        binding_derivation=binding.BINDING_DERIVATION, population_derivation=proofs,
        complete_receiving_entry_inverses=inherited_proofs,
        complete_nested_training_inverses=nested_training_proofs,
        complete_mixed_gate_inverse=mixed_gate_proof, complete_mixed_scope_inverses=mixed_scope_proofs,
        original_cleanup_inverse=cleanup_inverse, original_arity_controls=arity,
        disposable_archive_transport_controls=archive_control_report,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], python_source_count=len(records)), sort_keys=True))


if __name__ == "__main__":
    main()
