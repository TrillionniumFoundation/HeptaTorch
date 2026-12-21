#!/usr/bin/env python3
"""Compose the new HIA unit and reapply the complete original source gates."""
import argparse
import collections
import json
import re
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "dcff7e28654b1005d2cda1c123bc49b717063b7e09e3140ad838c032698383c0":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def compose(spec, output, inputs):
    parent_pin = spec["state_copy_parent"]["contract"]
    parent_spec = C.decode(inputs.bind(C.relative(C.ROOT, parent_pin["path"]), parent_pin))
    C.need(parent_spec["candidate_source"] == spec["state_copy_parent"]["candidate_source"]
           and parent_spec["candidate_unit"] == spec["state_copy_parent"]["candidate_unit"]
           and parent_spec["kernels"] == spec["kernels"]
           and parent_spec["router"] == spec["router"]
           and parent_spec["packing_limits"] == spec["packing_limits"]
           and parent_spec["original_source_object_stack_limits"] == spec["original_source_object_stack_limits"],
           "whole immutable parent contract and original limits")
    parent_unit_pin = spec["state_copy_parent"]["unit_source"]
    parent_unit = inputs.bind(C.relative(C.ROOT, parent_unit_pin["path"]), parent_unit_pin)
    parent = C.relative(C.ROOT, spec["parent_source_directory"])
    builder_pin = spec["dependencies"]["builder"]
    B = inputs.module(C.relative(C.ROOT, builder_pin["path"]), builder_pin,
                      "state_copy_original_builder")
    plan = C.decode(inputs.bind(parent / "complete-plan.json", spec["parent_plan"]))
    manifest_raw = inputs.bind(parent / "manifest.json", spec["parent_manifest"])
    manifest = C.decode(manifest_raw)
    chunks, position = [], 0
    for ordinal, part in enumerate(spec["parent_source_parts"]):
        C.need(part["ordinal"] == ordinal and part["offset"] == position,
               "complete contiguous original aggregate parts")
        raw = inputs.bind(C.relative(parent, part["path"]), part)
        chunks.append(raw)
        position += len(raw)
    original = b"".join(chunks)
    del chunks
    C.need(C.identity(original) == spec["parent_source"], "whole original aggregate identity")
    original_units = {}
    for row in plan["unit_storage_receipts"]:
        original_units[row["path"]] = inputs.bind(C.relative(parent, row["path"]), row)
    virtual = output / "original-source-readonly-view"
    def bind_original(path, expected=None):
        key = path.relative_to(virtual).as_posix()
        value = original if key == manifest["runtime"]["path"] else original_units[key]
        C.need(expected is None or C.identity(value)["sha256"] == expected,
               "original complete builder virtual binding")
        return value
    unused, units, old_summary = B.check_sources(manifest, virtual, bind_original)
    C.need(len(units) == 64 and old_summary["functions"] == 3908
           and len(plan["unit_storage_receipts"]) == 64, "entire original64 population")
    kernels = inputs.bind(HERE / "kernels.hepta", spec["kernels"])
    router = inputs.bind(HERE / "router.hepta", spec["router"])
    expected_unit = inputs.bind(HERE / "unit60.hepta", spec["candidate_unit"])
    core = B.parse_source(original)
    command = core["definitions"]["command"]
    previous = command.replace(b"fn command(", b"fn state_copy60200_previous_command(", 1)
    C.need(previous.replace(b"fn state_copy60200_previous_command(", b"fn command(", 1)
           == command, "whole previous command inverse")
    new_parsed = B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 authored\n" + kernels)
    C.need(len(new_parsed["definitions"]) == 8
           and not set(new_parsed["definitions"]) & set(core["definitions"])
           and "state_copy60200_previous_command" not in core["definitions"],
           "eight unique new helper bodies and one alias")
    C.need(original.count(command) == 1, "one complete original command body")
    candidate = original.replace(command, router, 1) + kernels + previous
    C.need(C.identity(candidate) == spec["state_copy_parent"]["candidate_source"], "complete immutable parent aggregate")
    C.need(candidate[:-len(kernels + previous)].replace(router, command, 1) == original,
           "whole original aggregate inverse")
    del original
    old_entry, old_raw, old = units[-3]
    C.need(old_entry["name"] == "main_callforward_3908_v1_60"
           and old["definitions"]["command"] == command, "exact changed unit60")
    additions = list(new_parsed["definitions"]) + ["state_copy60200_previous_command"]
    old_exports = ("exports(" + ",".join(old["exports"]) + ")\n").encode("ascii")
    new_exports = ("exports(" + ",".join(old["exports"] + additions) + ")\n").encode("ascii")
    changed = old_raw.replace(command, router, 1).replace(old_exports, new_exports, 1) + kernels + previous
    local = set(old["definitions"]) | set(additions)
    needed = sorted({name.decode("ascii") for name in B.CALL.findall(changed)}
                    - local - set(old["imports"]))
    providers = {}
    for entry, raw, parsed in units:
        for name in parsed["exports"]:
            C.need(name not in providers, "one original complete provider")
            providers[name] = parsed["definitions"][name]
    declarations = []
    for name in needed:
        header = B.HEADER.match(providers[name])
        C.need(header is not None and header[5].startswith(b"entry("), "real provider body header")
        declarations.append(re.sub(rb"entry\([^)]+\)\n$", b"external()\n", header[0]))
    added = b"".join(declarations)
    first = next(iter(old["definitions"].values()))
    C.need(changed.count(first) == 1, "complete first body anchor")
    changed = changed.replace(first, added + first, 1)
    inverse = changed[:-len(kernels + previous)].replace(added, b"", 1)
    inverse = inverse.replace(new_exports, old_exports, 1).replace(router, command, 1)
    C.need(inverse == old_raw and changed == parent_unit, "complete parent unit forward and inverse")
    forward = inputs.module(HERE / "forward.py", spec["local_inputs"]["forward.py"],
                            "state_copy_local_forwarder_transform")
    forwarders = inputs.bind(HERE / "forwarders.hepta", spec["local_inputs"]["forwarders.hepta"])
    base_changed = changed
    changed, unit_forwarding = forward.rewrite_unit(C, B, base_changed, forwarders)
    candidate, aggregate_forwarding = forward.rewrite_aggregate(
        C, B, candidate, base_changed, changed, forwarders)
    C.need(changed == expected_unit and C.identity(candidate) == spec["candidate_source"],
           "complete separate successor unit and aggregate bytes")
    C.write(output / "complete-local-forwarder-unit-derivation.json", unit_forwarding)
    C.write(output / "complete-local-forwarder-aggregate-derivation.json", aggregate_forwarding)
    new_manifest_raw = inputs.bind(HERE / "manifest.json", spec["candidate_manifest"])
    new_manifest = C.decode(new_manifest_raw)
    C.write_bytes(output / "runtime.hepta", candidate)
    C.write_bytes(output / "manifest.json", new_manifest_raw)
    for entry, raw, parsed in units:
        C.write_bytes(C.relative(output, entry["path"]),
                      changed if entry["name"] == old_entry["name"] else raw)
    unused, current_units, summary = B.check_sources(new_manifest, output, inputs.bind)
    C.need(summary["functions"] == summary["complete_core_bodies_matched"] == 3919
           and len(current_units) == 64, "complete candidate3919/64 original source gate")
    composer_pin = spec["dependencies"]["probe_composer"]
    P = inputs.module(C.relative(C.ROOT, composer_pin["path"]), composer_pin,
                      "state_copy_original_probe_composer")
    records = [{"name": entry["name"], "path": entry["path"], "raw": raw, "parsed": parsed}
               for entry, raw, parsed in current_units]
    facts = P.check_global(B, records, C, spec["packing_limits"], 32768)
    C.need(facts["source_call_prediction"]["all_calls"] == 43649
           and facts["source_call_prediction"]["external_calls"] == 32545,
           "complete source call census without raising the strict limit")
    probe = inputs.bind(HERE / "probe.hepta", spec["probe"])
    joint, parsed_joint, ledger = P.compose_sources(B, units[-1][1], probe, C)
    P.check_inverse(joint, ledger, C)
    C.need(C.identity(joint) == spec["owners_probe"], "whole original11-body qualification unit")
    C.write_bytes(output / "qualification/owners_probe.hepta", joint)
    variant = records[:-1] + [{"name": "owners_probe", "path": "qualification/owners_probe.hepta",
                               "raw": joint, "parsed": parsed_joint}]
    variant_facts = P.check_global(B, variant, C, spec["packing_limits"], 32768)
    C.need(variant_facts["source_call_prediction"]["all_calls"] == 43657
           and variant_facts["source_call_prediction"]["external_calls"] == 32552,
           "qualification-only64 still below strict global limit")
    changes = []
    for (_, before, old_parsed), (entry, after, parsed) in zip(units, current_units):
        change = before != after
        changes.append({"name": entry["name"], "before": C.identity(before),
                        "after": C.identity(after), "changed": change})
        if not change:
            C.need(before == after, "complete unchanged source unit")
    C.need(sum(row["changed"] for row in changes) == 1 and changes[-3]["changed"],
           "63 whole units unchanged and only unit60 replaced")
    C.write(output / "complete-source-facts.json", facts)
    C.write(output / "qualification/complete-source-facts.json", variant_facts)
    C.write(output / "qualification/composition.json", ledger)
    result = {"schema": "heptatorch.state-copy60200.source-preflight.v1",
              "status": "PASS_COMPLETE_SOURCE_ONLY", "parent": old_summary,
              "candidate": summary, "complete_unit_before_after": changes,
              "source_calls": facts["source_call_prediction"],
              "qualification_calls": variant_facts["source_call_prediction"],
              "complete_original_aggregate_inverse": True,
              "complete_unit_inverse": True, "original_owners_unchanged": True,
              "complete_local_forwarder_unit_inverse": unit_forwarding["whole_inverse"],
              "complete_local_forwarder_aggregate_inverse": aggregate_forwarding["whole_inverse"],
              "local_forwarding": {"changed_old_bodies": 49, "target_edits": 213,
                                   "external_reduction": 211, "new_real_calls": 2},
              "private_probe_is_separate_preparation": True,
              "native_executed": False, "actual_runtime_qualified": False,
              "full_copy_or_load_state_dict_qualified": False,
              "complete_inputs_after": inputs.recheck()}
    C.write(output / "source.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = C.Inputs()
    spec = C.contract(args.contract_sha256, inputs)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh source output")
    output.mkdir(parents=True)
    try:
        result = compose(spec, output, inputs)
    except BaseException:
        C.write(output / "source-failure.json", {"status": "FAIL_SOURCE",
                "traceback": traceback.format_exc(), "complete_inputs": inputs.rows,
                "native_executed": False})
        raise
    print(json.dumps({"status": result["status"], "functions": 3919,
                      "external_calls": 32545, "native_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
