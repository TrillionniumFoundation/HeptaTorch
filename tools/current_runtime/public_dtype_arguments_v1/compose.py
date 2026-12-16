#!/usr/bin/env python3
"""Compose the complete original47-domain scalar rules with a native argument binder.

This file checks sources only. It does not generate machine code, evaluate type
rules, load a shared library, execute Torch, or implement CPython object access.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT_SHA = "38948614360d8f723a8eadbf0de6f6313b6df11a19d997b00e3b9506b149f86d"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def functions(raw, prefix):
    need(type(raw) is bytes and raw.startswith(prefix), "whole native program header")
    pattern = rb"(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
    matches = list(re.finditer(pattern, raw))
    bodies = {match[1].decode(): match[0] for match in matches}
    need(len(matches) == len(bodies) and raw == prefix + b"".join(bodies.values()),
         "every whole original/current native function without unparsed bytes or shadowing")
    return bodies


def native_facts(bodies):
    signatures, facts = {}, dict(functions=len(bodies), blocks=0, instructions=0,
        calls=0, edges=0, max_parameters=0, max_ssa=0, max_blocks=0)
    def parameters(raw):
        if not raw:
            return []
        parts = raw.split(b",")
        need(all(re.fullmatch(rb"[A-Za-z_][A-Za-z0-9_]*:(?:u64|bool)", part) for part in parts),
             "only explicit pure scalar argument types")
        return [(part.split(b":")[0], part.split(b":")[1]) for part in parts]
    for name, body in bodies.items():
        declaration = re.match(
            rb"fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\(([^)]*)\)\n",
            body)
        need(declaration is not None and declaration[1].decode() == name,
             "whole pure scalar declaration bounded by its real argument-list terminator")
        signatures[name] = parameters(declaration[2])
    for name, body in bodies.items():
        declaration = re.match(rb"fn [^(]*\(([^)]*)\)[^\n]*entry\(([^)]*)\)\n", body)
        block_matches = list(re.finditer(rb"(?m)^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n", body))
        blocks = {match[1]: parameters(match[2]) for match in block_matches}
        need(len(blocks) == len(block_matches) and declaration[2] in blocks
             and blocks[declaration[2]] == signatures[name], "all exact block/entry signatures")
        assigned = set()
        for block in block_matches:
            for value, kind in blocks[block[1]]:
                need(value not in assigned, "unique complete SSA parameter")
                assigned.add(value)
        results = list(re.finditer(rb"(?m)^  ([A-Za-z_][A-Za-z0-9_]*):(u64|bool) = ", body))
        for result in results:
            need(result[1] not in assigned, "unique complete SSA instruction result")
            assigned.add(result[1])
        for arguments, attributes in re.findall(rb" = call\(([^)]*)\) (\{[^\n]+\})", body):
            target = json.loads(attributes)["function"]
            actual = [] if not arguments else arguments.split(b",")
            need(target in signatures and len(actual) == len(signatures[target]),
                 "all complete native direct calls have exact target arity")
            facts["calls"] += 1
        need(not re.search(rb"(?m)^  _ = |buffer\.|alloc\(|free\(|import\(", body),
             "no buffer access, allocation, external import, or mutable Owner")
        facts["blocks"] += len(blocks)
        facts["instructions"] += len(results)
        facts["edges"] += 2*len(re.findall(rb"(?m)^  branch ", body)) + len(re.findall(rb"(?m)^  jump ", body))
        facts["max_parameters"] = max(facts["max_parameters"], *(len(row) for row in blocks.values()))
        facts["max_ssa"] = max(facts["max_ssa"], len(assigned)-1)
        facts["max_blocks"] = max(facts["max_blocks"], len(blocks))
    need(facts["max_parameters"] <= 16 and facts["max_ssa"] <= 2047 and facts["max_blocks"] <= 256,
         "actual stock compiler scalar parameter/SSA/block bounds")
    return signatures, facts


def compose():
    inputs = {}
    def read(path, expected=None):
        path = Path(path)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or fact == expected, "complete exact source: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "whole repeated source unchanged")
        inputs[str(path)] = fact
        return raw
    read(Path(__file__))
    contract_raw = read(HERE / "source-contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA, "whole frozen native argument contract")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.public-dtype.native-arguments.source.v1",
         "exact native argument source contract")
    parents = {path: read(ROOT / path, expected) for path, expected in contract["parent_sources"].items()}
    current = {path: read(HERE / path, expected) for path, expected in contract["new_sources"].items()}
    old_kernels = parents["tools/current_runtime/public_dtype_rules_v1/kernels.hepta"]
    old_exports = parents["tools/current_runtime/public_dtype_rules_v1/exports.hepta"]
    old_prefix = contract["original_complete_export_prefix"].encode()
    prefix = contract["new_complete_export_prefix"].encode()
    arguments, final = current["arguments.hepta"], current["exports.hepta"]
    need(old_exports == old_prefix + old_kernels and final == prefix + old_kernels + arguments,
         "entire original exports and whole additional argument source form the candidate")
    original = functions(old_exports, old_prefix)
    added = functions(arguments, b"")
    whole = functions(final, prefix)
    need(list(original) == contract["unchanged_original_functions"] and len(original) == 12
         and list(added) == contract["added_functions"] and len(added) == 4
         and set(original).isdisjoint(added) and list(whole) == [*original, *added],
         "all12 original functions and exactly4 additive native functions")
    need(all(whole[name] == body for name, body in original.items()),
         "every complete original scalar type rule is byte-identical")
    inverse = old_prefix + final[len(prefix):len(final)-len(arguments)]
    need(inverse == old_exports and inverse[len(old_prefix):] == old_kernels,
         "complete original source recovered with the entire additional tail removed")
    need({name: identity(body) for name, body in whole.items()} == contract["functions"],
         "all16 complete function identities")
    signatures, facts = native_facts(whole)
    need(facts == contract["static_hia"], "complete native instruction/block/call population")
    exports = contract["exports"]
    need(list(exports) == ["heptatorch_can_cast", "heptatorch_promote_types",
             "heptatorch_dtype_bind", "heptatorch_dtype_keyword", "heptatorch_dtype_finish"]
         and all(len(signatures[name]) == count
                 and all(kind == b"u64" for _, kind in signatures[name])
                 for name, count in exports.items()),
         "five complete real scalar exports including the seventh SysV bind argument")
    header = current["heptatorch_dtype_arguments.h"].decode()
    declarations = {name: len(parameters.split(",")) for name, parameters in
        re.findall(r"uint64_t (heptatorch_dtype_[a-z]+)\(([^)]*)\);", header)}
    need(declarations == {name: exports[name] for name in exports if name.startswith("heptatorch_dtype_")}
         and '#include "heptatorch_dtype.h"' in header,
         "whole added C/C++ ABI declarations retain the complete parent header")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete input remains unchanged")
    return final, dict(schema="heptatorch.public-dtype.native-arguments.source-proof.v1",
        status="PASS_COMPLETE_NATIVE_DTYPE_ARGUMENT_SOURCE_ONLY", source=identity(final),
        complete_original_exports=identity(old_exports), complete_original_kernels=identity(old_kernels),
        complete_original_inverse=True, unchanged_original_functions=12, added_functions=4,
        current_functions=16, actual_exports=exports, static_hia=facts, inputs=inputs,
        original_private_Tensor_guards_unchanged=True, original_public47_rules_unchanged=True,
        native_compiler_executed=False, actual_SysV_calls_executed=False,
        shared_library_executed=False, Python_thin_bridge_qualified=False,
        CPython_C_extension_implemented=False, general_dynamic_linker_implemented=False,
        public_API_total_qualified=False, production_registry_changed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized whole-source composition")
    source, proof = compose()
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh canonical source-only output")
        output.mkdir(parents=True)
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_text(canonical(proof) + "\n")
    print(canonical(proof), flush=True)


if __name__ == "__main__":
    main()
