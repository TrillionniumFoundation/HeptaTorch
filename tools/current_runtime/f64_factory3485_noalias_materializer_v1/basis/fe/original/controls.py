"""Meaningful source-only rejection controls for the complete candidate and FE gate."""
import argparse
import copy
import json
from pathlib import Path
import tempfile
import traceback
import types
HERE = Path(__file__).resolve().parent


def load(name, filename):
    path = HERE/filename
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("basis", "candidate", "canonical", "support", "contract", "tombstone", "original_fe", "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    relation = load("_control_relations", "candidate_relations.py")
    producer = load("_control_candidate", "candidate.py")
    derivative = load("_control_derivation", "verify_derivation.py")
    fe, partition, g = relation.helpers()
    tracked = [getattr(args, n) for n in ("basis", "candidate", "canonical", "support", "contract", "tombstone", "original_fe")]
    tracked += relation.source_paths() + [HERE/"controls.py", HERE/"verify_derivation.py", HERE/"derivation.json"]
    before = {str(p.resolve()): p.read_bytes() for p in tracked}
    source, candidate, canonical, support = (getattr(args, n).read_bytes() for n in ("basis", "candidate", "canonical", "support"))
    contract, tombstone = json.loads(args.contract.read_bytes()), json.loads(args.tombstone.read_bytes())
    old, actual, historical = fe.functions(source), fe.functions(candidate), fe.functions(canonical)
    basis = fe.load("_control_fe_basis", fe.BASIS, "fe_routes_basis.py")
    names = basis.selected_names(contract, tombstone)
    produced, derivation = producer.derive(source)
    relation.need(produced == candidate, "complete positive source derivation")
    positive = derivative.verify(args.original_fe)
    rows = []

    def reject(name, fragment, run):
        try:
            run()
        except ValueError as exc:
            relation.need(fragment in str(exc), "expected rejection reason for " + name + ": " + str(exc))
            rows.append(dict(name=name, status="REJECTED_AS_REQUIRED", exception=str(exc),
                             complete_traceback=traceback.format_exc()))
        else:
            raise ValueError("negative control unexpectedly passed: " + name)

    def changed(mapping, name, before_text, after_text):
        result = dict(mapping)
        result[name] = fe.once(result[name], before_text, after_text)
        return result

    static = producer.static_checker()
    factory = static.original()
    slot_checker = factory.module(HERE/"basis-ssa-slot-checker.py",
        factory.BASIS["basis-ssa-slot-checker.py"], "_control_original_slot_checker")
    function_name = "f64ad_geometry"
    complete_body = actual[function_name]

    def whole_static(body):
        relation.need(candidate.count(complete_body) == 1, "one entire static-control body")
        return static.prove(source, candidate.replace(complete_body, body, 1))

    bad_body = complete_body.replace(b"f64_geometry_next__fg_s", b"f64_geometry_bounds__fg_s")
    reject("original_global_SSA_rejects_cross_block_duplicate", "unique SSA definitions: f64ad_geometry",
           lambda: whole_static(bad_body))
    bad_body = fe.once(complete_body, b"effects(read,write,trap)", b"effects(read,read,write,trap)")
    reject("original_dense_parser_rejects_duplicate_effect", "duplicate effect", lambda: whole_static(bad_body))
    original_call = b'call(start_s,start_node) {"function":"typed_autograd217_gradient_structure"}'
    bad_body = fe.once(complete_body, original_call,
        b'call(start_s) {"function":"typed_autograd217_gradient_structure"}')
    reject("original_call_arity_rejects_missing_argument", "complete native call arity", lambda: whole_static(bad_body))
    bad_body = fe.once(complete_body, original_call,
        b'call(start_s,start_node) {"function":"f64ad_geometry"}')
    reject("original_call_DAG_rejects_recursion", "native call graph is acyclic", lambda: whole_static(bad_body))
    arguments = b",".join(("static_probe_arg_" + str(n) + ":u64").encode() for n in range(17))
    bad_body = fe.once(complete_body, b"block no()\n", b"block no(" + arguments + b")\n")
    reject("original_block_parameter_limit_rejects_17", "native block argument limit: f64ad_geometry",
           lambda: whole_static(bad_body))
    added_slots = 2048 - slot_checker.highest_slot(complete_body)
    relation.need(added_slots > 0, "actual source remains below the original slot bound")
    declarations = b"".join(('  static_probe_slot_' + str(n) + ':u64 = const() {"value":0}\n').encode()
                            for n in range(added_slots))
    bad_body = fe.once(complete_body, b"block no()\n", b"block no()\n" + declarations)
    relation.need(slot_checker.highest_slot(bad_body) == 2048, "exact original slot boundary probe")
    reject("original_SSA_slot_limit_rejects_2048", "original compiler SSA limits", lambda: whole_static(bad_body))

    reject("full_basis_changed", "entire fixed unfixed3485 source", lambda: producer.derive(source + b"\n"))
    reject("candidate_cannot_be_relabelled_as_basis", "entire fixed unfixed3485 source", lambda: producer.derive(candidate))
    reject("whole_candidate_changed", "whole candidate", lambda: relation.prove(source, candidate + b"\n"))
    bad = changed(old, "ranknmmad3128_selected", b'  v50:u64 = const() {"value":0}\n', b'  v50:u64 = const() {"value":1}\n')
    reject("excluded_selected_returns_one", "every excluded metadata class", lambda: relation.selected_necessary(fe, partition, g, bad))
    bad = changed(old, "ranknmmad3128_selected", b'  v50:u64 = const() {"value":0}\n', b'  v50:u64 = const() {"value":2}\n')
    reject("selected_adds_third_return_class", "selected has only", lambda: relation.selected_return_classes(fe, partition, g, bad))
    bad = changed(actual, "ranknmmad3128_gc_selected",
        b'  gc_requires_grad__gc_ad:bool = compare.eq(gc_requires_grad__gc_requires_grad,gc_requires_grad__gc_one)\n',
        b'  gc_requires_grad__gc_ad:bool = compare.ne(gc_requires_grad__gc_requires_grad,gc_requires_grad__gc_one)\n')
    reject("GC_wrong_requires_grad_partition", "GC return classes preserved", lambda: relation.gc_relation(fe, partition, g, old, bad))
    bad = changed(actual, "f64ad_geometry", b'  f64_geometry_dtype__fg_f64:u64 = const() {"value":4}\n',
                  b'  f64_geometry_dtype__fg_f64:u64 = const() {"value":5}\n')
    reject("F64_filter_selects_wrong_dtype", "only valid F64 candidates", lambda: relation.f64_relation(fe, partition, g, old, bad))
    half_names = [r["function"] for r in producer.configuration()["patches"]][2:]
    bad = changed(actual, half_names[0],
        b'  branch v3 validate(start_s,start_node) legacy(start_s,start_node)\n',
        b'  branch v3 legacy(start_s,start_node) legacy(start_s,start_node)\n')
    reject("Half_success_skips_original_validation", "all H/V/C partitions", lambda: relation.half_reorder(fe, partition, g, old, bad, half_names))
    bad = changed(old, "f64ranknfill3219_readonly_rankn_previous_valid",
        b'  v26:u64 = const() {"value":0}\n', b'  v26:u64 = const() {"value":1}\n')
    reject("readonly_valid_changes_error_return", "readonly valid preserves every", lambda: relation.valid_and_held_relations(fe, partition, g, bad))
    bad = changed(old, "ranknmmad3128_held_plain_input", b'  v31:u64 = const() {"value":0}\n', b'  v31:u64 = const() {"value":1}\n')
    reject("unheld_input_returns_selected", "incoming zero never selects", lambda: relation.valid_and_held_relations(fe, partition, g, bad))
    bad = dict(old)
    name = "ranknmmad3128_plain"
    header = fe.block(old[name], "start").splitlines(True)[0]
    bad[name] = fe.once(old[name], header, header + b'  forged:u64 = buffer.store(start_s,start_node)\n')
    reject("readonly_plain_adds_write", "no mutating or unknown operation", lambda: relation.readonly_closure(fe, bad, name, 24))
    bad = changed(actual, "scalar_previous_typed_from_wire",
        b'  halfad_five:u64 = const() {"value":5}\n', b'  halfad_five:u64 = const() {"value":4}\n')
    reject("wrong_Half_parser_inverse", "one complete inverse occurrence", lambda: fe.complete_inverses(bad, historical))
    bad = dict(actual, ranknmmad3128_gc_selected=old["ranknmmad3128_gc_selected"])
    reject("restore_mutating_GC_selector", "exactly one complete original delegate", lambda: fe.guard_proofs(bad, historical, partition, tombstone))
    bad = dict(actual, f64ad_geometry=old["f64ad_geometry"])
    reject("restore_eager_non_F64_geometry", "original complete owner row identity or flags", lambda: fe.guard_proofs(bad, historical, partition, tombstone))
    key = "f64binaryad_previous_dtype_original_graph_node_release"
    bad = dict(actual, **{key: old[key]})
    reject("restore_eager_Half_GC_validation", "original complete owner row identity or flags", lambda: fe.guard_proofs(bad, historical, partition, tombstone))
    wrong_tombstone = copy.deepcopy(tombstone)
    wrong_tombstone["expected_descriptor_words"][3] = 1
    reject("descriptor_zero_contract_changed", "all guard zero fields", lambda: fe.guard_proofs(actual, historical, partition, wrong_tombstone))
    reject("drop_one_of_99_selected_functions", "all and only the complete99", lambda: basis.prove_bodies(canonical, canonical, support, contract, tombstone, names[:-1]))
    wrong_contract = copy.deepcopy(contract)
    wrong_contract["forged_allocation_count"] = 4
    reject("change_complete_original_contract", "every field of both fixed", lambda: fe.prove_bodies(candidate, canonical, support, wrong_contract, tombstone, names))
    bad = dict(actual)
    root = "half_addsub_element"
    target = fe.calls(actual[root])[0]
    needle = ('{"function":"' + target + '"}').encode()
    relation.need(needle in bad[root], "complete existing pure subtree call")
    bad[root] = bad[root].replace(needle, b'{"function":"forged_external_call"}', 1)
    reject("pure_subtree_adds_unknown_call", "complete actual call closure", lambda: fe.pure_closure(bad, fe.functions(support), contract))
    bad = dict(actual)
    name = "u1542_rankn_adview_geometry_valid"
    header = re_header = bad[name].splitlines(True)[1]
    relation.need(header.startswith(b"block "), "actual geometry first block")
    bad[name] = fe.once(bad[name], header, header + b'  forged:u64 = buffer.store()\n')
    reject("geometry_subtree_adds_write", "all geometry operations are reads", lambda: fe.geometry_readonly(bad))
    with tempfile.TemporaryDirectory(prefix="fe3485-rejection-") as directory:
        path = Path(directory)/"bounded_guard.py"
        path.write_bytes((HERE/"bounded_guard.py").read_bytes() + b"\n")
        reject("frozen_guard_dependency_changed", "entire frozen bounded guard", lambda: partition.load_guard(path))
    relation.need(all(Path(p).read_bytes() == raw for p, raw in before.items()), "all complete original inputs and producers unchanged")
    result = dict(schema="heptatorch.f64-factory3485.source-rejection-controls.v1",
        status="PASS_SOURCE_REJECTION_CONTROLS_ONLY", positive_controls=2,
        complete_source_derivation=derivation, complete_FE_producer_inverse=positive,
        negative_controls=len(rows), all_negative_controls_rejected=True, controls=rows,
        complete_inputs_and_producers_before_after={p: dict(bytes=len(raw), sha256=relation.sha(raw)) for p, raw in before.items()},
        source_only=True, native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], positive_controls=2, negative_controls=len(rows),
        native_execution_performed=False, output=str(args.output)), sort_keys=True))


if __name__ == "__main__":
    main()
