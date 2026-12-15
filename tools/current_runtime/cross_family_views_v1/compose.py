#!/usr/bin/env python3
"""Compose explicit-provenance canonical mixed view chains over exact2191.

The original image and all original bodies are retained through a complete
byte inverse.  This source admission is not a native or numerical result.
"""
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRACT = HERE.parent / "cross_family_contract_v1"
PARENT_SHA256 = "e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
PARENT_BYTES = 6837493
PARENT_FUNCTIONS = 2191
CONTRACT_SHA256 = "6464461170fb30d44a05114ca76bae313e3669ac12c9c6e4df1cfce8ef1e767c"
CHECKER_SHA256 = "3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
FROZEN_CORE = ["entry", "tb221_chain_leaf", "tb221_backward", "tb221_create",
               "tb221_vjp_admit", "tb221_vjp_tensor", "tb221_graph_node_release_ordered",
               "tb220_grad_valid", "tb220_grad_layout", "tb220_bound_base_valid",
               "tb220_clear_grad", "tb220_get_grad", "tb_ieee_accumulation_pass",
               "typed_autograd217_accumulate", "tad218_backward", "tad218_create_view",
               "graph_collect_since", "gradient_gc_enqueue", "node_release",
               "node_retain", "finish_command"]


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        need(hashlib.sha256(raw).hexdigest() == expected, "whole frozen helper " + name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole producer unchanged while loading")
    return module, raw


def compose(parent):
    checker, checker_raw = load(CONTRACT / "compose.py", "cross_contract_checker", CHECKER_SHA256)
    emitter, emitter_raw = load(HERE / "emit.py", "cross_views_emitter")
    parent = Path(parent).resolve(strict=True)
    raw = checker.read(parent)
    need(pin(raw) == {"bytes": PARENT_BYTES, "sha256": PARENT_SHA256}, "whole exact2191 parent")
    before = checker.functions(raw)
    need(len(before) == PARENT_FUNCTIONS and not any(n.startswith(emitter.PREFIX) for n in before),
         "complete unique fresh namespace")
    contract = checker.read(CONTRACT / "kernels.hepta")
    need(len(contract) == 9130 and hashlib.sha256(contract).hexdigest() == CONTRACT_SHA256,
         "five complete frozen contract functions")
    replaced_text, added_text = emitter.generate({n: b.decode() for n, b in before.items()})
    replacements = {n: b.encode() for n, b in replaced_text.items()}
    additions = [b.encode() for b in added_text]
    need(set(replacements) == set(emitter.COMMON_GATEWAYS) | {"command", "state_header", "ua_frame_family"},
         "exact declared shared modifications")
    need(len(replacements) == 20 and all(n in before for n in replacements), "all20 complete prior functions")
    rewritten = raw
    for name, new in replacements.items():
        old = before[name]
        need(rewritten.count(old) == 1, "one complete parent body")
        need(checker.functions(new).keys() == {name}, "same complete replacement function")
        rewritten = rewritten.replace(old, new, 1)
    suffix = contract + b"".join(additions)
    after_raw = rewritten + suffix
    after = checker.functions(after_raw)
    added = checker.functions(suffix)
    need(len(after) == len(before) + len(added) and set(after) == set(before) | set(added),
         "entire candidate function inventory")
    need(all(after[n] == b for n, b in before.items() if n not in replacements),
         "all2171 untouched parent functions byte-identical")
    need(all(after[n] == before[n] for n in FROZEN_CORE), "full original backward/Version/GC/entry core immutable")
    for name in replacements:
        alias = emitter.PREFIX + "previous_" + name
        need(after[alias] == emitter.renamed(before[name].decode(), name, alias).encode(),
             "entire original body preserved as exact renamed alias")
    restored = after_raw[:-len(suffix)]
    for name, new in reversed(list(replacements.items())):
        need(restored.count(new) == 1, "one complete inverse replacement")
        restored = restored.replace(new, before[name], 1)
    need(restored == raw and hashlib.sha256(restored).hexdigest() == PARENT_SHA256,
         "complete parent byte inverse including all nonfunction bytes")
    signatures = {m[1]: ([p[1] for p in checker.parameters(m[2])], m[3])
                  for m in checker.FUNCTION.finditer(after_raw)}
    old_external = {m[1] for m in checker.CALL.finditer(raw)} - set(signatures)
    new_external = {m[1] for m in checker.CALL.finditer(after_raw)} - set(signatures)
    need(old_external == new_external, "no new undeclared native dependency")
    for name in set(replacements) | set(added):
        checker.check_ssa(name, after[name], signatures)
    own_sources = {"compose.py": pin(checker.read(HERE / "compose.py")), "emit.py": pin(emitter_raw),
                   "contract/compose.py": pin(checker_raw), "contract/kernels.hepta": pin(contract)}
    report = {
        "schema": "heptatorch.cross217220.mixed-view-source.v1",
        "status": "PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",
        "parent": {"path": str(parent), **pin(raw), "functions": len(before)},
        "candidate": {**pin(after_raw), "functions": len(after)},
        "producer_sources": own_sources,
        "parent_functions": {n: pin(b) for n, b in before.items()},
        "changed_functions": {n: {"before": pin(before[n]), "after": pin(after[n]),
            "exact_original_alias": emitter.PREFIX + "previous_" + n} for n in replacements},
        "new_functions": {n: pin(b) for n, b in added.items()},
        "whole_parent_byte_inverse": True, "all2171_other_parent_bodies_unchanged": True,
        "complete20_original_aliases_preserved": True, "typed_SSA_all_new_and_changed": True,
        "opcode": emitter.OPCODE, "owner_mode": emitter.MODE,
        "metadata": {"bytes": 64, "schema": 1, "creator217_magic": str(emitter.MAGIC_217),
                     "creator220_magic": str(emitter.MAGIC_220),
                     "fields": ["magic", "schema", "self", "selfUID", "parent", "parentUID", "depth", "leaf"]},
        "stable_gradient_intersection_only_at_command_boundaries": True,
        "GC_queue_and_two_phase_reference_updates_unchanged": True,
        "legacy217_and220_session_guard_retained": True,
        "native_compiler_executed": False, "native_runtime_executed": False,
        "cross_family_graph_qualified": False,
        "scope": "Opt-in2300 canonical positive contiguous rank5-64 Half/BF16 view chains, count2..262144, depth1..8, retain_graph=True; explicit217/220 constructor provenance and shared-leaf binding. No legacy217 multi-parent Add/scratch execution or arbitrary mixed graph claim.",
    }
    need(checker.read(parent) == raw and checker.read(CONTRACT / "kernels.hepta") == contract
         and checker.read(CONTRACT / "compose.py") == checker_raw and checker.read(HERE / "emit.py") == emitter_raw,
         "complete source inputs unchanged through composition")
    return after_raw, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "aggregate.hepta").open("xb") as stream:
        stream.write(raw)
    with (args.output / "source-admission.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "candidate", "whole_parent_byte_inverse",
          "native_compiler_executed", "cross_family_graph_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
