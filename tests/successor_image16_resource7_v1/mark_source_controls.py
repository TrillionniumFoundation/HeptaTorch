"""Synthetic source-proof controls only; these are not native Owner executions."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import struct
import sys
import types

SOURCE_SHA = "4669ddb77a176a3c7ff163ae3e8ddfcacdb3ae4eaca439114bfc2e06fd90f45e"


def need(ok, label):
    if not ok:
        raise ValueError("R3 marker source controls: " + label)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("checker", "actual", "canonical", "budget", "fixture", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    raw = args.checker.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "whole final source checker")
    m = types.ModuleType("r3_marker_controls_checker")
    m.__file__ = str(args.checker)
    sys.modules[m.__name__] = m
    exec(compile(raw, str(args.checker), "exec", dont_inherit=True, optimize=0), m.__dict__)
    core, guard, partition = m.dependencies()
    watched = m.source_paths() + [args.actual, args.canonical, args.budget, args.fixture, Path(__file__)]
    before = core.capture_sources(watched)
    actual, canonical = m.checked_sources(args.actual.read_bytes(), args.canonical.read_bytes(), core)
    source = m.prove(actual, canonical, args.budget.read_bytes(), args.fixture.read_bytes())
    controls = []

    def refuse(name, action, mutation, semantic=True):
        try:
            action()
        except ValueError as e:
            controls.append(dict(name=name, status="PASS_REJECTED", reason=str(e), mutation=mutation,
                                 bypassed_outer_source_or_owner_pins=semantic))
        else:
            raise ValueError("R3 marker source controls: ACCEPTED " + name)

    def change(name, old, new):
        need(actual[name].count(old) == 1, "one full mutation selector: " + name)
        result = dict(actual, **{name: actual[name].replace(old, new, 1)})
        return result, dict(function=name, original=m.identity(actual[name]), mutated=m.identity(result[name]),
                            before_hex=old.hex(), after_hex=new.hex())

    changed, evidence = change("scalar_previous_incoming_mark_preserve_targets",
        b'  v62:u64 = const() {"value":44}\n', b'  v62:u64 = const() {"value":45}\n')
    refuse("original_view_selector_changed", lambda: m.selector_partition(changed, canonical, core, guard, partition), evidence)
    changed, evidence = change("scalar_previous_incoming_mark_preserve_targets",
        b'  v169:u64 = const() {"value":1}\n', b'  v169:u64 = const() {"value":0}\n')
    refuse("old_view_parent_mark_erased", lambda: m.source_models(changed, canonical, core, guard), evidence)
    changed, evidence = change("native_incoming_mark_merge_preserve_targets",
        b'  zero_cleanup:u64 = const() {"value":0}\n', b'  zero_cleanup:u64 = const() {"value":1}\n')
    refuse("temporary_marker_not_cleared", lambda: m.source_models(changed, canonical, core, guard), evidence)
    changed, evidence = change("native_incoming_mark_merge_preserve_targets",
        b'  temporary_mark:u64 = const() {"value":2}\n', b'  temporary_mark:u64 = const() {"value":1}\n')
    refuse("temporary_marker_replaced_by_permanent_marker", lambda: m.source_models(changed, canonical, core, guard), evidence)
    changed, evidence = change("native_incoming_mark_merge_preserve_targets",
        b'call(done_s,final_error_offset,done_errno) {"function":"putw"}',
        b'call(done_s,final_error_offset,final_error_offset) {"function":"putw"}')
    refuse("saved_errno_not_restored", lambda: m.source_models(changed, canonical, core, guard), evidence)
    start = b'block start(s:mutbuf,max_id:u64,epoch:u64)\n'
    changed, evidence = change("native_incoming_mark_merge_preserve_targets", start,
        start + b'  unexpected_allocation:u64 = call(s,max_id) {"function":"alloc"}\n')
    refuse("transitive_allocation_added", lambda: m.no_allocation_closure(changed, canonical, core), evidence)
    changed = dict(actual, putw=actual["putw"] + b"\n")
    refuse("low_level_writer_not_original", lambda: m.no_allocation_closure(changed, canonical, core),
           {"function": "putw", "mutation": "extra byte invalidates the complete original primitive"})

    rows = {}
    for i in range(1, 5):
        w = [0] * 84
        w[0], w[1], w[38], w[40], w[72] = 1, 4, 1, i, 0
        if i in (2, 3):
            w[5], w[6], w[9] = 44, i - 1, 1
        if i == 4:
            w[1] = 262144  # inactive OOM filler, outside the reachable numel bound
        rows[i] = w

    def synthetic(changes=None, *, errno=0, previous_epoch=0):
        words = copy.deepcopy(rows)
        for (node, word), value in (changes or {}).items():
            words[node][word] = value
        slots, pool = 1, 262144
        start = m.BASE + 144 + 552 * slots
        data = bytearray(start + pool)
        for at, value in ((0, errno), (8, 5), (24, previous_epoch), (m.BASE + 16, slots),
                          (m.BASE + 24, pool), (4096, m.TAG)):
            struct.pack_into("<Q", data, at, value)
        for node, row in words.items():
            struct.pack_into("<84Q", data, start + node * 672, *row)
        encoded = bytes(data)
        snapshot = dict(source_sha256=core.ACTUAL_SOURCE, native_sha256="synthetic-no-native-image",
            full_sha256=m.sha(encoded), length=len(encoded), header={"next": 5},
            nodes={str(i): w for i, w in words.items()},
            edges={str(i): ([] if w[5] == 0 else [[w[6], w[9]], [w[7], w[10]]])
                   for i, w in words.items() if w[38]})
        return snapshot, encoded

    snapshot, owner = synthetic()
    positive = m.prove_observed_graph(actual, canonical, snapshot, {1, 2, 3}, 3, owner)
    need(positive["complete_word_interpretation"]["all_original_and_actual_final_words_equal"],
         "complete synthetic graph word comparison")
    domain_controls = [
        ("live_dtype_outside_original_OOM_domain", {(4, 72): 1}),
        ("live_operation_outside_original_OOM_domain", {(4, 5): 3}),
        ("reachable_empty_node", {(2, 1): 0}),
        ("reachable_numel_exceeds_original_bound", {(2, 1): 5}),
        ("committed_temporary_marker_present", {(2, 68): 2}),
        ("view_parent_out_of_complete_range", {(3, 6): 5}),
        ("second_view_edge_enabled", {(3, 7): 1, (3, 10): 1}),
        ("original_history_order_not_decreasing", {(2, 40): 3}),
        ("enabled_parent_not_live", {(1, 38): 0}),
        ("new_epoch_aliases_committed_mark", {(4, 21): 1}),
    ]
    for name, edits in domain_controls:
        snap, raw = synthetic(edits)
        refuse(name, lambda snap=snap, raw=raw: m.prove_observed_graph(actual, canonical, snap, {1, 2, 3}, 3, raw),
            {"raw_words_changed": [[n, w, v] for (n, w), v in edits.items()],
             "whole_raw_owner_rehashed": True, "original_decoder_word_rows_updated": True})
    snap, raw = synthetic(errno=7)
    refuse("nonzero_original_entry_errno", lambda: m.prove_observed_graph(actual, canonical, snap, {1, 2, 3}, 3, raw),
           {"header_errno": 7, "whole_raw_owner_rehashed": True})
    refuse("omitted_original_reachable_parent", lambda: m.prove_observed_graph(actual, canonical, snapshot, {2, 3}, 3, owner),
           {"reachable_population": [2, 3]})
    corrupted = dict(snapshot, full_sha256="0" * 64)
    refuse("wrong_full_raw_owner_identity", lambda: m.certify_graph_domain(corrupted, {1, 2, 3}, 3, owner),
           {"full_owner_sha256_changed": True}, semantic=False)
    after = core.capture_sources(watched)
    need(before == after and len(controls) == 20, "all controls completed with all original sources unchanged")
    report = dict(schema="heptatorch.successor2831.r3-marker-source-controls.v1",
        status="PASS_ALL20_REFUSALS_AND_COMPLETE_SYNTHETIC_SOURCE_WORD_MODELS",
        rejected_controls=len(controls), semantic_controls_bypassing_outer_pins=sum(c["bypassed_outer_source_or_owner_pins"] for c in controls),
        controls=controls, complete_synthetic_observed_domain_and_word_comparison=positive,
        complete_static_source_status=source["status"], synthetic_owner=m.identity(owner),
        all_sources_before=before, all_sources_after=after,
        synthetic_Owner_is_not_native_or_complete_original_Owner_qualification=True,
        original_7_native_cases_executed=False, native_executed=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("status", "rejected_controls", "semantic_controls_bypassing_outer_pins")}, sort_keys=True))


if __name__ == "__main__":
    main()
