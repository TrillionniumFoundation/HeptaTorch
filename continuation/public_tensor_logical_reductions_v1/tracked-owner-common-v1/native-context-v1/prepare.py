#!/usr/bin/env python3
"""Prepare the numerical mean-order successor after the unchanged baseline SOURCE gate."""

BUILD_SCOPE = "CURRENT_SAME_JOB_SOURCE_REQUIRED_BUILD_PREPARATION_ONLY"

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NATIVE = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1"
_common = (NATIVE / "common.py").read_bytes()
if len(_common) != 5155 or hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("complete original native custody module")
C = types.ModuleType("nested_fixture_custody")
C.__file__ = str(NATIVE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--fixture-sha256", required=True)
    ap.add_argument("--active-native-sha256", required=True)
    ap.add_argument("--original-native", type=Path, required=True)
    ap.add_argument("--base-source", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
           "actual isolated CPython3.12 SOURCE preparation")
    inputs = C.Inputs()
    fixture_raw = inputs.bind(HERE / "fixture-input.json", a.fixture_sha256)
    I = C.decode(fixture_raw)
    C.need(I["schema"] == "heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
           and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
           and I["base_SOURCE_snapshot"] == "a24b1caec67232f57cc04624359bfe0aac4e1707",
           "fixed isolated candidate fixture declaration")
    def bind(pin):
        raw = inputs.bind(C.relative(ROOT, pin["path"]), pin)
        C.need(whole(raw) == {k:pin[k] for k in ("blob_sha", "bytes", "sha256")},
               "whole fixed source and Git identity")
        return raw
    def module(pin, name):
        bind(pin)
        return inputs.module(C.relative(ROOT, pin["path"]), pin, name)
    bind(I["programs"]["prepare"])
    activation = module(I["dependencies"]["current_build_source_gate"], "current_common_build_source_admission")
    source_authorization = activation.require_current_source(ROOT, I, fixture_raw)
    before_native_raw = inputs.bind(a.original_native.resolve(strict=True), I["base_native"])
    C.need(whole(before_native_raw) == {k:I["base_native"][k] for k in ("blob_sha","bytes","sha256")},
           "whole original unactivated native contract retained")
    before_native = C.decode(before_native_raw)
    native = C.decode(inputs.bind(NATIVE / "contract.json", a.active_native_sha256))
    changed = {"native_execution_enabled", "status", "actual_source_qualification"}
    C.need({k:v for k,v in before_native.items() if k not in changed}
           == {k:v for k,v in native.items() if k not in changed},
           "original activation changes only its exact three fields")
    S = C.decode(bind(I["base_source"]))
    C.need(native["source_contract"] == I["base_source"]
           and native["candidate_source"] == S["source"] == before_native["candidate_source"],
           "original source activation belongs only to the fixed baseline")
    original_build = module(I["dependencies"]["original_native_build"], "nested_original_native_build")
    base = a.base_source.resolve(strict=True)
    admission = original_build.source_admission(native, base, inputs)
    expected = C.decode(bind(I["source_construction"]))
    component = C.decode(bind(I["candidate_component"]))
    owner_component = C.decode(bind(I["owner_component"]))
    owner_literal_input = C.decode(bind(I["owner_literal_input"]))
    C.need(owner_component["candidate_owner"] == expected["owner_after"]
           and owner_component["original_owner"] == expected["owner_before"]
           and owner_component["construction_input"] == I["owner_literal_input"]
           and owner_literal_input["candidate_owner"] == expected["owner_after"]
           and owner_literal_input["parent_owner"] == expected["owner_before"],
           "exact separate Owner support source and complete literal input")
    union_checker = module(I["dependencies"]["union_source_admission"], "union_complete_parent_source_admission")
    union_routes = union_checker.verify_union(ROOT, I["union_source_inputs"], bind)
    C.need(union_routes["candidate_component"] == I["candidate_component"]
           and union_routes["candidate_source"] == expected["candidate_source"]
           and len(union_routes["whole_parent_routes"]) == 256
           and union_routes["candidate_owner_component"] == I["owner_component"]
           and union_routes["source_construction"] == I["source_construction"]
           and union_routes["exact_owner_successor_verified"] is True
           and union_routes["original_Owner_unchanged"] is False
           and union_routes["all63_non_owner_units_unchanged"] is True
           and union_routes["exact_c7_predecessor_verified"] is True
           and union_routes["exact_F64_metadata_domain_successor_verified"] is True
           and len(union_routes["complete_c7_to_metadata_unit_routes"]) == 64
           and union_routes["exact_F64_predecessor_verified"] is True
           and union_routes["exact_tracked_metadata_successor_verified"] is True
           and len(union_routes["complete_F64_to_tracked_unit_routes"]) == 64
           and union_routes["logical_source_fixture"] == I["logical_SOURCE_fixture"]
           and union_routes["logical_source_profile"] == I["logical_SOURCE_profile"]
           and union_routes["logical_report_boundary_source"] == I["logical_SOURCE_program"]
           and union_routes["complete_tracked_owner_probe_source"] == I["complete_owner_probe_file"],
           "all four exact core routes plus the whole c7 and F64 metadata Owner chain")
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh isolated candidate materialization")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.public-logical-reductions.tracked-common.actual-source-preparation.v1", status="FAIL",
                  actual_CPython=True, actual_compiler=False, actual_native=False, actual_Torch=False,
                  inherited_image_qualification=False, fixture_input=C.identity(fixture_raw),
                  baseline_SOURCE=I["base_source"], complete_baseline_admission=admission,
                  current_build_source_authorization=source_authorization)
    primary = None
    try:
        B = module(S["original_builder"], "nested_original_source_builder")
        manifest_raw = inputs.bind(base / "manifest.json", native["candidate_manifest"])
        base_manifest = C.decode(manifest_raw)
        base_aggregate, base_units, base_facts = B.check_sources(base_manifest, base, inputs.bind)
        C.need(whole(base_aggregate) == S["complete_source_identity"],
               "complete physical baseline aggregate and original builder")
        C.need(len(base_units) == 64 and base_facts["functions"] == 4005,
               "all original units and core functions")

        B = module(I["dependencies"]["portable"], "owner_successor_exact_support_portable")
        C.need(B.SUPPORT["owners"] == expected["owner_after"]["sha256"],
               "strict versioned Owner support SHA without changing any checker body")
        current = B.parse_source(base_aggregate)
        old_definitions = current["definitions"]
        replacements = {row["name"]:row for row in component["changed_functions"]}
        additions = {row["name"]:row for row in component["added_functions"]}
        moves = component["moves"]
        C.need(set(replacements) == {"f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor","softmin_protocol_previous_command","f64ad_node_valid","f64ad_chain_check","typedclone2711_previous_tensor_row_release","f64ad_backward","halfgraph2914_previous_tensor_row_release","to_command"}
               and set(additions) == {"f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1","f64mean_noad_reduce_v1","f64mean_ad_reduce_v1","f64mean_avx2_layout_v1","f64mean_avx2_load_v1","f64mean_avx2_partial_v1","f64mean_avx2_scalar_row_v1","f64mean_avx2_vector_lane_v1","f64mean_avx2_vector_row_v1","f64mean_avx2_sum_v1"}
               and moves == [],
               "thirteen exact original replacements, fourteen fixed helpers and no moves")
        candidate_by_name = {row["name"]:row for row in I["candidate_units"]}
        source_by_name = {row["name"]:row for row in S["complete_units"]}
        records, candidate_definitions = [], {}
        for entry, old_raw, old_parsed in base_units:
            name = entry["name"]
            row = candidate_by_name.get(name)
            if row is None:
                raw = old_raw
            else:
                C.need(whole(old_raw) == row["before"]
                       == {k:source_by_name[name][k] for k in ("blob_sha","bytes","sha256")},
                       "candidate complete before equals corrected SOURCE unit")
                raw = bind(row["after"])
            parsed = B.parse_source(raw, unit=True)
            record = dict(name=name, path="units/" + name + ".hepta", raw=raw, parsed=parsed)
            records.append(record)
            if name not in B.SUPPORT:
                for fn, body in parsed["definitions"].items():
                    C.need(fn not in candidate_definitions, "one complete core definition")
                    candidate_definitions[fn] = body
        C.need(len(candidate_definitions) == 4019 and len(old_definitions) == 4005,
               "complete candidate and original function inventories")
        for name, body in old_definitions.items():
            if name in replacements:
                edit = replacements[name]
                C.need(body == edit["before"]["source"].encode("utf-8")
                       and candidate_definitions[name] == edit["after"]["source"].encode("utf-8"),
                       "whole fixed original and candidate changed function")
            else:
                C.need(candidate_definitions[name] == body, "whole untouched original function")
        for name, row in additions.items():
            C.need(name not in old_definitions and candidate_definitions[name] == row["raw"].encode("utf-8"),
                   "whole fixed additional function")
        C.need(set(candidate_definitions) == set(old_definitions) | set(additions),
               "complete original function population plus the fourteen fixed helpers")
        for name in ("shape_alias", "to_view_root_retain", "record"):
            C.need(candidate_definitions[name] == old_definitions[name],
                   "complete original alias, root-reference and history implementation unchanged")
        ordered_names = list(old_definitions) + list(additions)
        header = S["complete_aggregate_reconstruction_descriptor"]["fixed_header"].encode("ascii")
        aggregate = header + b"".join(candidate_definitions[name] for name in ordered_names)
        C.need(whole(aggregate) == expected["candidate_source"],
               "independently reconstructed complete candidate aggregate")
        restored = dict(candidate_definitions)
        for name, row in replacements.items():
            restored[name] = row["before"]["source"].encode("utf-8")
        for name in additions:
            del restored[name]
        C.need(header + b"".join(restored[name] for name in old_definitions) == base_aggregate,
               "complete aggregate inverse restores corrected current SOURCE byte-for-byte")

        providers = {}
        ordinal = {row["name"]:i for i,row in enumerate(records)}
        for record in records:
            for name in record["parsed"]["exports"]:
                C.need(name not in providers, "one complete global exported provider")
                providers[name] = (record["name"], record["parsed"]["signatures"][name])
        inverses, metrics = [], []
        for record, (entry, old_raw, old) in zip(records, base_units):
            name, raw, parsed = record["name"], record["raw"], record["parsed"]
            for called, signature in parsed["imports"].items():
                C.need(called in providers and providers[called][1] == signature
                       and ordinal[providers[called][0]] < ordinal[name],
                       "every actual external uses the exact earlier provider ABI")
            if name in candidate_by_name and name != "owners":
                outgoing = {m["name"] for m in moves if m["from_unit"] == name}
                incoming = [m["name"] for m in moves if m["to_unit"] == name]
                extra = [fn for fn,row in additions.items() if row["unit"] == name]
                roots = [fn for fn in old["definitions"] if fn not in outgoing] + extra + incoming
                local, active, done, ordered = set(roots), set(), set(), []
                def visit(fn):
                    if fn in done:
                        return
                    C.need(fn not in active, "complete candidate local DFS is acyclic")
                    active.add(fn)
                    for called in B.CALL.findall(parsed["definitions"][fn]):
                        target = called.decode("ascii")
                        if target in local:
                            visit(target)
                    active.remove(fn)
                    done.add(fn)
                    ordered.append(fn)
                for fn in roots:
                    visit(fn)
                imported = sorted({t.decode("ascii") for fn in roots
                                   for t in B.CALL.findall(parsed["definitions"][fn])} - local)
                exported = [fn for fn in old["exports"] if fn not in outgoing] + [fn for fn in extra if additions[fn].get("exported", True)] + incoming
                C.need(ordered == list(parsed["definitions"]) and imported == list(parsed["imports"])
                       and exported == parsed["exports"],
                       "actual complete local DFS, export/import order and earlier module providers")
                external = {m[1].decode("ascii"):m[0] for m in B.HEADER.finditer(raw)
                            if m[5] == b"external()"}
                rendered = raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(exported).encode() + b")\n"
                rendered += b"".join(external[fn] for fn in imported)
                rendered += b"".join(parsed["definitions"][fn] for fn in ordered)
                C.need(rendered == raw, "whole candidate unit reproduction without a provider move")
            elif name == "owners":
                C.need(name in candidate_by_name
                       and whole(old_raw) == {key: expected["owner_before"][key] for key in ("blob_sha", "bytes", "sha256")}
                       and whole(raw) == {key: expected["owner_after"][key] for key in ("blob_sha", "bytes", "sha256")}
                       and list(old["definitions"]) == list(parsed["definitions"])
                       and old["exports"] == parsed["exports"] == ["step", "close"],
                       "complete fixed ten-body Owner and unchanged production exports")
                forward_owner = old_raw
                for edit in owner_literal_input["ordered_literal_edits"]:
                    at = edit["offset_in_current_before_bytes"]
                    left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
                    C.need(type(at) is int and at >= 0 and forward_owner.count(left) == 1
                           and forward_owner[at:at + len(left)] == left,
                           "entire exact Owner literal forward interval")
                    forward_owner = forward_owner[:at] + right + forward_owner[at + len(left):]
                C.need(forward_owner == raw, "whole exact Owner forward endpoint")
                restored_owner = raw
                for edit in reversed(owner_literal_input["ordered_literal_edits"]):
                    at = edit["offset_in_current_after_bytes"]
                    left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
                    C.need(type(at) is int and at >= 0
                           and restored_owner[at:at + len(right)] == right,
                           "entire exact Owner literal inverse interval")
                    restored_owner = restored_owner[:at] + left + restored_owner[at + len(right):]
                C.need(restored_owner == old_raw and all(
                           body == parsed["definitions"][function]
                           for function, body in old["definitions"].items() if function != "step_impl"),
                       "whole original Owner restored and all other nine functions unchanged")
            else:
                C.need(raw == old_raw, "all fifty-four other whole units remain exact")
            if name == "owners":
                recovered = restored_owner
            elif name in B.SUPPORT:
                recovered = raw
            else:
                first = next(iter(old["definitions"].values()))
                prefix = old_raw[:old_raw.index(first)]
                recovered = prefix + b"".join(restored[fn] for fn in old["definitions"])
            C.need(recovered == old_raw, "whole complete unit inverse for all fixed candidate function edits")
            inverses.append(dict(name=name, before=whole(old_raw), after=whole(raw),
                                 restored=whole(recovered), whole_inverse=True))
            metrics.append(dict(name=name, source=whole(raw), definitions=len(parsed["definitions"]),
                                signatures=len(parsed["signatures"]), imports=len(parsed["imports"]),
                                exports=len(parsed["exports"]), blocks=parsed["blocks"],
                                instructions=parsed["instructions"]))

        actual = B.parse_source(aggregate)
        structural = module(S["structure"], "nested_original_structure")
        slots = module(S["SSA"], "nested_original_SSA")
        _typed_original_pin = {"blob_sha":"1aadf4662bac0d471b30016dd3a4c9d563ca1d33","bytes":3731,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/typed_calls.py","sha256":"08db49ef1a52c08c156a71f1337aede05752ca8411d734cd082bb5380c4c1362"}
        _typed_candidate_pin = {"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed_calls.py","blob_sha":"73ecc1fbd1e38512084668c93a6cd7876a83dd65","bytes":3731,"sha256":"133ae54dbbbd3661a6753332ca3a2df334301c5a76b97b89c742dce1d9dc82c2"}
        C.need(S["typed_calls"] == _typed_original_pin
               and I["dependencies"]["candidate_typed_calls"] == _typed_candidate_pin,
               "original4033 and candidate4047 typed-call modules have exact fixed identities")
        _typed_before = bind(_typed_original_pin)
        _typed_after = bind(_typed_candidate_pin)
        _typed_old_tail = "    need(len(done) == 4033, \"all4005+18+10 complete scoped functions\")\n".encode("ascii")
        _typed_new_tail = "    need(len(done) == 4047, \"all4019+18+10 complete scoped functions\")\n".encode("ascii")
        C.need(_typed_before.count(_typed_old_tail) == _typed_after.count(_typed_new_tail) == 1
               and _typed_before.find(_typed_old_tail) == 3643
               and _typed_before.replace(_typed_old_tail, _typed_new_tail, 1) == _typed_after
               and _typed_after.replace(_typed_new_tail, _typed_old_tail, 1) == _typed_before,
               "only the exact final population line changes; whole original typed ABI and DAG inverse")
        typed = module(_typed_candidate_pin, "f64_mean_ad_candidate_typed_calls")
        modules = dict(aggregate=actual)
        for record in records:
            if record["name"] in B.SUPPORT:
                modules[record["name"]] = record["parsed"]
        structure_rows = []
        for scope, parsed in modules.items():
            for name, body in parsed["definitions"].items():
                structural.check_function(name, body)
                _function_header = B.HEADER.match(body)
                C.need(_function_header is not None
                       and _function_header[1] == name.encode("ascii")
                       and _function_header[5].startswith(b"entry("),
                       "complete selected function header: " + scope + "." + name)
                _entry_label = _function_header[5][6:-1]
                _entry_prefix = b"block " + _entry_label + b"("
                _entry_headers = [line for line in body.splitlines()
                                  if line.startswith(_entry_prefix) and line.endswith(b")")]
                C.need(len(_entry_headers) == 1
                       and _entry_headers[0][len(_entry_prefix):-1] == _function_header[2],
                       "complete function and entry parameters have identical names, types and order: "
                       + scope + "." + name)
                highest = slots.highest_slot(body)
                C.need(highest <= 2047, "original per-function SSA slot bound")
                structure_rows.append(dict(scope=scope, function=name,
                                           body=C.identity(body), highest_ssa_slot=highest))
        calls = typed.scoped_calls(modules)
        C.need(len(structure_rows) == len(calls) == 4047
               and sum(row["calls"] for row in calls) == 45478,
               "every actual candidate and support body has complete structural, SSA and typed-call checks")
        Q = module(I["dependencies"]["candidate_probe_composer"], "owner_successor_exact_probe_composer")
        adapter = types.SimpleNamespace(need=C.need, identity=C.identity)
        packing = dict(functions=256, blocks=2560, instructions=8192)
        graph = Q.check_global(B, records, adapter, packing, 32768)
        C.need(graph["source_call_prediction"] == dict(all_calls=45478, external_calls=31889,
               strict_limit=32768, actual_ELF_rows_received=False)
               and len(graph["complete_provider_ABIs"]) == 4030,
               "complete actual candidate graph and unchanged strict external limit")
        owners = records[-1]["raw"]
        C.need(records[-1]["name"] == "owners" and B.sha(owners) == B.SUPPORT["owners"],
               "whole exact Owner successor, preserving every original semantic-commit exception")
        joint, joint_parsed, joint_inverse = Q.compose_sources(B, owners, bind(S["probe"]), adapter)
        Q.check_inverse(joint, joint_inverse, adapter)
        C.need(whole(joint) == expected["probe"]["owner_probe"],
               "whole separately recomposed exact Owner successor and unchanged original probe")
        probe_records = records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                                            raw=joint, parsed=joint_parsed)]
        probe_graph = Q.check_global(B, probe_records, adapter, packing, 32768)
        C.need(probe_graph["source_call_prediction"] == dict(all_calls=45486, external_calls=31896,
               strict_limit=32768, actual_ELF_rows_received=False),
               "separate qualification graph preserves the original call limit")
        manifest = expected["manifest"]
        C.need(manifest["runtime"] == dict(path="runtime.hepta", sha256=whole(aggregate)["sha256"],
                   functions=actual["functions"], blocks=actual["blocks"], instructions=actual["instructions"])
               and manifest["units"] == [dict(name=r["name"], path=r["path"],
                   sha256=C.identity(r["raw"])["sha256"]) for r in records],
               "complete fixed materialization manifest derived from actual candidate bytes")
        def save(name, raw, maximum=1 << 26):
            C.need(type(raw) is bytes and len(raw) <= maximum, "bounded complete source output")
            C.write_bytes(out / name, raw)
            return dict(path=name, **whole(raw))
        saved = {}
        saved["aggregate"] = save("runtime.hepta", aggregate, 1 << 24)
        saved["manifest"] = save("manifest.json", C.encode(manifest), 1 << 20)
        for record in records:
            saved[record["path"]] = save(record["path"], record["raw"], 1 << 20)
        saved["owners_probe"] = save("qualification/owners_probe.hepta", joint, 1 << 20)
        saved["owner_probe_inverse"] = save("qualification/composition.json", C.encode(joint_inverse))
        saved["main_graph"] = save("complete-source-facts.json", C.encode(graph))
        saved["probe_graph"] = save("qualification/complete-source-facts.json", C.encode(probe_graph))
        saved["structure"] = save("complete-structure-SSA.json", C.encode(structure_rows))
        saved["typed_calls"] = save("complete-typed-calls.json", C.encode(calls))
        saved["unit_inverses"] = save("complete-unit-inverses.json", C.encode(inverses))
        saved["unit_metrics"] = save("complete-unit-metrics.json", C.encode(metrics))
        saved["union_parent_routes"] = save("complete-union-parent-source-admission.json", C.encode(union_routes))
        C.need(len(inverses) == 64 and all(row["whole_inverse"] for row in inverses),
               "all sixty-four complete unit inverses retained")
        C.need(activation.require_current_source(ROOT, I, fixture_raw) == source_authorization,
               "whole current common SOURCE authorization unchanged after preparation")
        report.update(status="PASS_ACTUAL_LOGICAL_TRACKED_COMMON_OWNER_SOURCE_ONLY", candidate_source=whole(aggregate),
                      source_population=expected["main"], probe_population=expected["probe"],
                      component=I["candidate_component"], complete_saved_outputs=saved,
                      whole_baseline_source_admission_preserved=True, original_Owner_unchanged=False,
                      exact_owner_successor_verified=True, owner_component=I["owner_component"],
                      all63_predecessor_non_owner_units_unchanged=True,
                      all_actual_call_counts_validated=True, actual_ELF_rows_received=False,
                      complete_inputs_after=inputs.recheck())

    except BaseException as error:
        primary = error
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            raw = C.encode(report)
            C.need(len(raw) <= 1 << 26, "bounded complete preparation report")
            C.write_bytes(out / "report.json", raw)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete candidate source terminal persistence also failed: " + repr(error))
            else:
                raise
    print(json.dumps(dict(status=report["status"], candidate_source=report["candidate_source"],
                          all_calls=45478, external_calls=31889, actual_native=False), sort_keys=True))


if __name__ == "__main__":
    main()
