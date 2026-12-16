#!/usr/bin/env python3
"""Construct the additive dtype-object metadata program from complete frozen sources."""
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
PARENT = ROOT / "tools/current_runtime/dtype_properties_v1/compose.py"
ORIGINAL_SCALAR = ROOT / "tools/current_runtime/public_dtype_arguments_v1/compose.py"
ORIGINAL_MODEL = ROOT / "tools/current_runtime/dtype_properties_v1/proof.py"
CONTRACT_SHA = "6c1384af363c2598073d86dc2e78672e994c4869ef3040387ba2274066cb32e7"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "whole source unchanged while definitions load")
    return value


def inverse(original, edits):
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode("ascii"), edit["after"].encode("ascii"), edit["count"]
        need(count == 1 and before and after and before != after and current.count(before) == 1,
             "one complete literal metadata source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    positioned = global_inverse = current
    for edit, at in reversed(list(zip(edits, positions))):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(positioned[at:at+len(after)] == after and global_inverse.count(after) == 1,
             "whole recorded-position and global inverse multiplicities")
        positioned = positioned[:at] + before + positioned[at+len(after):]
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "entire original property program recovered")
    return current


def upstream_rows(contract):
    original = contract["upstream"]
    need(original["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and original["wheel_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "separate fixed source and official-wheel commits")
    texts = original["whole_source_texts"]
    need(len(texts) == len(original["whole_equal_files"]) == 6,
         "six complete original public-object and naming sources")
    for fact in original["whole_equal_files"]:
        need(fact["whole_equal"] is True and
             identity(texts[fact["path"]].encode("ascii")) ==
             {key: fact[key] for key in ("bytes", "sha256")},
             "every complete fixed upstream source byte")
    macro, naming = original["complete_enum_macro"], original["complete_name_function"]
    need(texts["torch/headeronly/core/ScalarType.h"].count(macro) == 1
         and texts["c10/core/ScalarType.cpp"].count(naming) == 1,
         "the complete macro and naming function occur in their whole pinned originals")
    enums = re.findall(r"^\s+_\((.+),\s*(\w+)\)\s*/\*\s*(\d+)\s*\*/", macro, flags=re.M)
    pairs = re.findall(r'case c10::ScalarType::(\w+):[\s\S]*?return \{"([^"]*)", "([^"]*)"\};',
                       naming)
    need(len(enums) == len(pairs) == len({row[0] for row in pairs}) == 47,
         "every original ScalarType and complete getDtypeNames branch")
    named = {name: (primary, alias) for name, primary, alias in pairs}
    rows = [dict(id=int(number), enum_name=name, cpp_type=cpp_type,
                 primary=named[name][0], alias=named[name][1])
            for cpp_type, name, number in enums]
    need(rows == contract["public_types"] and [row["id"] for row in rows] == list(range(47)),
         "complete source-defined enum/name/alias table without an inferred dtype")
    bindings = [dict(name=name, dtype=row["id"], kind=kind) for row in rows
                for name, kind in ((row["primary"], "primary"), (row["alias"], "alias")) if name]
    need(bindings == contract["namespace_bindings"] and len(bindings) == 57
         and len({row["name"] for row in bindings}) == 57,
         "all57 primary/alias spellings map to one of47 canonical IDs")
    return rows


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
             "whole source remains unchanged during read: " + str(path))
        need(expected is None or fact == expected, "whole fixed source identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "repeated whole source identity")
        inputs[str(path)] = fact
        return raw

    read(Path(__file__))
    raw_contract = read(HERE / "source-contract.json")
    need(identity(raw_contract)["sha256"] == CONTRACT_SHA, "complete dtype-object source contract")
    contract = json.loads(raw_contract)
    need(contract["schema"] == "heptatorch.public-dtype-object.source.v1"
         and contract["parent"]["functions"] == 25 and contract["parent"]["exports"] == 8,
         "complete original25-function eight-export parent")
    for group in ("parent_sources", "new_sources"):
        for path, expected in contract[group].items():
            read(ROOT / path, expected)
    parent = load(PARENT, read(PARENT), "dtype_object_complete_property_parent")
    original, original_proof = parent.compose()
    need(original == read(ROOT / contract["parent"]["path"])
         and identity(original) == {key: contract["parent"][key] for key in ("bytes", "sha256")}
         and original_proof["status"] == "PASS_COMPLETE_DTYPE_PROPERTY_SOURCE_AND_INVERSES_ONLY"
         and original_proof["current_functions"] == 25
         and original_proof["exports"] == contract["original_exports"]
         and original_proof["HIA_compiled"] is False and original_proof["HIA_executed"] is False,
         "whole original property constructor, unchanged semantics and complete source-only proof")
    for path, fact in original_proof["inputs"].items():
        read(path, fact)
    scalar = load(ORIGINAL_SCALAR, read(ORIGINAL_SCALAR), "dtype_object_original_scalar_census")
    old_prefix = contract["original_complete_export_prefix"].encode("ascii")
    prefix = contract["new_complete_export_prefix"].encode("ascii")
    extra, current = read(HERE / "metadata.hepta"), read(HERE / "exports.hepta")
    old_bodies, added_bodies = scalar.functions(original, old_prefix), scalar.functions(extra, b"")
    bodies = scalar.functions(current, prefix)
    need(list(old_bodies) == contract["unchanged_original_functions"] and len(old_bodies) == 25
         and list(added_bodies) == contract["added_functions"] and len(added_bodies) == 5
         and set(old_bodies).isdisjoint(added_bodies)
         and list(bodies) == [*old_bodies, *added_bodies]
         and all(bodies[name] == body for name, body in old_bodies.items()),
         "all25 complete parent bodies unchanged and five additive metadata bodies")
    need(current == prefix + original[len(old_prefix):] + extra,
         "every original/current native byte with no hidden or unparsed source")
    whole = contract["whole_original_source_inverse"]
    need(whole["complete_original_text"].encode("ascii") == original
         and identity(original) == whole["original"] and identity(current) == whole["current"]
         and inverse(original, whole["edits"]) == current,
         "complete forward construction and both whole-text inverses")
    need({name: identity(body) for name, body in bodies.items()} == contract["functions"],
         "every protected and added full function identity")
    signatures, native_facts = scalar.native_facts(bodies)
    need(native_facts == contract["static_hia"] and native_facts["functions"] == 30,
         "whole original source census and unchanged real compiler bounds")
    need(list(contract["exports"]) == [*contract["original_exports"], "heptatorch_dtype_object"]
         and len(contract["exports"]) == 9
         and all(len(signatures[name]) == arity
                 and all(kind == b"u64" for _, kind in signatures[name])
                 for name, arity in contract["exports"].items()),
         "all eight original complete ABIs plus one ordinary three-u64 metadata ABI")
    linker = json.loads(read(ROOT / "tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json"))
    need(linker["runtime_contract"]["exports_min"] <= 9 <= linker["runtime_contract"]["exports_max"] == 32,
         "all nine exports fit the unchanged bounded HIA shared linker")
    header = read(HERE / "heptatorch_dtype_object.h").decode("ascii")
    need(re.findall(r"uint64_t (heptatorch_dtype_object)\(([^)]*)\);", header) ==
         [("heptatorch_dtype_object", "uint64_t operation, uint64_t dtype, uint64_t index")]
         and '#include "../dtype_properties_v1/heptatorch_dtype_properties.h"' in header,
         "complete original header chain and exact metadata declaration")
    rows = upstream_rows(contract)
    old_model = load(ORIGINAL_MODEL, read(ORIGINAL_MODEL), "dtype_object_original_scalar_model")
    proof_path = HERE / "proof.py"
    proof = load(proof_path, read(proof_path), "dtype_object_complete_source_model")
    model = proof.prove(current, rows, old_model)
    need(model == contract["control_flow_proof"]["source_model"],
         "all141 lengths,696 bytes,15950 source controls and every new branch")
    controls = proof.controls(current, rows, old_model)
    for path in (Path(__file__), proof_path):
        raw = read(path)
        tree = ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every full source predicate carries a reason")
    for path, fact in list(inputs.items()):
        read(path, fact)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source construction imports no Torch")
    return current, dict(schema="heptatorch.public-dtype-object.source-proof.v1",
        status="PASS_COMPLETE_DTYPE_OBJECT_METADATA_SOURCE_ONLY",
        source=identity(current), current_functions=30, unchanged_original_functions=25,
        added_functions=5, exports=contract["exports"], inputs=inputs,
        complete_original_property_proof=original_proof,
        whole_original_source_inverse=whole, complete_original_scalar_census=native_facts,
        complete_source_model=model, source_controls=controls,
        public_types=47, canonical_namespace_bindings=57, complete_upstream_source_rows=rows,
        original_eight_ABIs_and25_bodies_byte_identical=True,
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False,
        CPython_object_transport_executed=False, metadata_ABI_qualified=False,
        public_API_qualified=False, production_registry_changed=False, public_acceptance_promoted=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized complete source-only CPython3.12")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source, report = compose()
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh whole source output")
        output.mkdir(parents=True)
        raw = (canonical(report) + "\n").encode("ascii")
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_bytes(raw)
        need((output / "aggregate.hepta").read_bytes() == source
             and (output / "source-admission.json").read_bytes() == raw,
             "whole aggregate and complete source admission both read back")
    print(canonical(report), flush=True)


if __name__ == "__main__":
    main()
