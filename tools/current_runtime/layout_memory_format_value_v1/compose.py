#!/usr/bin/env python3
"""Construct37 pure scalar HIA functions while preserving all30 dtype-object bodies."""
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
PARENT = ROOT / "tools/current_runtime/public_dtype_object_v1/compose.py"
ORIGINAL_SCALAR = ROOT / "tools/current_runtime/public_dtype_arguments_v1/compose.py"
ORIGINAL_MODEL = ROOT / "tools/current_runtime/dtype_properties_v1/proof.py"
CONTRACT_SHA = "ca6577b1828f0107917f22a78b27d0e9cd997899afdda4399df186cf25c99dd0"


def need(ok, reason):
    if not ok:
        raise ValueError("layout/memory-format source: " + reason)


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


def inverse(original, edits, expected_positions):
    current, positions = original, []
    for edit in edits:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(edit["count"] == 1 and before and after and before != after
             and current.count(before) == 1, "one exact complete source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    need(positions == expected_positions, "every actual whole-source forward position")
    positioned = global_inverse = current
    for edit, at in reversed(list(zip(edits, positions))):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(positioned[at:at+len(after)] == after and global_inverse.count(after) == 1,
             "both position and whole-global reverse multiplicities")
        positioned = positioned[:at] + before + positioned[at+len(after):]
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "all original dtype-object bytes recovered")
    return current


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
    need(identity(raw_contract)["sha256"] == CONTRACT_SHA, "complete new value source contract")
    contract = json.loads(raw_contract)
    need(contract["schema"] == "heptatorch.layout-memory-format-value.source.v1"
         and contract["parent"]["functions"] == 30 and contract["parent"]["exports"] == 9,
         "whole30-function nine-export original dtype-object parent")
    for group in ("parent_sources", "new_sources"):
        for path, fact in contract[group].items():
            read(ROOT / path, fact)
    parent = load(PARENT, read(PARENT), "layout_memory_complete_dtype_object_parent")
    original, original_proof = parent.compose()
    need(original == read(ROOT / contract["parent"]["path"])
         and identity(original) == {key: contract["parent"][key] for key in ("bytes", "sha256")}
         and original_proof["schema"] == "heptatorch.public-dtype-object.source-proof.v1"
         and original_proof["status"] == "PASS_COMPLETE_DTYPE_OBJECT_METADATA_SOURCE_ONLY"
         and original_proof["current_functions"] == 30
         and original_proof["exports"] == contract["original_exports"]
         and original_proof["HIA_compiled"] is False and original_proof["HIA_executed"] is False,
         "complete original constructor and full unchanged source-model/control obligations")
    for path, fact in original_proof["inputs"].items():
        read(path, fact)
    scalar = load(ORIGINAL_SCALAR, read(ORIGINAL_SCALAR), "layout_memory_original_scalar_census")
    old_prefix = contract["original_complete_export_prefix"].encode("ascii")
    prefix = contract["new_complete_export_prefix"].encode("ascii")
    extra, current = read(HERE / "metadata.hepta"), read(HERE / "exports.hepta")
    old_bodies = scalar.functions(original, old_prefix)
    added_bodies = scalar.functions(extra, b"")
    bodies = scalar.functions(current, prefix)
    need(list(old_bodies) == contract["unchanged_original_functions"] and len(old_bodies) == 30
         and list(added_bodies) == contract["added_functions"] and len(added_bodies) == 7
         and set(old_bodies).isdisjoint(added_bodies)
         and list(bodies) == [*old_bodies, *added_bodies]
         and all(bodies[name] == body for name, body in old_bodies.items()),
         "all30 complete original bodies byte-identical, seven additive pure scalar bodies")
    need(current == prefix + original[len(old_prefix):] + extra,
         "every original/current function byte with no hidden or unparsed source")
    whole = contract["whole_original_source_inverse"]
    need(whole["complete_original_text"].encode("ascii") == original
         and identity(original) == whole["original"] and identity(current) == whole["current"]
         and len(whole["edits"]) == 2
         and inverse(original, whole["edits"], whole["positions"]) == current,
         "complete forward plus position/global original-source inverses")
    need({name: identity(body) for name, body in bodies.items()} == contract["functions"],
         "each of37 complete native function identities")
    signatures, native_facts = scalar.native_facts(bodies)
    need(native_facts == contract["static_hia"] and native_facts["functions"] == 37,
         "actual complete source census and all original compiler limits")
    need(list(contract["exports"]) == [*contract["original_exports"],
             "heptatorch_layout_value", "heptatorch_memory_format_value"]
         and len(contract["exports"]) == 11
         and all(len(signatures[name]) == arity
                 and all(kind == b"u64" for _, kind in signatures[name])
                 for name, arity in contract["exports"].items()),
         "all nine original ABIs and two exact three-u64 scalar exports")
    linker = json.loads(read(ROOT / "tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json"))
    need(linker["runtime_contract"]["exports_min"] <= 11 <= linker["runtime_contract"]["exports_max"] == 32,
         "eleven exports fit the unchanged HIA shared-linker domain")
    header = read(HERE / "heptatorch_layout_memory_format_value.h").decode("ascii")
    declarations = re.findall(r"uint64_t (heptatorch_\w+)\(([^)]*)\);", header)
    need(declarations == [(name, "uint64_t operation, uint64_t value, uint64_t index")
                          for name in ("heptatorch_layout_value", "heptatorch_memory_format_value")]
         and '#include "../public_dtype_object_v1/heptatorch_dtype_object.h"' in header,
         "two new exact declarations and the full original nine-export header chain")

    spec_path, proof_path = HERE / "spec.py", HERE / "proof.py"
    spec = load(spec_path, read(spec_path), "layout_memory_whole_upstream_specification")
    packet = json.loads(read(HERE / "upstream-source.json"))
    derived = spec.derive(packet)
    need(canonical(derived) == canonical(contract["derived_upstream_spec"]),
         "whole-source enum order, separate registration order, aliases and two reducer routes")
    old_model = load(ORIGINAL_MODEL, read(ORIGINAL_MODEL), "layout_memory_original_scalar_model")
    proof = load(proof_path, read(proof_path), "layout_memory_complete_source_model")
    model = proof.prove(current, derived["rows"], old_model)
    need(canonical(model) == canonical(contract["control_flow_proof"]["source_model"]),
         "all48 lengths,463 bytes,36 scalar leaves,27132 controls and exact uint64 guard regions")
    controls = proof.controls(current, derived["rows"], old_model)
    need(canonical(controls) == canonical(contract["control_flow_proof"]["source_mutation_results"]),
         "all17 complete source mutations reject at exact independent semantic witnesses")
    need(contract["runtime_contract"]["namespace_bindings"] == len(derived["namespace_bindings"]) == 13
         and contract["runtime_contract"]["canonical_values"] == 12
         and contract["runtime_contract"]["maximum_lengths"] == dict(
             primary=17, alias=24, enum_stream=14, repr=23),
         "all12 values,13 bindings and untruncated long legacy name")
    for path in (Path(__file__), spec_path, proof_path):
        raw = read(path)
        tree = ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every complete predicate carries a reason")
    for path, fact in list(inputs.items()):
        read(path, fact)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source construction imports no Torch")
    return current, dict(schema="heptatorch.layout-memory-format-value.source-proof.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_VALUE_SOURCE_ONLY",
        source=identity(current), parent_functions=30, current_functions=37,
        unchanged_original_functions=30, added_functions=7, exports=contract["exports"],
        inputs=inputs, complete_original_dtype_object_proof=original_proof,
        whole_original_source_inverse=whole, complete_original_scalar_census=native_facts,
        complete_upstream_specification=derived, complete_source_model=model,
        source_controls=controls, complete_source_contract=identity(raw_contract),
        all30_parent_bodies_and9_export_ABIs_byte_identical=True,
        source_enum_values=12, source_namespace_bindings=13,
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False,
        CPython_object_transport_executed=False, metadata_ABI_qualified=False,
        public_API_qualified=False, copy_pickle_qualified=False,
        tensor_layout_support_changed=False, production_registry_changed=False,
        public_acceptance_promoted=False, numerical_qualification_transferred=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized complete source-only CPython3.12")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source, report = compose()
    destination = None
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh whole source output")
        output.mkdir(parents=True)
        raw = (canonical(report) + "\n").encode("ascii")
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_bytes(raw)
        need((output / "aggregate.hepta").read_bytes() == source
             and (output / "source-admission.json").read_bytes() == raw,
             "whole aggregate and full recursive source admission read back")
        destination = str(output)
    print(canonical(dict(schema=report["schema"], status=report["status"],
        source=report["source"], current_functions=report["current_functions"],
        parent_functions=report["parent_functions"], exports=report["exports"],
        complete_input_count=len(report["inputs"]), source_model=report["complete_source_model"],
        source_control_count=len(report["source_controls"]),
        full_source_admission_directory=destination,
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False)), flush=True)


if __name__ == "__main__":
    main()
