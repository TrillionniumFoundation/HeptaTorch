"""Execute complete before/after HIA Owner selectors with explicit callees.

This covers selector scope, full result/call preservation outside the added low
F16 case, and validation dependence. Descriptor/graph results are explicit
inputs; this is not native tensor, Owner, or PyTorch qualification.
"""
import hashlib
import itertools
import json

MASK = (1 << 64) - 1

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def evaluate(vm, body, state):
    rank, dtype, requires, kind, view, valid, graph, descriptor = state
    memory = {10000: rank, 10576: dtype, 10032: requires,
              10040: kind, 10664: view}
    def external(name, arguments):
        if name == "rankn_previous_valid":
            assert arguments == ["s", 11]
            return valid
        if name == "dptr":
            assert arguments == ["s", 11]
            return 10000
        if name == "getw":
            assert arguments[0] == "s" and arguments[1] in memory
            return memory[arguments[1]]
        if name == "normalization_cast_graph_r46_v1":
            assert arguments == ["s", 11]
            return graph
        if name == "rankn_descriptor_valid":
            assert arguments == ["s", 11]
            return descriptor
        raise AssertionError((name, arguments))
    return vm.VM(body, external).run(["s", 11])

def oracle(state, updated):
    rank, dtype, requires, kind, view, valid, graph, descriptor = state
    if valid != 1:
        return 0
    selected_types = (5, 6, 7, 8, 13) if updated else (6, 7, 8, 13)
    if (rank <= 4 and dtype in selected_types and requires == 1
            and kind == 64162 and view == 0):
        return int(graph == 2)
    high = 4 < rank <= 64 and (5 <= dtype <= 8 or 13 <= dtype <= 17)
    if high:
        if requires == 0 and kind == 0 and view == 0:
            return descriptor
        half = dtype in (5, 6) and ((kind == 0 and view == 0)
                                   or (kind == 44 and view == 1))
        cast = kind == 43 and view == 0
        if requires == 1 and (half or cast):
            return int(graph == (2 if cast else 1))
        return 0
    plain_complex_half = (rank <= 4 and dtype == 13 and requires == 0
                          and kind == 0 and view == 0)
    return int(plain_complex_half and graph == 1)

def states():
    values = {(*row, 1, 2, 1) for row in itertools.product(
        (0, 1, 4, 5, 6, 64, 65, MASK), (*range(20), MASK),
        (0, 1, 2, MASK), (0, 6, 17, 43, 44, 64162, MASK), (0, 1, 2, MASK))}
    selected = {(rank, dtype, 1, 64162, 0)
                for rank in (0, 1, 4, 5)
                for dtype in (4, 5, 6, 7, 8, 9, 13)}
    selected.update((rank, 13, 0, 0, 0) for rank in (0, 4, 5))
    for rank, dtype, history in itertools.product(
            (5, 64, 65), (4, 5, 6, 7, 8, 13, 17, 18),
            ((0, 0, 0), (0, 43, 0), (1, 0, 0), (1, 44, 1),
             (1, 43, 0), (1, 43, 1), (2, 43, 0), (1, 44, 0),
             (1, 64162, 0), (1, 0, 1))):
        selected.add((rank, dtype, *history))
    values.update((*row, valid, graph, descriptor)
                  for row in selected
                  for valid, graph, descriptor in itertools.product(
                      (0, 1, 2, MASK), (0, 1, 2, 3, MASK), (0, 1, 2, MASK)))
    return sorted(values)

def verify(spec, vm, original_spec, original_model):
    assert len(spec["functions"]) == 1
    row = spec["functions"][0]
    before, after = row["whole_before"], row["whole_after"]
    assert row["name"] == "native_half_cast_fill_audit_r47_v1"
    assert pin(before) == row["before"] == dict(
        bytes=5886, sha256="8de6843f0af2ca8c7ac09f902a7c575cefdd6cb987d5512f81ccfc7c57ec7853")
    assert pin(after) == row["after"] == dict(
        bytes=5782, sha256="3e0f0834f5e279be6d7132d996cf35bdd78769e67c9132d089cec8b93f9efb3e")
    assert not spec["imports"] and not spec["relocations"] and not spec["new_functions"]
    high = "block high_scope("
    tail = "block cast_graph("
    assert before[before.index(high):] == after[after.index(high):]
    # Derive the exact new complete body from the unchanged R51 selector and
    # the original high-rank branch, not a textual claim about selected lines.
    original_row = original_spec["functions"][0]
    derived = original_row["whole_after"]
    edits = spec["provenance"]["high196_edits"]
    for edit in edits:
        assert derived.count(edit["before"]) == 1
        derived = derived.replace(edit["before"], edit["after"], 1)
    assert derived == after
    inverse = after
    for edit in reversed(edits):
        assert inverse.count(edit["after"]) == 1
        inverse = inverse.replace(edit["after"], edit["before"], 1)
    assert inverse == original_row["whole_after"]
    original_result = original_model.verify(original_spec, vm)
    records = []
    old_accepted = new_accepted = added = preserved = 0
    high_preserved = high_descriptor_returns = low_f16_added = 0
    for state in states():
        old = evaluate(vm, before, state)
        new = evaluate(vm, after, state)
        assert old["value"] == oracle(state, False), ("old", state, old)
        assert new["value"] == oracle(state, True), ("new", state, new)
        rank, dtype, requires, kind, view, valid, graph, descriptor = state
        added_scope = (valid == 1 and rank <= 4 and dtype == 5
                       and requires == 1 and kind == 64162 and view == 0)
        if not added_scope:
            assert old == new, ("outside added F16 scope", state, old, new)
            preserved += 1
        if old["value"] != new["value"]:
            assert added_scope and graph == 2 and old["value"] == 0 and new["value"] == 1
            assert new["calls"][-1] == ["normalization_cast_graph_r46_v1", ["s", 11]]
            added += 1
            low_f16_added += 1
        if rank > 4:
            assert old == new
            high_preserved += 1
        if new["calls"] and new["calls"][-1][0] == "rankn_descriptor_valid":
            assert new["value"] == descriptor
            high_descriptor_returns += 1
        old_accepted += int(old["value"] != 0)
        new_accepted += int(new["value"] != 0)
        records.append([list(state), old, new, added_scope])
    mutations = []
    def rejected(name, find, replacement, state):
        assert after.count(find) == 1, (name, find)
        changed = after.replace(find, replacement, 1)
        observed = evaluate(vm, changed, state)
        assert observed["value"] != oracle(state, True), (name, observed)
        mutations.append(dict(name=name, detected=True, state=list(state)))
    rejected("rank-limit-removed", "inline:bool = compare.le(rank,four)",
             'inline:bool = const() {"value":true}', (5, 5, 1, 64162, 0, 1, 2, 1))
    rejected("requires-grad-removed", "tracked:bool = compare.eq(requires,one_f)",
             'tracked:bool = const() {"value":true}', (1, 5, 0, 64162, 0, 1, 2, 1))
    rejected("kind-limit-removed", "cast:bool = compare.eq(kind,copy_kind)",
             'cast:bool = const() {"value":true}', (1, 5, 1, 17, 0, 1, 2, 1))
    rejected("view-limit-removed", "plain:bool = compare.eq(view,zero_f)",
             'plain:bool = const() {"value":true}', (1, 5, 1, 64162, 1, 1, 2, 1))
    rejected("live-header-validation-removed", "live:bool = compare.eq(valid,one)",
             'live:bool = const() {"value":true}', (1, 5, 1, 64162, 0, 0, 2, 1))
    rejected("full-graph-result-ignored", "okay:bool = compare.eq(complete,expected)",
             'okay:bool = const() {"value":true}', (1, 5, 1, 64162, 0, 1, 0, 1))
    rejected("cast-result-confused-with-leaf", 'cast_result:u64 = const() {"value":2}',
             'cast_result:u64 = const() {"value":1}', (1, 5, 1, 64162, 0, 1, 1, 1))
    rejected("dtype-lower-bound-broadened", 'first_cast_type:u64 = const() {"value":5}',
             'first_cast_type:u64 = const() {"value":4}', (1, 4, 1, 64162, 0, 1, 2, 1))
    rejected("dtype-upper-bound-broadened", 'last_cast_type:u64 = const() {"value":8}',
             'last_cast_type:u64 = const() {"value":9}', (1, 9, 1, 64162, 0, 1, 2, 1))
    rejected("f16-admission-removed", 'first_cast_type:u64 = const() {"value":5}',
             'first_cast_type:u64 = const() {"value":6}', (1, 5, 1, 64162, 0, 1, 2, 1))
    rejected("c128-admission-removed", 'last_cast_type:u64 = const() {"value":8}',
             'last_cast_type:u64 = const() {"value":7}', (1, 8, 1, 64162, 0, 1, 2, 1))
    rejected("complex-half-leaf-removed", 'cl_type:u64 = const() {"value":13}',
             'cl_type:u64 = const() {"value":12}', (1, 13, 0, 0, 0, 1, 1, 1))
    rejected("high-rank-bound-broadened", 'h_max:u64 = const() {"value":64}',
             'h_max:u64 = const() {"value":65}', (65, 5, 1, 43, 0, 1, 2, 1))
    rejected("high-rank-bound-narrowed", 'h_max:u64 = const() {"value":64}',
             'h_max:u64 = const() {"value":63}', (64, 5, 1, 43, 0, 1, 2, 1))
    rejected("high-cast-graph-result-changed", 'ht_two:u64 = const() {"value":2}',
             'ht_two:u64 = const() {"value":1}', (5, 5, 1, 43, 0, 1, 2, 1))
    rejected("high-named-view-flag-lost", "ht_view_named:bool = bool.and(ht_named,ht_named_flag)",
             'ht_view_named:bool = const() {"value":true}', (5, 5, 1, 44, 0, 1, 1, 1))
    raw = (json.dumps(records, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    return dict(
        schema="heptatorch.real344.live-owner-half-admission.model.v1",
        status="PASS_BOUNDED_COMPLETE_SELECTOR_AND_CALL_TRACE_MODEL_ONLY",
        states=len(records), old_accepted=old_accepted, new_accepted=new_accepted,
        new_accepted_states=added, low_f16_new_accepted=low_f16_added,
        preserved_complete_results_and_calls=preserved,
        high_rank_complete_results_and_calls_preserved=high_preserved,
        high_descriptor_raw_return_states=high_descriptor_returns,
        full_records=pin(raw), mutations=mutations,
        original_R51_model=original_result,
        high_branch_and_tail_byte_preserved=True,
        original_R51_after_whole_body_forward_and_inverse=True,
        compiler_executed=False, native_executed=False,
        native_Owner_validated=False, full_PyTorch_qualified=False), raw
