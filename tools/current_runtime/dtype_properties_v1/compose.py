#!/usr/bin/env python3
"""Admit the complete additive dtype property source and its pure integer model."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "tools/current_runtime/dtype_native_domain_v1/compose.py"
ORIGINAL_SCALAR = ROOT / "tools/current_runtime/public_dtype_arguments_v1/compose.py"
CONTRACT_SHA = "217db6d8377fedeb1a41a8126cb888deb6a66c9ffc44aa57ca7aeaf5810dbde9"
PROOF = dict(bytes=17846, sha256="b81322da2b1884e0354f4ab75d6672512056f32e1f67d83710e0d4f30ec6ea9d")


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
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "ordinary whole source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        fact = identity(raw)
        need(len(raw) == before.st_size and
             all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete input unchanged during read: " + str(path))
        need(expected is None or fact == expected, "whole fixed source identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,
             "entire repeated input remains unchanged")
        inputs[str(path)] = fact
        return raw

    read(Path(__file__))
    contract_raw = read(HERE / "source-contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA, "whole property source contract")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.dtype-properties.source.v1"
         and contract["parent"]["functions"] == 18 and contract["parent"]["exports"] == 7,
         "exact eighteen-function seven-export original source")
    for group in ("parent_sources", "new_sources"):
        for path, expected in contract[group].items():
            read(ROOT / path, expected)
    original_parent = load(PARENT, read(PARENT), "dtype_property_complete_native_parent")
    original, original_proof = original_parent.compose()
    need(original == read(ROOT / contract["parent"]["path"])
         and identity(original) == {key: contract["parent"][key] for key in ("bytes", "sha256")}
         and original_proof["status"] == "PASS_COMPLETE_DTYPE_NATIVE_DOMAIN_SOURCE_ONLY"
         and original_proof["current_functions"] == 18
         and original_proof["exports"] == contract["original_exports"]
         and original_proof["HIA_compiled"] is False and original_proof["HIA_executed"] is False,
         "complete original source constructor and its original source-only proof")
    for path, expected in original_proof["inputs"].items():
        read(path, expected)

    scalar = load(ORIGINAL_SCALAR, read(ORIGINAL_SCALAR), "dtype_property_original_scalar_census")
    old_prefix = contract["original_complete_export_prefix"].encode("ascii")
    prefix = contract["new_complete_export_prefix"].encode("ascii")
    extra = read(HERE / "properties.hepta")
    current = read(HERE / "exports.hepta")
    old_bodies = scalar.functions(original, old_prefix)
    added_bodies = scalar.functions(extra, b"")
    bodies = scalar.functions(current, prefix)
    need(list(old_bodies) == contract["unchanged_original_functions"] and len(old_bodies) == 18
         and list(added_bodies) == contract["added_functions"] and len(added_bodies) == 7
         and set(old_bodies).isdisjoint(added_bodies)
         and list(bodies) == [*old_bodies, *added_bodies]
         and all(bodies[name] == body for name, body in old_bodies.items()),
         "all eighteen original whole bodies plus exactly seven appended scalar bodies")
    need(current == prefix + original[len(old_prefix):] + extra,
         "no omitted, altered, shadowed or unparsed original source bytes")
    whole = contract["whole_original_source_inverse"]
    need(whole["complete_original_text"].encode("ascii") == original
         and identity(original) == {key: whole["original"][key] for key in ("bytes", "sha256")}
         and identity(current) == {key: whole["current"][key] for key in ("bytes", "sha256")}
         and inverse(original, whole["edits"]) == current,
         "whole original forward construction, positional inverse and global inverse")
    need({name: identity(body) for name, body in bodies.items()} == contract["functions"],
         "every complete original and added function identity")
    signatures, original_facts = scalar.native_facts(bodies)
    need(original_facts == contract["static_hia"] and original_facts["functions"] == 25,
         "complete original scalar source census and unchanged compiler bounds")
    need(list(contract["exports"]) == [*contract["original_exports"], "heptatorch_dtype_property"]
         and len(contract["exports"]) == 8
         and all(len(signatures[name]) == arity
                 and all(kind == b"u64" for _, kind in signatures[name])
                 for name, arity in contract["exports"].items()),
         "all seven original ABIs and the one additive three-u64 property ABI")
    header = read(HERE / "heptatorch_dtype_properties.h").decode("ascii")
    need(re.findall(r"uint64_t (heptatorch_dtype_property)\(([^)]*)\);", header) ==
         [("heptatorch_dtype_property", "uint64_t operation, uint64_t dtype, uint64_t index")]
         and '#include "../dtype_native_domain_v1/heptatorch_dtype_native.h"' in header,
         "exact new C ABI declaration and complete original header chain")
    linker = json.loads(read(ROOT / "tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json"))
    need(linker["runtime_contract"]["exports_min"] <= 8 <= linker["runtime_contract"]["exports_max"] == 32,
         "all eight exports fit the unchanged bounded shared-linker source contract")

    proof_path = HERE / "proof.py"
    proof_raw = read(proof_path, PROOF)
    model = load(proof_path, proof_raw, "dtype_property_whole_pure_integer_source_model")
    model_proof = model.prove(current, contract["numerical_table"], contract["added_functions"])
    need(model_proof == contract["control_flow_proof"]["source_model"],
         "all source table values, every new branch, all abbreviation bytes and checked shifts")
    controls = model.controls(current, contract["numerical_table"], contract["added_functions"])
    for path in (Path(__file__), proof_path):
        raw = read(path)
        tree = ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every complete source predicate includes its reason")
    for path, expected in list(inputs.items()):
        read(path, expected)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source constructor imports no Torch")
    return current, dict(schema="heptatorch.dtype-properties.source-proof.v1",
        status="PASS_COMPLETE_DTYPE_PROPERTY_SOURCE_AND_INVERSES_ONLY",
        source=identity(current), current_functions=25, unchanged_original_functions=18,
        added_functions=7, exports=contract["exports"],
        complete_original_source_proof=original_proof, whole_original_source_inverse=whole,
        complete_original_scalar_source_census=original_facts,
        complete_pure_source_model=model_proof, source_model_controls=controls,
        original_scalar_helpers_and_ABIs_byte_identical=True,
        all_source_inputs=inputs, inputs=inputs, HIA_compiled=False, HIA_executed=False,
        actual_Torch_reference_executed=False, property_ABI_runtime_qualified=False,
        Python_dtype_object_implemented=False, production_registry_changed=False,
        public_acceptance_promoted=False, public_qualification="HOLD")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized source-only CPython3.12")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source, proof = compose()
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh canonical source output")
        output.mkdir(parents=True)
        raw = (canonical(proof) + "\n").encode("ascii")
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_bytes(raw)
        need((output / "aggregate.hepta").read_bytes() == source
             and (output / "source-admission.json").read_bytes() == raw,
             "both entire produced source artifacts read back exactly")
    print(canonical(proof), flush=True)


if __name__ == "__main__":
    main()
