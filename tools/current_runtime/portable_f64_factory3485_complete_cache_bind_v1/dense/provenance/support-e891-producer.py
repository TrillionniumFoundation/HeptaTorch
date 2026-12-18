"""Explicit SOURCE-literal inverse; every original support predicate remains intact."""
import ast
import importlib.util
from pathlib import Path

ORIGINAL = {"bytes": 13960, "sha256": "884109d75ff7733bf27cb8fdcf8fc7938127dbb0bb2aa9935ef05b0ced69509d"}
BEFORE = b'SOURCE = {"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}\n'
AFTER = b'SOURCE = {"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}\n'


def derive(K, original):
    K.need(K.same(K.pin(original), ORIGINAL) and original.count(BEFORE) == 1, "fixed complete original support reader")
    offset = original.index(BEFORE)
    derived = original[:offset] + AFTER + original[offset + len(BEFORE):]
    K.need(derived.count(AFTER) == 1 and derived.replace(AFTER, BEFORE, 1) == original, "entire support constant inverse")
    def functions(raw):
        lines = raw.splitlines(keepends=True)
        return {n.name: b"".join(lines[n.lineno - 1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}
    before, after = functions(original), functions(derived)
    K.need(before == after and "bind" in before and "source_paths" in before, "every complete original support function body unchanged")
    left, right = ast.parse(original), ast.parse(derived)
    def outside_source(tree):
        tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "SOURCE")]
        return ast.dump(tree, include_attributes=False)
    K.need(outside_source(left) == outside_source(right), "only the explicit SOURCE constant differs")
    return derived, {"schema": "heptatorch.e891.original-support-source-constant-inverse.v1", "original": K.pin(original), "derived": K.pin(derived), "edits": [{"offset": offset, "old": BEFORE.decode(), "new": AFTER.decode()}], "whole_inverse_exact": True, "all_original_function_bodies_unchanged": sorted(before), "numeric_or_native_qualification_transferred": False}


def prepare(K, parent_prepared, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    parent = Path(parent_prepared) / "source/repository/tools/current_runtime/typed_overlap_training3476_v1"
    original = K.read(parent / "support-admission.py", ORIGINAL, 0o644)[0]
    derived, proof = derive(K, original)
    K.save(directory / "support-admission.previous.py", original)
    K.save(directory / "support-admission.py", derived)
    K.save(directory / "derivation.json", proof)
    for name in ("basis-source-checker.py", "support-evidence/partition-inverse.json", "support-evidence/owners-inverse.json", "support-evidence/scalartype-valid-size.hepta"):
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        K.save(target, K.read(parent / name, mode=0o644)[0])
    return proof


def verify(K, parent_prepared, directory, parent_runtime, runtime):
    parent_prepared, directory = Path(parent_prepared), Path(directory)
    parent = parent_prepared / "source/repository/tools/current_runtime/typed_overlap_training3476_v1"
    original = K.read(parent / "support-admission.py", ORIGINAL, 0o644)[0]
    derived, proof = derive(K, original)
    K.need(K.read(directory / "support-admission.previous.py")[0] == original and K.read(directory / "support-admission.py")[0] == derived and K.same(K.parse_json(K.read(directory / "derivation.json")[0]), proof), "whole stored source inverse independently reconstructed")
    expected = {"support-admission.py", "support-admission.previous.py", "derivation.json", "basis-source-checker.py", "support-evidence/partition-inverse.json", "support-evidence/owners-inverse.json", "support-evidence/scalartype-valid-size.hepta"}
    before = K.census(directory)
    K.need(set(before) == expected, "complete independent support producer population")
    for name in expected - {"support-admission.py", "support-admission.previous.py", "derivation.json"}:
        K.need(K.read(directory / name, mode=0o644)[0] == K.read(parent / name, mode=0o644)[0], "every original support dependency unchanged")
    old = K.load(parent / "support-admission.py", "e891_unchanged_a7_support_reader")
    new = K.load(directory / "support-admission.py", "e891_explicit_source_constant_support_reader")
    parent_result = old.bind(parent_prepared / "source/repository", parent_prepared / "source/dense-support", parent_runtime)
    successor_result = new.bind(parent_prepared / "source/repository", parent_prepared / "source/dense-support", runtime)
    for result in (parent_result, successor_result):
        K.need(result["status"] == "PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL3478_UNITS_SOURCE_ONLY" and type(result["dense_partition_units"]) is int and result["dense_partition_units"] == 30, "complete original support gate with all thirty actual units")
        K.need(all(result[k] is True for k in ("whole_original_partition_inverse", "whole_original_owner_inverse", "all3478_complete_unit_bodies_and_signatures", "all_external_signatures_and_module_DAG", "all_inputs_unchanged")), "every original support predicate retained")
        K.need(all(result[k] is False for k in ("compiler_executed", "native_application_executed", "Torch_executed", "runtime_qualified", "qualification_transferred")), "source-only support result")
    K.need(K.same(before, K.census(directory)), "whole support producer unchanged after both complete gates")
    return {"schema": "heptatorch.e891.complete-parent-and-successor-support.v1", "status": "PASS_ORIGINAL_SUPPORT_BODIES_AND_BOTH_SOURCE_DOMAINS_ONLY", "whole_support_inverse": proof, "complete_parent_support": parent_result, "complete_successor_support": successor_result, "support_source_inputs": before, "historical_native_binding_executed": False, "numerical_qualification_transferred": False}


def partition(K, parent_prepared, directory, support, runtime):
    directory = Path(directory)
    before = K.census(directory)
    successor = support["complete_successor_support"]
    manifest_raw = K.read(directory / "manifest.json", mode=0o644)[0]
    manifest = K.parse_json(manifest_raw)
    rows = successor["units"]
    expected = {"schema": "heptatorch.complete-runtime-source.v1", "name": "typed-leaf-overlap3478-v1", "runtime": {"path": "runtime.hepta", **{k: successor["source_summary"][k] for k in ("functions", "blocks", "instructions")}, "sha256": successor["source"]["sha256"]}, "units": [{"name": row["name"], "path": "units/" + row["name"] + ".hepta", "sha256": row["source"]["sha256"]} for row in rows]}
    K.need(K.same(manifest, expected) and len(rows) == 30, "complete manifest independently reconstructed from all source bodies")
    K.need(K.read(directory / "runtime.hepta")[0] == K.read(runtime)[0], "entire actual successor runtime")
    for declared, row in zip(manifest["units"], rows):
        K.read(directory / declared["path"], row["source"], 0o644)
    K.need(set(before) == {"runtime.hepta", "manifest.json", "partition.json"} | {row["path"] for row in manifest["units"]}, "all physical partition files, with no hidden addition")
    dense = Path(parent_prepared) / "source/dense-support"
    p = dense / "tools/current_runtime/integrated_is_set_to1317_v1"
    parser = K.load(p / "build_portable.py", "e891_unchanged_dense_parser_independent_partition")
    _, checked, summary = parser.check_sources(manifest, directory, parser.read_file)
    K.need(len(checked) == 30 and K.same(summary, successor["source_summary"]), "entire original parser summary, all external signatures and DAG")
    inputs = [p / "partition_portable.py", p / "build_portable.py", Path(runtime), p / "rng03.hepta", p / "owners.hepta"]
    report = {"schema": "heptatorch.complete-runtime-partition.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", **summary, "manifest_sha256": K.pin(manifest_raw)["sha256"], "compiler_executed": False, "runtime_executed": False, "original_unit_pins_reproduced": False, "inputs": {str(path): K.pin(K.read(path)[0])["sha256"] for path in inputs}}
    K.need(K.same(K.parse_json(K.read(directory / "partition.json")[0]), report), "whole actual original partition report equals independent recomputation")
    K.need(K.same(before, K.census(directory)), "all thirty physical units and complete reports unchanged")
    return {"status": "PASS_COMPLETE_E891_THIRTY_UNITS_SOURCE_ONLY", "manifest": manifest, "original_partition_report": report, "complete_partition_census": before, "compiler_executed": False}
