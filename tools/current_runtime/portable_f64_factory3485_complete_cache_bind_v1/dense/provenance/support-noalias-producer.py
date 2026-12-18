"""Explicit SOURCE-literal inverse; every original support predicate remains intact."""
import ast
import importlib.util
from pathlib import Path

ORIGINAL = {"bytes": 13960, "sha256": "884109d75ff7733bf27cb8fdcf8fc7938127dbb0bb2aa9935ef05b0ced69509d"}
BEFORE = b'SOURCE = {"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}\n'
AFTER = b'SOURCE = {"bytes":11598882,"sha256":"e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"}\n'


def derive(K, original):
    K.need(K.same(K.pin(original), ORIGINAL), "fixed complete original support reader")
    replacements=[
        ("SOURCE",BEFORE,AFTER),
        ("prefix",b'PREFIX = "hiaoverlap3478"\n',b'PREFIX = "hiafactory3485noalias"\n'),
        ("whole function population",b'core["functions"]==3478',b'core["functions"]==3485'),
        ("whole matched bodies",b'summary["complete_core_bodies_matched"]==3478',b'summary["complete_core_bodies_matched"]==3485'),
        ("manifest name",b'"name":"typed-leaf-overlap3478-v1"',b'"name":"f64-autograd-factory3485-noalias-v1"'),
        ("separate support schema",b'"schema":"heptatorch.training3478.complete-dense-support.v1"',b'"schema":"heptatorch.noalias3485.complete-dense-support.v1"'),
        ("explicit source population status",b'PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL3478_UNITS_SOURCE_ONLY',b'PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL3485_UNITS_SOURCE_ONLY'),
        ("explicit checked body population",b'"all3478_complete_unit_bodies_and_signatures":True',b'"all3485_complete_unit_bodies_and_signatures":True'),
    ]
    derived=original;edits=[]
    for name,previous,current in replacements:
        K.need(derived.count(previous)==1,"one explicit complete support edit: "+name)
        at=derived.index(previous);derived=derived[:at]+current+derived[at+len(previous):]
        edits.append({"label":name,"offset":at,"old":previous.decode(),"new":current.decode()})
    recovered=derived
    for row in reversed(edits):
        at=row["offset"];before=row["old"].encode();after=row["new"].encode()
        K.need(recovered[at:at+len(after)]==after,"exact support inverse extent")
        recovered=recovered[:at]+before+recovered[at+len(after):]
    K.need(recovered==original,"whole original support inverse")
    def bodies(raw):
        lines=raw.splitlines(keepends=True)
        return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
    left,right=bodies(original),bodies(derived)
    K.need(set(left)==set(right) and [n for n in left if left[n]!=right[n]]==["bind"],"only complete bind literals change")
    K.need(all(left[n]==right[n] for n in left if n!="bind"),"all other seven support helper bodies unchanged")
    def outside(tree):
        tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=="bind") and not (isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("SOURCE","PREFIX"))]
        return ast.dump(tree,include_attributes=False)
    K.need(outside(ast.parse(original))==outside(ast.parse(derived)),"all original support pins, limits and external signatures retained")
    return derived,{"schema":"heptatorch.noalias3485.complete-support-literal-inverse.v1","original":K.pin(original),"derived":K.pin(derived),"edits":edits,"whole_inverse_exact":True,"unchanged_complete_functions":sorted(set(left)-{"bind"}),"changed_function":"bind","original_predicates_retained_with_exact_new_function_count":True,"original_unit_count":30,"numeric_or_native_qualification_transferred":False}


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
    for result,functions in ((parent_result,3478),(successor_result,3485)):
        K.need(result["status"] == "PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL"+str(functions)+"_UNITS_SOURCE_ONLY" and type(result["dense_partition_units"]) is int and result["dense_partition_units"] == 30, "complete original support gate with all thirty actual units")
        K.need(all(result[k] is True for k in ("whole_original_partition_inverse", "whole_original_owner_inverse", "all"+str(functions)+"_complete_unit_bodies_and_signatures", "all_external_signatures_and_module_DAG", "all_inputs_unchanged")), "every original support predicate retained")
        K.need(all(result[k] is False for k in ("compiler_executed", "native_application_executed", "Torch_executed", "runtime_qualified", "qualification_transferred")), "source-only support result")
    K.need(K.same(before, K.census(directory)), "whole support producer unchanged after both complete gates")
    return {"schema": "heptatorch.noalias3485.complete-base-and-successor-support.v1", "status": "PASS_COMPLETE_BASE_AND3485_SUPPORT_INVERSES_SOURCE_ONLY", "whole_support_inverse": proof, "complete_parent_support": parent_result, "complete_successor_support": successor_result, "support_source_inputs": before, "historical_native_binding_executed": False, "numerical_qualification_transferred": False}


def partition(K, parent_prepared, directory, support, runtime):
    directory = Path(directory)
    before = K.census(directory)
    successor = support["complete_successor_support"]
    manifest_raw = K.read(directory / "manifest.json", mode=0o644)[0]
    manifest = K.parse_json(manifest_raw)
    rows = successor["units"]
    expected = {"schema": "heptatorch.complete-runtime-source.v1", "name": "f64-autograd-factory3485-noalias-v1", "runtime": {"path": "runtime.hepta", **{k: successor["source_summary"][k] for k in ("functions", "blocks", "instructions")}, "sha256": successor["source"]["sha256"]}, "units": [{"name": row["name"], "path": "units/" + row["name"] + ".hepta", "sha256": row["source"]["sha256"]} for row in rows]}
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
    return {"status": "PASS_COMPLETE_NOALIAS3485_THIRTY_UNITS_SOURCE_ONLY", "manifest": manifest, "original_partition_report": report, "complete_partition_census": before, "compiler_executed": False}
