#!/usr/bin/env python3
"""Pure whole-source admission for additive dtype properties and actual references."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "84e34de26348ac551923055d3042329d83ad31bc74d12529ddfd2218fe9a8993"
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")


def need(ok, reason):
    if not ok:
        raise ValueError("dtype property source admission: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def complete_definition(raw, name):
    tree = ast.parse(raw)
    candidates = [node for node in tree.body
                  if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                  and node.name == name]
    need(len(candidates) == 1, "one whole top-level function or class: " + name)
    node = candidates[0]
    start = min([node.lineno] + [item.lineno for item in node.decorator_list])
    return b"".join(raw.splitlines(keepends=True)[start-1:node.end_lineno]).rstrip(b"\n") + b"\n"


def inverse(original, record, current):
    """Replay the whole forward edit and both complete inverses, including every byte."""
    need(identity(original) == {key: record["original"][key] for key in ("bytes", "sha256")}
         and identity(current) == {key: record["current"][key] for key in ("bytes", "sha256")}
         and original == record["complete_original_text"].encode("ascii"),
         "entire fixed original and current source identities")
    forward = original
    for edit in record["edits"]:
        before, after, count = edit["before"].encode("ascii"), edit["after"].encode("ascii"), edit["count"]
        need(before and after and before != after and count == 1
             and forward.count(before) == count and identity(forward) == edit["input"],
             "one complete literal source edit and exact input")
        at = forward.index(before)
        need(edit["positions_before"] == edit["positions_after"] == [at],
             "recorded whole-source edit position")
        forward = forward[:at] + after + forward[at+len(before):]
        need(identity(forward) == edit["output"], "entire edited intermediate source")
    need(forward == current, "all complete edits produce exactly the physical current source")
    positioned = global_inverse = current
    for edit in reversed(record["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at, = edit["positions_after"]
        need(positioned[at:at+len(after)] == after, "whole positional inverse bytes")
        positioned = positioned[:at] + before + positioned[at+len(after):]
        need(global_inverse.count(after) == edit["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "both complete inverses recover the same entire parent")
    preserved = []
    for row in record["complete_retained_definitions"]:
        old, new = complete_definition(original, row["name"]), complete_definition(current, row["name"])
        need(old == new and identity(old) == {key: row[key] for key in ("bytes", "sha256")},
             "entire inherited function or class body: " + row["name"])
        preserved.append(row)
    return dict(path=record["path"], original_path=record["original_path"],
        original=record["original"], current=record["current"], edits=len(record["edits"]),
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        complete_retained_definitions=preserved)


def census(raw, path):
    tree = ast.parse(raw, filename=path)
    compile(raw, path, "exec", dont_inherit=True, optimize=0)
    lines = raw.splitlines(keepends=True)
    definitions, torch_imports = [], []
    def visit(node, owners):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owners = (*owners, node.name)
            start = min([node.lineno] + [item.lineno for item in node.decorator_list])
            body = b"".join(lines[start-1:node.end_lineno]).rstrip(b"\n") + b"\n"
            definitions.append(dict(name=".".join(owners), kind=type(node).__name__, **identity(body)))
        if isinstance(node, ast.Import) and any(item.name == "torch" or item.name.startswith("torch.")
                                               for item in node.names):
            torch_imports.append(list(owners))
        if isinstance(node, ast.ImportFrom) and node.module is not None and (
                node.module == "torch" or node.module.startswith("torch.")):
            torch_imports.append(list(owners))
        for child in ast.iter_child_nodes(node):
            visit(child, owners)
    visit(tree, ())
    return dict(source=identity(raw), complete_definitions=definitions,
                direct_Torch_import_owners=torch_imports)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized CPython3.12 source-only admission")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "no actual reference import during source admission")
    common_path = HERE / "common.py"
    raw_common = common_path.read_bytes()
    need(identity(raw_common) == COMMON, "whole original byte/custody helpers before loading")
    specification = importlib.util.spec_from_file_location("dtype_properties_source_common", common_path)
    common = importlib.util.module_from_spec(specification)
    exec(compile(raw_common, str(common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
    need(common_path.read_bytes() == raw_common, "whole helper source remains unchanged while loading")
    inputs = common.Inputs()
    inputs.read(Path(__file__))
    inputs.read(common_path, COMMON)
    ledger = inputs.json(HERE / "source-edits.json", dict(sha256=LEDGER_SHA))
    need(ledger["schema"] == "heptatorch.dtype-properties.source-and-reference-inverse.v1"
         and len(ledger["files"]) == 14 and len(ledger["complete_whole_Python_source_inverses"]) == 3
         and ledger["retained_complete_definition_count"] == 18,
         "all fourteen fixed source/reference inputs and three complete Python derivations")
    sources = {}
    for path, expected in ledger["files"].items():
        sources[path] = inputs.read(ROOT / path, {key: expected[key] for key in ("bytes", "sha256")})
    inverses = []
    for record in ledger["complete_whole_Python_source_inverses"]:
        original = inputs.read(ROOT / record["original_path"],
                               {key: record["original"][key] for key in ("bytes", "sha256")})
        inverses.append(inverse(original, record, sources[record["path"]]))
    need(sum(len(row["complete_retained_definitions"]) for row in inverses) == 18
         and [row["edits"] for row in inverses] == [3, 3, 4],
         "all eighteen complete inherited definitions, including the entire Inputs class")
    prep = ledger["exact_original_preparation_workflow"]
    inputs.read(ROOT / prep["path"], {key: prep[key] for key in ("bytes", "sha256")})
    need(len(ledger["preparation_source_pins"]) == 3,
         "all additional original private-preparation source inputs")
    for path, fact in ledger["preparation_source_pins"].items():
        inputs.read(ROOT / path, {key: fact[key] for key in ("bytes", "sha256")})

    core_path = "tools/current_runtime/dtype_properties_v1/compose.py"
    core = common.module(ROOT / core_path, {key: ledger["files"][core_path][key]
                         for key in ("bytes", "sha256")}, inputs, "dtype_properties_complete_source_composer")
    aggregate, source_proof = core.compose()
    need(source_proof["status"] == "PASS_COMPLETE_DTYPE_PROPERTY_SOURCE_AND_INVERSES_ONLY"
         and source_proof["source"] == identity(aggregate)
         and source_proof["unchanged_original_functions"] == 18
         and source_proof["added_functions"] == 7 and source_proof["current_functions"] == 25
         and len(source_proof["source_model_controls"]) == 4
         and source_proof["HIA_compiled"] is False and source_proof["HIA_executed"] is False,
         "entire original native-domain admission, new property proof and all four source controls")
    for path, fact in source_proof["all_source_inputs"].items():
        inputs.read(path, fact)

    contract = json.loads(sources["tests/dtype_properties_v1/reference-contract.json"])
    need(contract["schema"] == "heptatorch.dtype-properties.reference-contract.v1"
         and contract["population"]["public_dtype_objects"] == 47
         and contract["population"]["public_members"] == 7
         and contract["population"]["observations"] == 329
         and contract["population"]["invalid_identifiers_sent_to_Torch"] == 0
         and contract["population"]["Undefined_sent_to_Torch"] is False
         and contract["population"]["actual_property_values_are_not_present_in_this_contract"] is True
         and contract["process_budgets_seconds"] == dict(observe=180),
         "result-free actual public request population and explicit original-supervisor budget")
    for group in ("support_sources", "reference_sources"):
        for path, fact in contract[group].items():
            inputs.read(ROOT / path, fact)
    cases_path = "tests/dtype_properties_v1/cases.py"
    cases = common.module(ROOT / cases_path, contract["reference_sources"][cases_path],
                          inputs, "dtype_properties_requests_without_results")
    planned = cases.requests()
    need(cases.MEMBERS == tuple(contract["members"])
         and [dict(id=row[0], enum_name=row[1], python_name=row[2]) for row in cases.TYPES]
              == contract["public_types"]
         and len(planned) == 329
         and all(set(row) == {"index", "dtype", "enum_name", "python_name",
                              "member", "operation", "invoke_method"} for row in planned)
         and all(type(row["invoke_method"]) is bool and row["index"] == index
                 and row["dtype"] == index // 7 and row["operation"] == index % 7
                 and row["member"] == contract["members"][index % 7]
                 and row["invoke_method"] == (row["member"] in ("to_real", "to_complex"))
                 for index, row in enumerate(planned)),
         "every source request binding and method/property distinction, without evaluating results")
    upstream_path = "tests/dtype_properties_v1/upstream.py"
    upstream = common.module(ROOT / upstream_path, contract["reference_sources"][upstream_path],
                             inputs, "dtype_properties_complete_source_capture_interface")
    profile, _ = upstream.profile()
    need(profile["whole_files"] == 23 and len(profile["files"]) == 23
         and profile["source_commit"] == contract["source_commit"]
         and profile["wheel_git_commit"] == contract["wheel_git_commit"],
         "all twenty-three property source pairs retain both distinct upstream Git identities")

    collect_path = "tests/dtype_properties_v1/collect.py"
    collector = common.module(ROOT / collect_path,
        {key: ledger["files"][collect_path][key] for key in ("bytes", "sha256")},
        inputs, "dtype_properties_reference_argv_only")
    base = Path("/dtype-properties-source-interface")
    prefix, wheel, manifest, fixed, output = (base / "private", base / "private/pytorch-reference-wheel.whl",
        base / "manifest.json", base / "upstream-source", base / "collection")
    argv = collector.command(prefix, wheel, manifest, fixed, output)
    need(argv == [str(prefix / "bin/python3.12"), "-I", "-B", str(HERE / "reference.py"),
                  "--prefix", str(prefix), "--wheel", str(wheel), "--copied-manifest", str(manifest),
                  "--source-evidence", str(fixed), "--output", str(output / "observed")],
         "actual reference argv uses its distinct physical source and all five exact path options")
    python = {path: census(raw, path) for path, raw in sources.items() if path.endswith(".py")}
    python[str(Path(__file__).relative_to(ROOT))] = census(inputs.read(Path(__file__)), str(Path(__file__)))
    imports = {path: row["direct_Torch_import_owners"] for path, row in python.items()
               if row["direct_Torch_import_owners"]}
    need(imports == {"tests/dtype_properties_v1/reference.py": [["main"]]},
         "the sole direct Torch import is inside the separately supervised actual writer main")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "the complete source admission executed no Torch import")
    return dict(schema="heptatorch.dtype-properties.complete-source-preflight.v1",
        status="PASS_COMPLETE_PROPERTY_AND_REFERENCE_SOURCE_ONLY",
        complete_source_proof=source_proof, complete_Python_source_inverses=inverses,
        complete_Python_census=python, complete_reference_contract=contract,
        exact_original_preparation_workflow=prep,
        planned_actual_public_observations=329, planned_public_dtype_objects=47,
        planned_public_members=7, planned_reference_argv_interface=argv,
        actual_reference_values_evaluated_here=0, complete_inputs=inputs.recheck(),
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False,
        property_ABI_runtime_qualified=False, Python_dtype_object_implemented=False,
        production_registry_changed=False, public_acceptance_promoted=False,
        public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = check()
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(canonical(result) + "\n")
    print(canonical(result), flush=True)


if __name__ == "__main__":
    main()
