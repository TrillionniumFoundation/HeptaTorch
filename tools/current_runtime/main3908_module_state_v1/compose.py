#!/usr/bin/env python3
"""Compose Module/state3919, preserving the original complete source and machine-code gates."""
import argparse
import collections
import hashlib
import json
import re
import sys
import traceback
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "745044ba302f6ca8e5666eb851eb5412b3a1e75db1291b2972aece992a90372a":
    raise ValueError("complete Module/state common source")
C = types.ModuleType("module_state_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def report_parts(output, name, raw):
    parts = []
    for start in range(0, len(raw), 750000):
        piece = raw[start:start + 750000]
        path = name + ".parts/" + str(len(parts)).zfill(4) + ".txt"
        C.write_bytes(output / path, piece)
        parts.append(dict(index=len(parts), start=start, end=start + len(piece),
                          path=path, **C.identity(piece)))
    value = dict(whole=C.identity(raw), complete_parts=parts)
    C.write(output / (name + ".parts.json"), value)
    return value


def compose(spec, parent_preparation, output, inputs):
    exp_root = C.relative(C.ROOT, spec["parent_source_directory"])
    B = inputs.module(HERE / "build_portable.py", spec["local_inputs"]["build_portable.py"],
                      "module_state_original_builder")
    X = inputs.module(exp_root / "compose.py", spec["dependencies"]["Exp_composer"],
                      "module_state_original_Exp_composer")
    exp_inputs = X.package()
    for name, raw in exp_inputs.items():
        C.need(inputs.bind(C.relative(exp_root, name), C.identity(raw)) == raw,
               "every complete parent package input participates in final physical recheck")
    plan_raw = inputs.bind(exp_root / "complete-plan.json", spec["parent_plan"])
    old_plan = C.decode(plan_raw)
    parent_report_raw = inputs.bind(parent_preparation / "report.json")
    parent_report = C.decode(parent_report_raw)
    C.need(parent_report["status"] == "PASS_COMPLETE3908_EXP_CPYTHON_SOURCE_AND64_CHECK_ONLY"
           and parent_report["source"] == spec["parent_source"]
           and parent_report["functions"] == 3908 and parent_report["units_planned"] == 64
           and parent_report["source_all_calls"] == 43561
           and parent_report["source_external_calls"] == 32729
           and parent_report["compiler_executed"] is False
           and parent_report["native_executed"] is False
           and parent_report["Torch_executed"] is False
           and parent_report["qualification"] == "HOLD",
           "complete newly reconstructed parent SOURCE report")
    parent = parent_preparation / "partition"
    old_manifest_raw = inputs.bind(parent / "manifest.json", spec["parent_manifest"])
    original, units, old_summary = B.check_sources(C.decode(old_manifest_raw), parent, inputs.bind)
    C.need(C.identity(original) == spec["parent_source"] and old_summary["functions"] == 3908
           and len(units) == 64, "whole original Exp source and all64 original units")
    for (entry, raw, parsed), row in zip(units, old_plan["unit_roster"]):
        C.need(entry["name"] == row["name"] and raw == exp_inputs[row["path"]]
               and C.identity(raw) == row["source"], "whole fixed parent unit")
    kernels = inputs.bind(HERE / "kernels.hepta", spec["kernels"])
    router = inputs.bind(HERE / "router.hepta", spec["router"])
    forwarders = inputs.bind(HERE / "local-forwarders.hepta", spec["forwarders"])
    core = B.parse_source(original)
    before = dict(core["definitions"])
    command = before["command"]
    previous_name = "state_copy60200_previous_command"
    previous = command.replace(b"fn command(", b"fn " + previous_name.encode() + b"(", 1)
    C.need(previous.replace(b"fn " + previous_name.encode() + b"(", b"fn command(", 1) == command,
           "whole original command header rename inverse")
    prefix = b"hia-asm.v1 hepta.hia.program.v8 module_state_added\n"
    added = B.parse_source(prefix + kernels + previous + forwarders)
    C.need(len(added["definitions"]) == 11
           and not set(added["definitions"]) & set(before), "eleven complete new definitions")
    r = B.parse_source(prefix + router)
    C.need(list(r["definitions"]) == ["command"]
           and r["signatures"]["command"] == core["signatures"]["command"],
           "new router preserves complete original public command ABI")
    current = dict(before)
    current["command"] = router
    current.update(added["definitions"])
    old_provider = {}
    all_providers = {}
    for entry, raw, parsed in units:
        for name in parsed["exports"]:
            C.need(name not in all_providers, "unique complete exported original provider")
            all_providers[name] = parsed["signatures"][name]
        if entry["name"] not in ("rng03", "owners"):
            old_provider.update({name:entry["name"] for name in parsed["definitions"]})
    incoming = collections.Counter(callee.decode("ascii")
        for entry, raw, parsed in units for body in parsed["definitions"].values()
        for callee in B.CALL.findall(body))
    moved = spec["moved_complete_unchanged_definitions"]
    C.need(len(moved) == len(set(moved)) == 10
           and all(old_provider[name] == spec["destination_unit"] and incoming[name] == 0
                   for name in moved), "all64 zero incoming plus original exported-root preservation")
    mappings = {"getw":"state_copy60200_getw", "getr":"state_copy60200_getr",
                "putw":"state_copy60200_putw", "reply_error":"state_copy60200_reply_error"}
    for name, target in mappings.items():
        C.need(all_providers[name] == added["signatures"][target],
               "each new typed local forwarder matches the full original provider ABI")
    edits = [dict(name="command", kind="router", before=command.decode("ascii"),
                  after=router.decode("ascii"))]
    names = [name for name in before if old_provider[name] == spec["destination_unit"] and name not in moved]
    names += list(added["definitions"])
    sites = 0
    for name in names:
        if name in mappings.values():
            continue
        old = current[name]
        local_sites = []
        def replace(match):
            target = mappings[match[1].decode("ascii")]
            value = b'{"function":"' + target.encode("ascii") + b'"}'
            local_sites.append(dict(offset=match.start(), before=match[0].decode("ascii"),
                                    after=value.decode("ascii")))
            return value
        new = re.sub(rb'\{"function":"(getw|getr|putw|reply_error)"\}', replace, old)
        if new != old:
            inverse = new
            for index in reversed(range(len(local_sites))):
                row = local_sites[index]
                at = row["offset"] + sum(len(x["after"]) - len(x["before"])
                                         for x in local_sites[:index])
                value = row["after"].encode("ascii")
                C.need(inverse[at:at + len(value)] == value, "precise local-call inverse anchor")
                inverse = inverse[:at] + row["before"].encode("ascii") + inverse[at + len(value):]
            C.need(inverse == old, "complete local-call body inverse")
            edits.append(dict(name=name, kind="typed_local_calls", before=old.decode("ascii"),
                              after=new.decode("ascii"), complete_sites=local_sites))
            current[name] = new
            sites += len(local_sites)
    C.need(sites == 215, "complete215 explicitly transformed local call occurrences")
    for name in moved:
        C.need(current[name] == before[name], "moved whole body unchanged")
    header = original[:original.index(b"\n") + 1]
    candidate = header + b"".join(current.values())
    C.need(C.identity(candidate) == spec["candidate_source"], "whole composed candidate identity")
    candidate_parsed = B.parse_source(candidate)
    C.need(candidate_parsed["functions"] == 3919
           and candidate_parsed["blocks"] == 42432
           and candidate_parsed["instructions"] == 178940,
           "whole candidate definition/block/instruction census")
    restored = dict(current)
    for edit in reversed(edits):
        C.need(restored[edit["name"]] == edit["after"].encode("ascii"), "whole reverse edit anchor")
        restored[edit["name"]] = edit["before"].encode("ascii")
    for name in added["definitions"]:
        del restored[name]
    C.need(header + b"".join(restored.values()) == original,
           "whole original Exp aggregate byte inverse and original insertion order")
    for name, sig in core["signatures"].items():
        C.need(candidate_parsed["signatures"][name] == sig,
               "every original core typed ABI unchanged")
    P = inputs.module(HERE / "partition.py", spec["local_inputs"]["partition.py"],
                      "module_state_original_DFS_partition")
    wanted_plan = C.decode(inputs.bind(HERE / "complete-plan.json", spec["candidate_plan"]))
    C.need(P.PLAN == wanted_plan and B.LIMITS == P.build.LIMITS
           and B.LIMITS == wanted_plan["unchanged_original_builder_limits"],
           "whole new plan and unchanged original builder limits")
    emitted = P.partition(candidate, units[0][1], units[-1][1], wanted_plan["prefix"])
    C.need(len(emitted) == 64, "all64 emitted units")
    manifest_raw = inputs.bind(HERE / "manifest.json", spec["candidate_manifest"])
    manifest = C.decode(manifest_raw)
    C.write_bytes(output / "runtime.hepta", candidate)
    C.write_bytes(output / "manifest.json", manifest_raw)
    changes = []
    for index, ((name, raw), row, old) in enumerate(zip(emitted, wanted_plan["unit_roster"], units)):
        old_entry, old_raw, old_parsed = old
        C.need(name == row["name"] == old_entry["name"] and C.identity(raw) == row["source"],
               "complete deterministic emitted order and frozen unit identity")
        expected_raw = (inputs.bind(HERE / row["path"], spec["changed_units"][name])
                        if name in spec["changed_units"] else exp_inputs[row["path"]])
        C.need(raw == expected_raw, "whole emitted unit equals the independently frozen source")
        C.write_bytes(C.relative(output, row["path"]), raw)
        first = next(iter(old_parsed["definitions"].values()))
        old_header = old_raw[:old_raw.index(first)]
        old_bodies = (old_parsed["definitions"] if name in ("rng03", "owners") else restored)
        inverse = old_header + b"".join(old_bodies[n] for n in old_parsed["definitions"])
        C.need(inverse == old_raw, "every original whole unit inverse")
        changes.append(dict(ordinal=index, name=name, before=C.identity(old_raw),
                            after=C.identity(raw), changed=raw != old_raw))
    C.need(sum(x["changed"] for x in changes) == 7
           and {x["name"] for x in changes if x["changed"]} == set(spec["changed_units"]),
           "exact seven derived and57 complete unchanged units")
    unused, current_units, summary = B.check_sources(manifest, output, inputs.bind)
    C.need(summary["functions"] == summary["complete_core_bodies_matched"] == 3919
           and summary["global_exports"] == 3930 and summary["units_planned"] == 64,
           "original complete body/export/import and module-cycle gate")
    original_exports = {name:sig for name,sig in all_providers.items()}
    new_exports = {name:parsed["signatures"][name]
                   for entry, raw, parsed in current_units for name in parsed["exports"]}
    C.need(all(new_exports.get(name) == sig for name,sig in original_exports.items()),
           "all original exported roots retain their exact symbol and complete typed ABI")
    S = inputs.module(exp_root / "checkers/basis-source-checker.py",
                      spec["dependencies"]["structure"], "module_state_structure")
    A = inputs.module(exp_root / "checkers/basis-ssa-slot-checker.py",
                      spec["dependencies"]["SSA"], "module_state_SSA")
    scopes = {"aggregate":candidate_parsed,
              "rng03":B.parse_source(units[0][1], unit=True),
              "owners":B.parse_source(units[-1][1], unit=True)}
    structural = []
    for scope, parsed in scopes.items():
        for name, body in parsed["definitions"].items():
            S.check_function(name, body)
            slot = A.highest_slot(body)
            C.need(slot <= 2047, "original complete SSA-slot limit")
            structural.append(dict(scope=scope, name=name, body=C.identity(body),
                                   highest_ssa_slot=slot))
    T = inputs.module(HERE / "scoped_calls.py", spec["local_inputs"]["scoped_calls.py"],
                      "module_state_scoped_typed_calls")
    calls = T.scoped_calls(scopes)
    C.need(len(structural) == len(calls) == 3947
           and sum(x["calls"] for x in calls) == 43627,
           "all3947 scoped functions and43627 typed call occurrences")
    probe_pin = spec["dependencies"]["probe_composer"]
    Q = inputs.module(C.relative(C.ROOT, probe_pin["path"]), probe_pin,
                      "module_state_original_probe_composer")
    records = [dict(name=entry["name"], path=entry["path"], raw=raw, parsed=parsed)
               for entry, raw, parsed in current_units]
    facts = Q.check_global(B, records, C, spec["packing_limits"], 32768)
    C.need(facts["source_call_prediction"]["all_calls"] == 43627
           and facts["source_call_prediction"]["external_calls"] == 32540,
           "original strict complete source call census")
    probe = inputs.bind(HERE / "probe.hepta", spec["probe"])
    joint, parsed_joint, ledger = Q.compose_sources(B, units[-1][1], probe, C)
    Q.check_inverse(joint, ledger, C)
    C.need(C.identity(joint) == {key: spec["owners_probe"][key] for key in ("bytes", "sha256")},
           "whole original Owner/probe qualification source")
    C.write_bytes(output / "qualification/owners_probe.hepta", joint)
    variant = records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                                   raw=joint, parsed=parsed_joint)]
    variant_facts = Q.check_global(B, variant, C, spec["packing_limits"], 32768)
    C.need(variant_facts["source_call_prediction"]["all_calls"] == 43635
           and variant_facts["source_call_prediction"]["external_calls"] == 32547,
           "separate64-object qualification variant under unchanged strict limit")
    C.write(output / "complete-source-facts.json", facts)
    C.write(output / "qualification/complete-source-facts.json", variant_facts)
    C.write(output / "qualification/composition.json", ledger)
    raw_edits = C.encode(dict(complete_body_edits=edits, complete_unit_before_after=changes,
                             whole_original_aggregate_inverse=True, whole_unit_inverses=True))
    C.write_bytes(output / "complete-source-derivation.json", raw_edits)
    derivation = report_parts(output, "complete-source-derivation.json", raw_edits)
    result = dict(schema="heptatorch.module-state.source-preflight.v1", status="PASS_COMPLETE_SOURCE_ONLY",
        parent=old_summary, parent_preparation=C.identity(parent_report_raw),
        candidate=summary, complete_unit_before_after=changes,
        source_calls=facts["source_call_prediction"], qualification_calls=variant_facts["source_call_prediction"],
        complete_original_aggregate_inverse=True, complete_unit_inverse=True,
        original_owners_unchanged=True, original_exported_roots_and_ABIs_preserved=True,
        complete_scoped_structure_and_SSA=structural, complete_scoped_typed_calls=calls,
        complete_derivation=derivation, private_probe_is_separate_preparation=True,
        native_executed=False, actual_runtime_qualified=False,
        full_copy_or_load_state_dict_qualified=False, complete_inputs_after=inputs.recheck())
    C.write(output / "source.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--parent-preparation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = C.Inputs()
    spec = C.contract(args.contract_sha256, inputs)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh complete source output")
    output.mkdir(parents=True)
    try:
        result = compose(spec, args.parent_preparation.resolve(strict=True), output, inputs)
    except BaseException:
        C.write(output / "source-failure.json", dict(status="FAIL_SOURCE",
            traceback=traceback.format_exc(), complete_inputs=inputs.rows, native_executed=False))
        raise
    print(json.dumps(dict(status=result["status"], functions=3919,
                         external_calls=32540, native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
