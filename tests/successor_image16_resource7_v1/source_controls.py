"""Source-only semantic negative controls for the complete resource audit proof."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types

CHECKER_SHA = "75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, label):
    if not ok:
        raise ValueError("resource audit source controls: " + label)


def load(path):
    raw = path.read_bytes()
    need(digest(raw) == CHECKER_SHA, "complete final checker pin before import")
    module = types.ModuleType("resource_audit_controls_actual_checker")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "entire final checker after import")
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checker", "actual", "canonical", "template", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    module = load(args.checker)
    watched = module.source_paths() + [args.actual, args.canonical, args.template, Path(__file__)]
    before = module.capture_sources(watched)
    actual_raw, canonical_raw, template = [p.read_bytes() for p in (args.actual, args.canonical, args.template)]
    need(digest(actual_raw) == module.ACTUAL_SOURCE and digest(canonical_raw) == module.CANONICAL_SOURCE,
         "complete fixed actual and canonical source before mutation controls")
    need(digest(template) == module.TEMPLATE_SHA, "complete fixed historical template")
    actual, canonical = module.functions(actual_raw), module.functions(canonical_raw)
    guard = module.load("resource_controls_guard", module.HERE / "bounded_guard.py", module.GUARD_SHA)
    partition = module.load("resource_controls_partition", module.HERE / "fe_partition.py", module.PARTITION_SHA)
    basis = module.load("resource_controls_old_reader", module.HERE / "command_routes_basis.py", module.BASIS_SHA)
    positive = module.prove(actual, canonical, template)
    need(positive["status"] == "PASS_ACTUAL_RESOURCE_AUDIT_CONDITIONAL_SOURCE_DOMAIN", "whole positive proof")
    need(positive["actual_predicate_exclusions"]["completed_leaves"] == 216
         and positive["complete_private_lookup_equivalence"]["completed_leaves"] == 160,
         "complete fixed positive partitions")
    controls = []

    def changed(name, old, new):
        body = actual[name]
        need(body.count(old) == 1, "one complete semantic mutation: " + name)
        replacement = body.replace(old, new, 1)
        need(replacement != body and replacement.count(new) >= 1, "mutation is present")
        return dict(actual, **{name: replacement}), {
            "function": name, "original_bytes": len(body), "original_sha256": digest(body),
            "mutated_bytes": len(replacement), "mutated_sha256": digest(replacement),
            "before_hex": old.hex(), "after_hex": new.hex()}

    def refuse(label, invoke, mutation, *, semantic=True):
        try:
            invoke()
        except ValueError as error:
            controls.append(dict(name=label, status="PASS_REJECTED", exception=type(error).__name__,
                reason=str(error), bypassed_whole_source_pins=semantic, mutation=mutation))
        else:
            raise ValueError("resource audit source controls: ACCEPTED MUTATION " + label)

    missing = dict(actual)
    del missing["dtype_audit"]
    refuse("missing_whole_original_audit_function", lambda: module.prove(missing, canonical, template),
           {"deleted_function": "dtype_audit"}, semantic=False)
    refuse("different_whole_historical_template", lambda: module.prove(actual, canonical, template + b"\n"),
           {"appended_hex": "0a"}, semantic=False)

    mutation, evidence = changed("ua2019_scalar_previous_dtype_audit",
        b'  v391:u64 = const() {"value":0}\n', b'  v391:u64 = const() {"value":1}\n')
    refuse("original_scratch616_reset_changed_to_one", lambda: module.complete_inverses(mutation, canonical, template), evidence)

    mutation, evidence = changed("ua2019_scalar_previous_dtype_audit",
        b'b18(leaf_s,leaf_result,leaf_index,leaf_node,leaf_reject)',
        b'b18(leaf_s,leaf_result,leaf_index,leaf_node,leaf_ok)')
    refuse("original_scalar_rejection_boolean_replaced", lambda: module.scalar_continuations(mutation, canonical, guard, partition), evidence)

    mutation, evidence = changed("f64ad_previous_scalar_previous_dtype_audit",
        b'  v5:u64 = call(v4) {"function":"ua2019_scalar_previous_dtype_audit"}\n',
        b'  v5:u64 = call(v4) {"function":"ua2077_scalar_previous_dtype_audit"}\n')
    refuse("family220_wrong_complete_scalar_delegate", lambda: module.scalar_dispatch(mutation, guard, partition), evidence)

    mutation, evidence = changed("f64_dtype_audit", b'  ret(result)\n',
        b'  erased_original_error:u64 = const() {"value":0}\n  ret(erased_original_error)\n')
    refuse("complete_previous_audit_error_erased", lambda: module.complete_audit_scans(mutation, guard, partition), evidence)

    mutation, evidence = changed("f64_dtype_audit",
        b'{"function":"scalar_previous_dtype_audit"}', b'{"function":"history_audit"}')
    refuse("complete_previous_audit_call_replaced", lambda: module.complete_audit_scans(mutation, guard, partition), evidence)

    mutation, evidence = changed("f64_dtype_audit", b'  one7:u64 = const() {"value":1}\n',
        b'  one7:u64 = const() {"value":2}\n')
    refuse("inductive_scan_skips_every_second_row", lambda: module.complete_audit_scans(mutation, guard, partition), evidence)

    mutation, evidence = changed("binary_saved_audit", b'  rrelu_saved_graph:u64 = const() {"value":81}\n',
        b'  rrelu_saved_graph:u64 = const() {"value":82}\n')
    refuse("new_binary_operation_enters_original_allowed_domain", lambda: module.binary_original_graph_domain(mutation, canonical, guard, partition), evidence)

    mutation, evidence = changed("native_softmin_protocol_public_audit",
        b'  v70:u64 = const() {"value":1}\n', b'  v70:u64 = const() {"value":2}\n')
    refuse("history_scan_skips_original_rows", lambda: module.public_scan_and_history(mutation, canonical, guard, partition), evidence)

    mutation, evidence = changed("history_audit", b'{"function":"softmin_protocol_previous_history_audit"}',
        b'{"function":"scalar_previous_dtype_audit"}')
    refuse("entire_historical_audit_delegate_replaced", lambda: module.public_scan_and_history(mutation, canonical, guard, partition), evidence)

    mutation, evidence = changed("private_tensor",
        b'call(start_s,start_node,start_generation) {"function":"rankn_previous_private_tensor"}',
        b'call(start_s,start_generation,start_node) {"function":"rankn_previous_private_tensor"}')
    refuse("private_original_node_and_generation_swapped", lambda: module.private_returns(mutation, canonical, guard, partition, basis), evidence)

    name = "rankn_clone_ad_copy_valid"
    header = re.search(rb'^block \w+\([^\n]*\)\n', actual[name], re.M)[0]
    arguments = re.fullmatch(rb'block \w+\(([^\n]*)\)\n', header)[1].split(b',')
    state, node = [item.split(b':')[0] for item in arguments]
    write = b'  injected_write:u64 = call(' + state + b',' + node + b',' + node + b') {"function":"putw"}\n'
    mutation, evidence = changed(name, header, header + write)
    refuse("actual_private_predicate_contains_real_write", lambda: module.private_returns(mutation, canonical, guard, partition, basis), evidence)

    name = "u1524_rankn_leaf_geometry_valid"
    header = re.search(rb'^block \w+\([^\n]*\)\n', actual[name], re.M)[0]
    arguments = re.fullmatch(rb'block \w+\(([^\n]*)\)\n', header)[1].split(b',')
    state, node = [item.split(b':')[0] for item in arguments]
    write = b'  injected_write:u64 = call(' + state + b',' + node + b',' + node + b') {"function":"putw"}\n'
    mutation, evidence = changed(name, header, header + write)
    refuse("actual_geometry_predicate_contains_real_write", lambda: module.geometry_readonly(mutation), evidence)

    name = "u1524_rankn_leaf_geometry_valid"
    old = re.search(rb'^  \w+:\w+ = call\([^\n]*\n', actual[name], re.M)[0]
    new = re.sub(rb'\{"function":"[A-Za-z_][A-Za-z0-9_]*"\}', b'{"function":"unproved_external_geometry"}', old, count=1)
    mutation, evidence = changed(name, old, new)
    refuse("unresolved_transitive_geometry_call", lambda: module.geometry_readonly(mutation), evidence)

    after = module.capture_sources(watched)
    need(before == after, "all complete original inputs remain unchanged through controls")
    need(len(controls) == 15 and sum(x["bypassed_whole_source_pins"] for x in controls) == 13,
         "complete negative control population")
    report = dict(schema="heptatorch.successor2831.resource-audit-source-controls.v1",
        status="PASS_COMPLETE_SOURCE_PROOF_AND_ALL15_REFUSAL_CONTROLS", source_only=True,
        native_executed=False, resource7_numerical_qualification=False,
        controls=controls, rejected_controls=len(controls), semantic_controls_bypassing_outer_pins=13,
        complete_positive_proof={k: positive[k] for k in ("status", "actual_source_sha256",
            "canonical_source_sha256", "actual_functions", "historical_functions",
            "audit_source_proof_complete", "full_resource7_qualification_complete")},
        positive_predicate_leaves=216, positive_private_leaves=160,
        whole_inputs_before=before, whole_inputs_after=after)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("status", "rejected_controls", "semantic_controls_bypassing_outer_pins")}, sort_keys=True))


if __name__ == "__main__":
    main()
