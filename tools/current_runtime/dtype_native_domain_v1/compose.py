#!/usr/bin/env python3
"""Compose two additional native ScalarType entries; source-only admission."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "tools/current_runtime/public_dtype_arguments_v1/compose.py"
CONTRACT_SHA = "a20367c966aac79f2ce067ee91a93163b98d93dd72bd88381ea68808865a8666"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def inverse(original, edits):
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(count == 1 and before and after and before != after and current.count(before) == count,
             "one exact complete literal source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    positioned = current
    for edit, at in reversed(list(zip(edits, positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(positioned[at:at+len(after)] == after, "complete recorded-position source inverse")
        positioned = positioned[:at] + before + positioned[at+len(after):]
    global_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_inverse.count(after) == edit["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "whole original source recovered both ways")
    return current


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(Path(path).read_bytes() == raw, "complete source remains stable while definitions load")
    return result


def compose():
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or fact == expected, "complete bound source: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "entire repeated input unchanged")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    contract_raw = read(HERE / "source-contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA, "whole native-domain source contract")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.dtype-native-domain.source.v1",
         "exact additive native-domain source contract")
    for group in ("parent_sources", "new_sources"):
        for path, fact in contract[group].items():
            read(ROOT / path, fact)
    parent = load(PARENT, read(PARENT), "dtype_native_domain_whole_original_composer")
    original, original_proof = parent.compose()
    need(original == read(ROOT / "tools/current_runtime/public_dtype_arguments_v1/exports.hepta")
         and original_proof["status"] == "PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_SOURCE_ONLY"
         and original_proof["current_functions"] == 16
         and original_proof["unchanged_original_functions"] == 12
         and original_proof["added_functions"] == 4
         and original_proof["complete_original_inverse"] is True,
         "entire original 16-function admission and its complete parent proof")
    for path, fact in original_proof["inputs"].items():
        read(path, fact)
    old_prefix = contract["original_complete_export_prefix"].encode()
    prefix = contract["new_complete_export_prefix"].encode()
    extra = read(HERE / "native.hepta")
    final = read(HERE / "exports.hepta")
    old_bodies = parent.functions(original, old_prefix)
    added = parent.functions(extra, b"")
    bodies = parent.functions(final, prefix)
    need(list(old_bodies) == contract["unchanged_original_functions"] and len(old_bodies) == 16
         and list(added) == contract["added_functions"] and len(added) == 2
         and list(bodies) == [*old_bodies, *added] and set(old_bodies).isdisjoint(added)
         and all(bodies[name] == body for name, body in old_bodies.items()),
         "all sixteen whole original bodies and exactly two additional native entries")
    need(final == prefix + original[len(old_prefix):] + extra,
         "complete aggregate has no removed, rewritten, shadowed or unparsed parent bytes")
    whole = contract["whole_original_source_inverse"]
    need(identity(original) == {key: whole["original"][key] for key in ("bytes", "sha256")}
         and identity(final) == {key: whole["current"][key] for key in ("bytes", "sha256")}
         and inverse(original, whole["edits"]) == final,
         "complete program forward, positioned inverse and global inverse")
    cast = contract["native_cast_whole_function_inverse"]
    need(identity(old_bodies["heptatorch_can_cast"]) == cast["original"]
         and identity(added["heptatorch_native_can_cast"]) == cast["current"]
         and inverse(old_bodies["heptatorch_can_cast"], cast["edits"]) ==
             added["heptatorch_native_can_cast"],
         "entire original cast category body retained with only name and admitted upper bound changed")
    need({name: identity(body) for name, body in bodies.items()} == contract["functions"],
         "every complete old and new HIA function identity")
    signatures, facts = parent.native_facts(bodies)
    need(facts == contract["static_hia"] and facts["functions"] == 18,
         "whole HIA scalar signatures, instructions, calls, edges and compiler bounds")
    exports = contract["exports"]
    need(list(exports) == [*contract["original_exports"], *contract["added_functions"]]
         and len(exports) == 7
         and all(len(signatures[name]) == count and all(kind == b"u64" for _, kind in signatures[name])
                 for name, count in exports.items()),
         "all unchanged public signatures and two additional two-u64 entries")
    header = read(HERE / "heptatorch_dtype_native.h").decode()
    declared = {name: len(arguments.split(",")) for name, arguments in
        re.findall(r"uint64_t (heptatorch_native_[a-z_]+)\(([^)]*)\);", header)}
    need(declared == {name: 2 for name in contract["added_functions"]}
         and '#include "heptatorch_dtype_arguments.h"' in header,
         "exact new C/C++ ABI declarations retain the original public header chain")
    linker = json.loads(read(ROOT / "tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json"))
    need(linker["runtime_contract"]["exports_min"] <= 7 <= linker["runtime_contract"]["exports_max"] == 32,
         "declared seven-symbol source lies within the unchanged bounded linker export capacity")
    for path in contract["new_sources"]:
        if path.endswith(".py"):
            raw = read(ROOT / path)
            tree = ast.parse(raw, filename=path)
            compile(raw, path, "exec", dont_inherit=True, optimize=0)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                    need(len(node.args) == 2 and not node.keywords, "every full source predicate has its reason")
    cases_path = ROOT / "tests/dtype_native_domain_v1/cases.py"
    cases = load(cases_path, read(cases_path), "dtype_native_domain_complete_requests")
    planned = cases.requests()
    need(len(planned) == 6728
         and sum(row["kind"] == "actual-Cpp-native-reference" for row in planned) == 4608
         and sum(row["kind"] == "independent-raw-ABI-control" for row in planned) == 2120
         and sum(row["kind"] == "actual-Cpp-native-reference"
                 and 47 in row["request"][1:] for row in planned) == 190
         and list(map(str, cases.INVALID)) == contract["native_domain"]["new_raw_invalid_values"],
         "entire new enum population and separate raw boundaries without evaluating any expected result")
    reference_path = ROOT / "tests/dtype_native_domain_v1/reference-contract.json"
    reference = json.loads(read(reference_path))
    need(reference["population"] == dict(order="api, left, right; ascending integers",
         apis=2, dtype_count=48, calls=4608, materialized_dtype_calls=4418,
         additional_undefined_calls=190, num_options_sentinel=48, undefined=47,
         invalid_enum_casts_sent_to_Torch=0)
         and reference["native_schemas"] == contract["upstream"]["native_declarations"],
         "independent official reference contains every defined native pair and no invalid enum casts")
    for path, fact in reference["support_sources"].items():
        read(ROOT / path, fact)
    for path, fact in reference["reference_sources"].items():
        read(ROOT / path, fact)
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all whole source inputs remain unchanged")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source constructor imports no Torch and performs no native or reference call")
    return final, dict(schema="heptatorch.dtype-native-domain.source-proof.v1",
        status="PASS_COMPLETE_DTYPE_NATIVE_DOMAIN_SOURCE_ONLY",
        whole_original_proof=original_proof, source=identity(final),
        whole_original_source_inverse=whole, complete_cast_function_inverse=cast,
        unchanged_original_functions=16, added_functions=2, current_functions=18,
        exports=exports, static_hia=facts, planned_native_semantic_calls=4608,
        planned_additional_undefined_calls=190, planned_raw_invalid_calls=2120,
        planned_new_entry_calls_per_load=6728, complete_original_public_ABI_unchanged=True,
        original_public_raw_invalid_controls_unchanged=True, inputs=inputs,
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False,
        native_schema_qualified=False, production_registry_changed=False,
        public_acceptance_promoted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized source-only constructor")
    source, report = compose()
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh canonical source output")
        output.mkdir(parents=True)
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_text(canonical(report) + "\n")
    print(canonical(report), flush=True)


if __name__ == "__main__":
    main()
