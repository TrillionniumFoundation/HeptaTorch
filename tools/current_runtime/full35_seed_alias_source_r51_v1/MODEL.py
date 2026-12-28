"""Bounded execution and exact replay of the reused upstream HIA edits.

Allocation, copying and Owner operations are explicit synthetic callees here.
Only native tests can qualify their actual storage/lifetime implementation.
"""
import hashlib
import itertools
import json
import types


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(name, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec"), result.__dict__)
    return result


def copy_run(vm, body, state):
    source, target, mode, rank, shape_rank, count, allocate, bind, copied = state
    memory = {10000: shape_rank, 20000: rank, 20008: count, 20016: 90000}
    strides = [3 * (index + 1) for index in range(min(rank, 4))]
    for index, stride in enumerate(strides):
        memory[20128 + 8 * index] = stride
    writes = {}

    def external(name, args):
        if name == "tensor_dtype":
            assert args[0] == "s" and args[1] in (11, 12)
            return target if args[1] == 11 else source
        if name == "dptr":
            assert args[0] == "s" and args[1] in (11, 12, 99)
            return {11: 10000, 12: 20000, 99: 30000}[args[1]]
        if name == "getw":
            assert args[0] == "s" and args[1] in memory
            return memory[args[1]]
        if name == "putw":
            assert args[0] == "s"
            writes[args[1]] = args[2]
            return 1
        if name == "normalization_cast_allocate_r46_v1":
            assert args == ["s", 11, target, 0, 1]
            return 99 if allocate else 0
        if name == "normalization_cast_copy_into_r46_v1":
            assert args[:3] == ["s", 99, 12]
            return copied
        if name == "typed_descriptor":
            assert args == ["s", rank, 10096, 0, 0, target]
            return 99 if allocate else 0
        if name == "bind_alias":
            assert args == ["s", 99, 12]
            return bind
        raise AssertionError((name, args))

    result = vm.VM(body, external).run(["s", 11, 12, mode])
    result["writes"] = writes
    return result


def alias_selected(state):
    source, target, mode, rank, shape_rank, count, _, _, _ = state
    real = mode == 3 and target == {7: 0, 8: 4}.get(source, -1)
    pair = target == source or real
    selected = (mode in (2, 3) and source in (7, 8) and pair
                and rank <= 4 and rank == shape_rank and (not real or count == 1))
    return selected, real


def capture_run(vm, body, state):
    rank, kind, layout, public, retained, binding = state
    memory = {10000: rank, 10040: kind, 20200: public}

    def external(name, args):
        if name == "dptr":
            return {11: 10000, 12: 20000}[args[1]]
        if name == "getw":
            return memory[args[1]]
        if name == "retained_enabled":
            assert args == ["s", 11]
            return retained
        if name == "gradient_binding":
            assert args == ["s", 11]
            return binding
        if name == "normalization_cast_copy_r46_v1":
            assert args == ["s", 11, 12, 0]
            return 99
        raise AssertionError((name, args))

    return vm.VM(body, external).run(["s", 11, 12, layout],
                                     {"g29", "existing", "done", "cast_ad_capture_kind"})


def block_run(vm, body, entry, values, external, stops):
    machine = vm.VM(body, external)
    machine.entry = entry
    return machine.run(values, stops)


def verify(spec, vm, upstream):
    rows = {row["name"]: row for row in spec["functions"]}
    assert len(rows) == 6 and spec["delta"] == dict(functions=0, blocks=11, instructions=128)
    for row in rows.values():
        assert pin(row["whole_before"]) == row["before"]
        assert pin(row["whole_after"]) == row["after"]
    for name, identity in spec["upstream"]["files"].items():
        assert pin((upstream / name).read_bytes()) == identity
    alias = module("_frozen_upstream_alias_recipe", upstream / "alias_edits.py")
    edits = module("_frozen_upstream_clear_recipe", upstream / "edits.py")
    rebuilt = {"normalization_cast_copy_r46_v1": alias.COPY_FUNCTION}
    for name, old, new in alias.EDITS:
        before = rows[name]["whole_before"].encode()
        assert before.count(old) == 1
        rebuilt[name] = before.replace(old, new, 1)
    name = "normalization_cast_backward_r46_v1"
    assert pin((upstream / "alias_edits_full35.py").read_bytes()) == spec["upstream_adapted_file"]
    adapted_alias = module("_full35_adapted_alias_recipe", upstream / "alias_edits_full35.py")
    rebuilt[name] = adapted_alias.backward_seed_storage(rows[name]["whole_before"].encode())
    assert "hhi_layout:u64 = select(hhi_leaf,v24,v26)" in rows[name]["whole_before"]
    assert "hhi_layout:u64 = select(hhi_leaf,v24,v26)" in rows[name]["whole_after"]
    clear = [row for row in edits.NATIVE_EDITS if row[0] == "complex_command_refusal_v1"]
    assert len(clear) == 1
    name, _, old, new = clear[0]
    before = rows[name]["whole_before"].encode()
    assert before.count(old) == 1
    rebuilt[name] = before.replace(old, new, 1)
    assert set(rebuilt) == set(rows)
    assert all(rebuilt[name] == rows[name]["whole_after"].encode() for name in rebuilt)

    old = rows["normalization_cast_copy_r46_v1"]["whole_before"]
    new = rows["normalization_cast_copy_r46_v1"]["whole_after"]
    states = {(*prefix, rank, shape_rank, count, 1, 1, 1)
              for prefix in itertools.product((0, 1, 4, 5, 6, 7, 8, 13, 17),
                                               (0, 1, 4, 5, 6, 7, 8, 13, 17),
                                               (0, 1, 2, 3, 4))
              for rank, shape_rank in ((0, 0), (1, 1), (4, 4), (5, 5), (1, 2))
              for count in (0, 1, 4)}
    states.update((source, target, mode, 1, 1, count, allocated, bound, copied)
                  for source, target, mode, count, allocated, bound, copied in itertools.product(
                      (7, 8), (0, 4, 7, 8), (0, 1, 2, 3), (1, 4), (0, 1), (0, 1), (0, 1)))
    records = []
    ordinary = aliases = 0
    for state in sorted(states):
        observed = copy_run(vm, new, state)
        selected, real = alias_selected(state)
        source, target, mode, rank, shape_rank, count, allocated, bound, copied = state
        expected = 99 if allocated and (bound if selected else copied) else 0
        assert observed["value"] == expected, (state, observed)
        if mode in (0, 1):
            assert observed == copy_run(vm, old, state), ("ordinary mode changed", state)
            ordinary += 1
        if selected and allocated and bound:
            expected_writes = {30016: 90000, 30576: target, 30064: 99, 30200: 0}
            expected_writes.update({30128 + 8 * index: 3 * (index + 1) * (2 if real else 1)
                                    for index in range(rank)})
            assert observed["writes"] == expected_writes
            aliases += 1
        else:
            assert not observed["writes"]
        calls = [call[0] for call in observed["calls"]]
        assert ("typed_descriptor" in calls) == selected
        assert ("bind_alias" in calls) == (selected and bool(allocated))
        if not selected and allocated:
            copy_call = [call for call in observed["calls"] if call[0] == "normalization_cast_copy_into_r46_v1"]
            assert copy_call[0][1][3] == (0 if mode in (2, 3) else mode)
        records.append([list(state), observed["value"], selected, observed["writes"]])

    capture = rows["normalization_cast_capture_r46_v1"]
    capture_states = adoption = 0
    for state in itertools.product((0, 4, 5), (0, 17, 64162), (0, 1, 2), (0, 1, 2), (0, 1), (0, 99)):
        before = capture_run(vm, capture["whole_before"], state)
        after = capture_run(vm, capture["whole_after"], state)
        rank, kind, layout, public, retained, binding = state
        adopt = rank <= 4 and kind == 0 and layout == 0 and public == 0 and binding == 0
        if adopt:
            assert before["reached"] == after["reached"] == "g29"
            assert before["arguments"][-1] == 99 and after["arguments"][-1] == 12
            assert not any(call[0] == "normalization_cast_copy_r46_v1" for call in after["calls"])
            adoption += 1
        else:
            assert {key: value for key, value in before.items() if key != "calls"} == {
                key: value for key, value in after.items() if key != "calls"}
        capture_states += 1

    clear_body = rows["complex_command_refusal_v1"]["whole_after"]
    clear_states = 0
    for opcode, gradient, allowed in itertools.product((4, 57, 90, 91, 92, 93, 94, 108), (0, 11, (1 << 64) - 1), (False, True)):
        def external(name, args):
            assert name == "getr" and args == ["r", 10016]
            return gradient
        result = block_run(vm, clear_body, "original_view_selection",
                           ["r", "o", "s", 10000, 0, opcode, 0, 0, 11, allowed], external,
                           {"cast_query_bound", "view_source", "reject"})
        expected = "cast_query_bound" if opcode == 92 and gradient == 0 else ("view_source" if allowed else "reject")
        assert result["reached"] == expected
        clear_states += 1

    backward = rows["normalization_cast_backward_r46_v1"]["whole_after"]
    capture_layout_states = 0
    for dtype, kind, layout, origin in itertools.product((0, 4, 5, 6, 7, 8, 13), (0, 17, 64162), (0, 1, 2), (0, 123, 456)):
        expected_layout = 1 if dtype in (7, 8) and kind == 0 and origin == 123 else layout
        def external(name, args):
            if name == "tensor_dtype":
                assert args == ["s", 11]
                return dtype
            if name == "dptr":
                assert args == ["s", 12]
                return 20000
            if name == "getw":
                assert args == ["s", 20216]
                return 123
            assert name == "normalization_cast_capture_r46_v1" and args == ["s", 11, 12, expected_layout]
            return 1
        result = block_run(vm, backward, "interop_capture", ["s", 11, 1, 15, 12, 20, layout, kind, origin], external, {"g53"})
        assert result["reached"] == "g53" and result["arguments"][-1] == origin
        capture_layout_states += 1

    mutations = []
    def reject_copy(name, find, replacement, state):
        assert new.count(find) == 1
        mutant = new.replace(find, replacement, 1)
        assert copy_run(vm, mutant, state) != copy_run(vm, new, state), name
        mutations.append(dict(name=name, detected=True))
    reject_copy("ordinary-mode-one-misclassified", 'alias_two:u64 = const() {"value":2}',
                'alias_two:u64 = const() {"value":1}', (7, 7, 1, 1, 1, 4, 1, 1, 1))
    reject_copy("real-component-nonscalar-admitted", "as_scalar:bool = compare.eq(as_count,as_one)",
                'as_scalar:bool = const() {"value":true}', (7, 0, 3, 1, 1, 4, 1, 1, 1))
    reject_copy("mismatched-rank-admitted", "as_same_rank:bool = compare.eq(as_rank,as_shape_rank)",
                'as_same_rank:bool = const() {"value":true}', (7, 7, 2, 1, 2, 4, 1, 1, 1))
    reject_copy("private-gradient-flag-lost", "af_private:u64 = call(af_s,af_public_at,af_zero)",
                "af_private:u64 = call(af_s,af_public_at,af_output)", (7, 7, 2, 1, 1, 4, 1, 1, 1))
    reject_copy("component-stride-scale-lost", "af_scale:u64 = select(af_real,af_two,af_one)",
                "af_scale:u64 = select(af_real,af_one,af_one)", (7, 0, 3, 1, 1, 1, 1, 1, 1))
    mutant = capture["whole_after"].replace("adopt_private:bool = compare.eq(adopt_public,adopt_zero)",
                                           'adopt_private:bool = const() {"value":true}', 1)
    state = (1, 0, 0, 1, 0, 0)
    assert capture_run(vm, mutant, state) != capture_run(vm, capture["whole_after"], state)
    mutations.append(dict(name="public-gradient-adoption", detected=True))
    return dict(schema="heptatorch.complex-seed-alias.bounded-model.v1",
                status="PASS_REUSED_UPSTREAM_ALIAS_BOUNDED_MODEL_ONLY", exact_upstream_function_replays=5, explicitly_adapted_upstream_function_replays=1, highrank_initial_layout_preserved=True,
                copy_states=len(states), ordinary_modes_complete_trace_preserved=ordinary,
                synthetic_aliases=aliases, capture_states=capture_states, private_first_leaf_adoptions=adoption,
                clear_dispatch_states=clear_states, public_seed_capture_layout_states=capture_layout_states,
                copy_records_sha256=hashlib.sha256(json.dumps(records, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                mutations=mutations, native_executed=False, native_Owner_validated=False,
                external_predicates="Synthetic descriptors, allocation/binding/copy results; bounded block entries for clear dispatch and public-seed capture.")
