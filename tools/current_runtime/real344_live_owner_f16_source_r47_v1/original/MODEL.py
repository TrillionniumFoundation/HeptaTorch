"""Bounded execution of the complete audit selector, with explicit callees.

This proves selector scope and full-validation dependence. The graph predicate
is an explicit input, not a claim to execute native Owner validation.
"""
import hashlib
import itertools
import json


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def evaluate(vm, body, state):
    rank, dtype, requires, kind, view, valid, graph = state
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
        raise AssertionError((name, arguments))

    return vm.VM(body, external).run(["s", 11])


def oracle(state, updated):
    rank, dtype, requires, kind, view, valid, graph = state
    if valid != 1:
        return 0
    selected_types = (5, 6, 7, 8, 13) if updated else (6, 13)
    cast = (rank <= 4 and dtype in selected_types and requires == 1
            and kind == 64162 and view == 0)
    plain_complex_half = (rank <= 4 and dtype == 13 and requires == 0
                          and kind == 0 and view == 0)
    return int((cast and graph == 2) or (plain_complex_half and graph == 1))


def verify(spec, vm):
    assert len(spec["functions"]) == 1
    row = spec["functions"][0]
    assert row["name"] == "native_half_cast_fill_audit_r47_v1"
    before, after = row["whole_before"], row["whole_after"]
    assert pin(before) == row["before"] and pin(after) == row["after"]
    assert row["before"]["sha256"] == "abeffab95b11238932dc68918e1150f261d1402d8965d38640b781c9e08a8340"
    assert row["after"]["sha256"] == "417aebb470d6f874808a035fdafafca720715c4365b2d5f2f2423cb526eec828"
    assert not spec["imports"] and not spec["relocations"]
    maximum = (1 << 64) - 1
    states = {
        (*values, 1, 2)
        for values in itertools.product(
            (0, 1, 4, 5, 64, maximum), (*range(20), maximum),
            (0, 1, 2, maximum), (0, 6, 17, 43, 64162, maximum),
            (0, 1, 2, maximum))
    }
    states.update(itertools.product(
        (0, 4, 5), (5, 6, 7, 8, 13), (0, 1, 2),
        (0, 64162), (0, 1), (0, 1, 2), (0, 1, 2, 3)))
    records = []
    preserved = added = old_accepted = new_accepted = 0
    for state in sorted(states):
        old = evaluate(vm, before, state)
        new = evaluate(vm, after, state)
        assert old["value"] == oracle(state, False), (state, old)
        assert new["value"] == oracle(state, True), (state, new)
        rank, dtype, requires, kind, view, valid, graph = state
        added_scope = (valid == 1 and rank <= 4 and dtype in (5, 7, 8)
                       and requires == 1 and kind == 64162 and view == 0)
        if not added_scope:
            assert old == new, ("outside new scope changed", state, old, new)
            preserved += 1
        if old["value"] != new["value"]:
            assert added_scope and graph == 2 and old["value"] == 0 and new["value"] == 1
            added += 1
        if new["value"]:
            expected = 1 if dtype == 13 and kind == 0 else 2
            assert graph == expected
            assert new["calls"][-1] == ["normalization_cast_graph_r46_v1", ["s", 11]]
        old_accepted += old["value"]
        new_accepted += new["value"]
        records.append([list(state), old["value"], new["value"], added_scope])
    mutations = []

    def rejected(name, find, replacement, state):
        assert after.count(find) == 1
        changed = after.replace(find, replacement, 1)
        assert evaluate(vm, changed, state)["value"] != oracle(state, True), name
        mutations.append(dict(name=name, detected=True, state=list(state)))

    rejected("rank-limit-removed", "inline:bool = compare.le(rank,four)",
             'inline:bool = const() {"value":true}', (5, 7, 1, 64162, 0, 1, 2))
    rejected("requires-grad-removed", "tracked:bool = compare.eq(requires,one_f)",
             'tracked:bool = const() {"value":true}', (1, 7, 0, 64162, 0, 1, 2))
    rejected("kind-limit-removed", "cast:bool = compare.eq(kind,copy_kind)",
             'cast:bool = const() {"value":true}', (1, 7, 1, 17, 0, 1, 2))
    rejected("view-limit-removed", "plain:bool = compare.eq(view,zero_f)",
             'plain:bool = const() {"value":true}', (1, 7, 1, 64162, 1, 1, 2))
    rejected("live-header-validation-removed", "live:bool = compare.eq(valid,one)",
             'live:bool = const() {"value":true}', (1, 7, 1, 64162, 0, 0, 2))
    rejected("full-graph-result-ignored", "okay:bool = compare.eq(complete,expected)",
             'okay:bool = const() {"value":true}', (1, 7, 1, 64162, 0, 1, 0))
    rejected("cast-graph-confused-with-plain-leaf", 'cast_result:u64 = const() {"value":2}',
             'cast_result:u64 = const() {"value":1}', (1, 7, 1, 64162, 0, 1, 1))
    rejected("dtype-lower-bound-broadened", 'first_cast_type:u64 = const() {"value":5}',
             'first_cast_type:u64 = const() {"value":4}', (1, 4, 1, 64162, 0, 1, 2))
    rejected("dtype-upper-bound-broadened", 'last_cast_type:u64 = const() {"value":8}',
             'last_cast_type:u64 = const() {"value":9}', (1, 9, 1, 64162, 0, 1, 2))
    rejected("legacy-complex-half-leaf-removed", 'cl_type:u64 = const() {"value":13}',
             'cl_type:u64 = const() {"value":12}', (1, 13, 0, 0, 0, 1, 1))
    return dict(
        schema="heptatorch.cast-live-owner.bounded-model.v1",
        status="PASS_BOUNDED_AUDIT_SELECTOR_MODEL_ONLY",
        states=len(states), preserved_complete_results_and_calls=preserved,
        new_accepted_states=added, old_accepted=old_accepted,
        new_accepted=new_accepted,
        records_sha256=hashlib.sha256(json.dumps(records, separators=(",", ":")).encode()).hexdigest(),
        mutations=mutations, complete_graph_call_retained=True,
        external_predicates="Explicit bounded descriptor reads, prior-valid result, and complete normalization graph result.",
        native_executed=False, compiler_executed=False,
        native_Owner_validated=False, full_PyTorch_qualified=False)
