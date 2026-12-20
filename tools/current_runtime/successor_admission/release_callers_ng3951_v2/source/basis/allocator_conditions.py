"""Conditional allocator induction from complete NG3951 source functions.

The legal prior-state invariant is an explicit hypothesis.  Neither a header
check nor a finite collection of observed owners is substituted for it.
"""
import copy
import hashlib
import json
import address_word_derivation as E
import allocator_loop_derivation as L
import object_address_conditions as O

C, add, sub, mul = E.constant, E.add, E.subtract, E.multiply
need = E.need
MAX_POOL = 1 << 30
MAX_SLOTS = 65536
MAX_GENERATION = (1 << 32) - 1


def bounded(name, lo, hi, tp="u64"):
    return E.V(tp, ("var", name), lo, hi)


def physical(offset):
    return add(C(E.H), offset)


def free_base(slots):
    return add(C(128), mul(slots, C(512)))


def data_base(slots):
    return add(C(144), mul(slots, C(552)))


def free_row(slots, index):
    return add(free_base(slots), mul(index, C(16)))


def slot_row(slots, family, index):
    return add(C(128), mul(sub(add(mul(sub(family, C(1)), slots), index), C(1)), C(64)))


def align(length):
    return E.bit_and(add(length, C(15)), C(E.MAX - 15))


def opaque(name, args, lo=0, hi=E.MAX):
    return E.V("u64", (name, tuple(a.term for a in args)), lo, hi)


class Summaries:
    """Only contracts whose full sources are separately discharged below."""
    def __call__(self, name, args, memory):
        if name == "so_uget":
            return memory.read(args[0], physical(args[1]))
        if name == "getw":
            # This summary is used only for physical untagged header words.
            need(E.is_constant(args[1]) and args[1].term[1] < E.T,
                 "no unproved tagged getw summary")
            return memory.read(args[0], args[1])
        if name in ("so_uput", "putw"):
            owner, offset, value = args
            if name == "putw":
                need(E.is_constant(offset) and offset.term[1] < E.T,
                     "only actual physical header putw")
            address = physical(offset) if name == "so_uput" else offset
            memory.write(owner, address, C(8), ("word", value.term), name)
            return C(0) if name == "so_uput" else value
        if name == "so_fill_range":
            owner, offset, length, value = args
            memory.write(owner, physical(offset), length, ("fill", E.cast(value, "u8").term), name)
            return C(0)
        if name == "so_align16":
            return align(args[0])
        if name == "so_slot_at":
            owner, family, index = args
            slots = memory.read(owner, physical(C(16)))
            return slot_row(slots, family, index)
        if name == "so_handle":
            return opaque("handle", args)
        if name == "so_extent_remove":
            owner, index = args
            slots = memory.read(owner, physical(C(16)))
            count = memory.read(owner, physical(C(32)))
            # This is a proved enclosing footprint, not a claim that every
            # byte in it is unconditionally written by the callee.
            memory.write(owner, physical(free_row(slots, index)), mul(sub(count, index), C(16)),
                         ("delete_extent_suffix", index.term, count.term),
                         "so_extent_remove:proved-enclosing-footprint")
            memory.write(owner, physical(C(32)), C(8), ("word", sub(count, C(1)).term),
                         "so_extent_remove:proved-count-postword")
            return C(0)
        if name in ("so_slot_available", "so_extent_room"):
            return opaque(name, args, 0, 1)
        if name == "storagegrowth3845_increment":
            return opaque(name, args)
        if name == "terror":
            memory.write(args[0], C(0), C(8), ("conditional-error-word", args[1].term),
                         "terror:proved-conditional-enclosing-footprint")
            return C(0)
        if name == "so_state_size":
            return opaque(name, args)
        if name == "object_size":
            return add(C(E.H), opaque("so_state_size", args))
        if name == "so_state_init":
            owner, slots, pool = args
            for offset, value in [(C(0), C(3616476577615795272)), (C(8), C(2)),
                                  (C(16), slots), (C(24), pool), (C(32), C(1)),
                                  (C(48), C(1)), (free_base(slots), C(0)),
                                  (add(free_base(slots), C(8)), pool)]:
                self("so_uput", (owner, offset, value), memory)
            return C(0)
        raise ValueError("no admitted callee summary: " + name)


SUMMARY = Summaries()


class Specification:
    def __init__(self, initial=(), guards=()):
        self.memory = L.Memory(initial)
        self.events = []
        self.guards = list(guards)

    def call(self, name, *args):
        result = SUMMARY(name, tuple(args), self.memory)
        self.events.append({"callee": name, "arguments": tuple(args), "result": result})
        return result

    def branch(self, condition, truth):
        if not any(L.normal(g) == L.normal(condition.term) and t == truth for g, t in self.guards):
            self.guards.append((condition.term, truth))

    def end(self, value=None, target=None, arguments=()):
        result = {"kind": "return" if target is None else "cut", "guards": list(self.guards),
                  "events": list(self.events), "writes": list(self.memory.writes)}
        if target is None:
            result["value"] = value
        else:
            result.update(target=target, arguments=tuple(arguments))
        return result


def base_symbols():
    return {"w": E.variable("owner", "mutbuf"),
            "S": bounded("slots", 4, MAX_SLOTS), "P": bounded("pool", 16, MAX_POOL),
            "F": bounded("free_count", 0, MAX_SLOTS + 1),
            "I": bounded("index", 0, MAX_SLOTS + 1),
            "N": bounded("request", 0, MAX_POOL),
            "A": bounded("aligned_request", 16, MAX_POOL),
            "K": bounded("family", 1, 8), "Q": bounded("free_offset", 0, MAX_POOL),
            "Z": bounded("free_length", 16, MAX_POOL),
            "G": bounded("generation", 0, E.MAX), "LIVE": bounded("live_word", 0, E.MAX)}


def run_core(bodies):
    sig = L.callsignatures(bodies)
    sy = base_symbols()
    w, S, P, F, I, N, A, K, Q, Z, G, LIVE = (sy[n] for n in
        ("w", "S", "P", "F", "I", "N", "A", "K", "Q", "Z", "G", "LIVE"))
    B = free_base(S)
    row = free_row(S, I)
    slot = slot_row(S, K, I)
    initial = [(w, physical(C(16)), S), (w, physical(C(24)), P),
               (w, physical(C(32)), F), (w, physical(row), Q),
               (w, physical(add(row, C(8))), Z),
               (w, physical(slot), G), (w, physical(add(slot, C(8))), LIVE)]
    rows = {}

    def check(label, function, args, expected, start=None, cuts=(), bindings=initial):
        actual = L.segment(bodies[function], args, sig, SUMMARY, start=start, cuts=cuts, initial=bindings)
        L.match(actual, expected, label)
        rows[label] = actual
        return actual

    # Source equations of the straight-line helpers (including checked shifts).
    for name, args, expected, bindings in [
        ("so_align16", [N], align(N), []),
        ("so_slot_at", [w, K, I], slot, initial),
    ]:
        sp = Specification(bindings)
        if name == "so_slot_at":
            sp.call("so_uget", w, C(16))
        check(name, name, args, [sp.end(expected)], bindings=bindings)
    generation = bounded("admitted_generation", 1, MAX_GENERATION)
    handle_index = bounded("admitted_index", 1, MAX_SLOTS)
    handle = E.bit_or(E.bit_or(E.shift(generation, C(32), left=True),
                              E.shift(K, C(24), left=True)), handle_index)
    check("so_handle", "so_handle", [K, handle_index, generation],
          [Specification().end(handle)], bindings=[])

    # Allocate/remove and read-only room search share the same bounded list.
    for name in ("so_extent_room", "so_extent_allocate"):
        zero = Specification(initial)
        zero.branch(E.compare("eq", N, C(0)), True)
        nonzero = Specification(initial)
        nonzero.branch(E.compare("eq", N, C(0)), False)
        aligned = nonzero.call("so_align16", N)
        nonzero.call("so_uget", w, C(16))
        check(name + ":entry", name, [w, N],
              [zero.end(C(1)), nonzero.end(target="b3", arguments=[w, aligned, B, C(0)])], cuts=["b3"])
        outcomes = []
        exhausted = Specification(initial)
        exhausted.call("so_uget", w, C(32))
        exhausted.branch(E.compare("lt", I, F), False)
        outcomes.append(exhausted.end(C(0)))
        skip = Specification(initial)
        skip.call("so_uget", w, C(32))
        skip.branch(E.compare("lt", I, F), True)
        skip.call("so_uget", w, add(row, C(8)))
        skip.branch(E.compare("ge", Z, A), False)
        outcomes.append(skip.end(target="b3", arguments=[w, A, B, add(I, C(1))]))
        selected = Specification(initial)
        selected.call("so_uget", w, C(32))
        selected.branch(E.compare("lt", I, F), True)
        selected.call("so_uget", w, add(row, C(8)))
        selected.branch(E.compare("ge", Z, A), True)
        if name == "so_extent_room":
            outcomes.append(selected.end(C(1)))
        else:
            selected.call("so_uget", w, row)
            exact, partial = copy.deepcopy(selected), copy.deepcopy(selected)
            exact.branch(E.compare("eq", Z, A), True)
            exact.call("so_extent_remove", w, I)
            outcomes.append(exact.end(add(Q, C(1))))
            partial.branch(E.compare("eq", Z, A), False)
            partial.call("so_uput", w, row, add(Q, A))
            partial.call("so_uput", w, add(row, C(8)), sub(Z, A))
            outcomes.append(partial.end(add(Q, C(1))))
        check(name + ":iteration", name, [w, A, B, I], outcomes, start="b3", cuts=["b3"])

    remove_entry = Specification(initial)
    remove_entry.call("so_uget", w, C(16))
    remove_entry.call("so_uget", w, C(32))
    check("so_extent_remove:entry", "so_extent_remove", [w, I],
          [remove_entry.end(target="b1", arguments=[w, B, F, I])], cuts=["b1"])
    successor = free_row(S, add(I, C(1)))
    next_q, next_z = bounded("next_offset", 0, MAX_POOL), bounded("next_length", 16, MAX_POOL)
    remove_initial = initial + [(w, physical(successor), next_q),
                               (w, physical(add(successor, C(8))), next_z)]
    advance = Specification(remove_initial)
    advance.branch(E.compare("lt", add(I, C(1)), F), True)
    advance.call("so_uget", w, successor)
    advance.call("so_uput", w, row, next_q)
    # The second source read follows a destination write. Memory.read requires
    # the complete intervals to be disjoint; it does not assume a pure epoch.
    read_length = advance.call("so_uget", w, add(successor, C(8)))
    need(L.same(read_length, next_z), "proved source/destination separation for second copied word")
    advance.call("so_uput", w, add(row, C(8)), next_z)
    finish = Specification(remove_initial)
    finish.branch(E.compare("lt", add(I, C(1)), F), False)
    finish.call("so_fill_range", w, free_row(S, sub(F, C(1))), C(16), C(0))
    finish.call("so_uput", w, C(32), sub(F, C(1)))
    check("so_extent_remove:iteration", "so_extent_remove", [w, B, F, I],
          [advance.end(target="b1", arguments=[w, B, F, add(I, C(1))]), finish.end(C(0))],
          start="b1", cuts=["b1"], bindings=remove_initial)

    for name in ("so_slot_available", "so_slot_new"):
        check(name + ":entry", name, [w, K],
              [Specification(initial).end(target="b1", arguments=[w, K, C(1)])], cuts=["b1"])
        outcomes = []
        exhausted = Specification(initial)
        exhausted.call("so_uget", w, C(16))
        exhausted.branch(E.compare("le", I, S), False)
        outcomes.append(exhausted.end(C(0)))
        before = Specification(initial)
        before.call("so_uget", w, C(16))
        before.branch(E.compare("le", I, S), True)
        before.call("so_slot_at", w, K, I)
        before.call("so_uget", w, add(slot, C(8)))
        occupied = copy.deepcopy(before)
        occupied.branch(E.compare("eq", LIVE, C(0)), False)
        outcomes.append(occupied.end(target="b1", arguments=[w, K, add(I, C(1))]))
        vacant = copy.deepcopy(before)
        vacant.branch(E.compare("eq", LIVE, C(0)), True)
        vacant.call("so_uget", w, slot)
        exhausted_generation = copy.deepcopy(vacant)
        exhausted_generation.branch(E.compare("lt", G, C(MAX_GENERATION)), False)
        outcomes.append(exhausted_generation.end(target="b1", arguments=[w, K, add(I, C(1))]))
        selected = copy.deepcopy(vacant)
        selected.branch(E.compare("lt", G, C(MAX_GENERATION)), True)
        if name == "so_slot_available":
            outcomes.append(selected.end(C(1)))
        else:
            reread = selected.call("so_uget", w, slot)
            need(L.same(reread, G), "second generation read has no intervening write")
            incremented = add(G, C(1))
            selected.call("so_fill_range", w, slot, C(64), C(0))
            selected.call("so_uput", w, slot, incremented)
            selected.call("so_uput", w, add(slot, C(8)), C(1))
            result = selected.call("so_handle", K, I, incremented)
            outcomes.append(selected.end(result))
        check(name + ":iteration", name, [w, K, I], outcomes, start="b1", cuts=["b1"])

    # Prove complete coverage: a cutpoint is a new mathematical induction
    # obligation, never a skipped block or unexplored possible effect.
    coverage = {}
    for name in ("so_extent_allocate", "so_extent_remove", "so_extent_room",
                 "so_slot_new", "so_slot_available"):
        _, _, _, blocks = E.parse(bodies[name])
        expected = {(label, i) for label, (_, lines) in blocks.items() for i in range(len(lines))}
        actual = set()
        for label in (name + ":entry", name + ":iteration"):
            actual.update(tuple(x) for x in rows[label]["visited"])
        need(actual == expected, "every complete loop-body source instruction covered " + name)
        coverage[name] = {"instructions": len(expected), "all_covered": True,
                          "induction_cutpoint": "b3" if name in ("so_extent_allocate", "so_extent_room") else "b1"}
    return {"segments": rows, "whole_loop_coverage": coverage}


def source_inverse(current, previous):
    shared = set(current) & set(previous)
    changed = {name for name in shared if current[name] != previous[name]}
    need(changed == {"storage_capacity"}, "complete source inverse changed population")
    old = b'  v114:u64 = call(v102) {"function":"so_align16"}\n'
    new = (b'  aligned114:u64 = call(v102) {"function":"so_align16"}\n'
           b'  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n')
    need(current["storage_capacity"].count(new) == previous["storage_capacity"].count(old) == 1,
         "unique complete capacity source replacement")
    need(current["storage_capacity"].replace(new, old) == previous["storage_capacity"],
         "full capacity inverse including all untouched instructions")
    need(set(current) - set(previous) == {"storagegrowth3845_increment"}, "only actual new helper")
    return {"unchanged_complete_functions": sorted(shared - changed),
            "changed_complete_functions": sorted(changed),
            "new_complete_functions": ["storagegrowth3845_increment"],
            "storage_capacity_inverse": {"old": old.decode(), "new": new.decode(),
                                         "whole_function_recovered": True}}


def readonly_closure(bodies):
    roots = ("so_slot_available", "so_extent_room", "so_slot_at", "so_slot_lookup", "so_align16",
             "storagegrowth3845_increment", "so_state_header")
    # so_uget is the fully derived eight-byte primitive; every other function
    # here is parsed, and every actual callee is recursively included.
    primitive = {"so_uget"}
    allowed = {"const", "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.cast",
               "int.shl.checked", "int.shr.checked", "bit.and", "bit.or",
               "bool.and", "bool.or", "select", "buffer.len"}
    seen, queue, rows = set(), list(roots), []
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen.add(name)
        if name in primitive:
            rows.append({"name": name, "basis": "complete primitive byte-load derivation",
                         "sha256": hashlib.sha256(bodies[name]).hexdigest()})
            continue
        _, _, _, blocks = E.parse(bodies[name])
        calls, operations = set(), set()
        L.validate(bodies[name], L.callsignatures(bodies))
        for _, lines in blocks.values():
            for line in lines:
                m = E.ASSIGN.fullmatch(line)
                if m is None:
                    continue  # validate already covered each typed terminator.
                op = m[2]
                if op == "call":
                    callee = json.loads(m[4])["function"]
                    need(callee in bodies, "readonly closure has no missing definition")
                    calls.add(callee)
                    queue.append(callee)
                else:
                    need(op in allowed or op.startswith("compare."),
                         "no unrecognized effect in complete readonly closure")
                    operations.add(op)
        rows.append({"name": name, "sha256": hashlib.sha256(bodies[name]).hexdigest(),
                     "calls": sorted(calls), "intrinsics": sorted(operations),
                     "whole_source_readonly": True})
    return {"roots": list(roots), "complete_closure": sorted(rows, key=lambda row: row["name"]),
            "unknown_effects_accepted": False}


def run_initialization(bodies):
    sig = L.callsignatures(bodies)
    sy = base_symbols()
    w, S, P = (sy[n] for n in ("w", "S", "P"))
    rows = {}
    sp = Specification()
    for offset, value in [(C(0), C(3616476577615795272)), (C(8), C(2)),
                          (C(16), S), (C(24), P), (C(32), C(1)), (C(48), C(1)),
                          (free_base(S), C(0)), (add(free_base(S), C(8)), P)]:
        sp.call("so_uput", w, offset, value)
    result = L.segment(bodies["so_state_init"], [w, S, P], sig, SUMMARY)
    L.match(result, [sp.end(C(0))], "complete state initialization writes")
    rows["so_state_init"] = result

    code, status = bounded("error_code", 0, E.MAX), bounded("previous_status", 0, E.MAX)
    bindings = [(w, C(0), status)]
    expected = []
    for clear in (True, False):
        branch = Specification(bindings)
        branch.call("getw", w, C(0))
        branch.branch(E.compare("eq", status, C(0)), clear)
        if clear:
            branch.call("putw", w, C(0), code)
        expected.append(branch.end(C(0)))
    result = L.segment(bodies["terror"], [w, code], sig, SUMMARY, initial=bindings)
    L.match(result, expected, "complete error helper returns zero and touches only status")
    rows["terror"] = result

    length = E.V("usize", ("length", w.term), 0, E.MAX)
    bytes64 = E.cast(length, "u64")
    expected = []
    for mismatch in (True, False):
        branch = Specification()
        branch.events.append({"intrinsic": "buffer.len", "arguments": (w,), "result": length})
        size = branch.call("so_state_size", S, P)
        branch.branch(E.compare("ne", bytes64, add(C(E.H), size)), mismatch)
        if mismatch:
            expected.append(branch.end(C(0)))
            continue
        branch.events.append({"intrinsic": "buffer.len", "arguments": (w,), "result": length})
        fill_args = (w, E.cast(C(0), "usize"), E.cast(bytes64, "usize"), E.cast(C(0), "u8"))
        branch.memory.write(w, C(0), bytes64, ("fill", fill_args[3].term), "buffer.fill_range")
        branch.events.append({"intrinsic": "buffer.fill_range", "arguments": fill_args})
        branch.call("so_state_init", w, S, P)
        branch.call("putw", w, C(8), C(1))
        branch.call("putw", w, C(64), C(3616483195992888392))
        expected.append(branch.end(C(1)))
    result = L.segment(bodies["init_state"], [w, S, P], sig, SUMMARY)
    L.match(result, expected, "complete whole-buffer initialization")
    rows["init_state"] = result
    return {"segments": rows, "base_case": {
        "premise": "so_state_size(S,P) != 0 and exact live owner length H+so_state_size(S,P)",
        "all_slot_rows_initially_zero": True,
        "free_count": 1, "sole_free_extent": ["0", "P"],
        "initial_live_allocated_extents": [],
        "init_return_one_alone_does_not_admit_capacity": True,
        "S_is_set_here_not_preserved_from_prior_buffer": True}}


def run_growth(bodies):
    sig = L.callsignatures(bodies)
    sy = base_symbols()
    w, S, P, F, I, Q, Z = (sy[n] for n in ("w", "S", "P", "F", "I", "Q", "Z"))
    request = bounded("positive_aligned_request", 1, MAX_POOL)
    previous_end = bounded("previous_end", 0, MAX_POOL)
    tail = bounded("previous_tail", 0, MAX_POOL)
    B = free_base(S)
    row = free_row(S, I)
    initial = [(w, physical(C(16)), S), (w, physical(C(24)), P),
               (w, physical(C(32)), F), (w, physical(row), Q),
               (w, physical(add(row, C(8))), Z)]
    entry = L.segment(bodies["storagegrowth3845_increment"], [w, request, P], sig, SUMMARY,
                      cuts=["loop"], initial=initial)
    iteration = L.segment(bodies["storagegrowth3845_increment"],
                          [w, request, P, F, B, I, previous_end, tail], sig, SUMMARY,
                          start="loop", cuts=["loop"], initial=initial)
    return_kinds = []
    for label, report in (("entry", entry), ("iteration", iteration)):
        for path in report["paths"]:
            need(not path["writes"], "new growth helper is actually read-only")
            if path["kind"] == "cut":
                values = path["arguments"]
                if label == "entry":
                    expected = [w, request, P, F, B, C(0), C(0), C(0)]
                else:
                    end = add(Q, Z)
                    expected = [w, request, P, F, B, add(I, C(1)), end,
                                E.select(E.compare("eq", end, P), Z, tail)]
                need(path["target"] == "loop" and len(values) == len(expected)
                     and all(L.same(a, b) for a, b in zip(values, expected)),
                     "whole growth-loop request/state propagation")
                continue
            if L.same(path["value"], request):
                return_kinds.append({"segment": label, "kind": "unchanged positive request"})
            else:
                need(label == "iteration" and L.same(path["value"], sub(request, tail)),
                     "only guarded request-minus-tail alternate return")
                guard = L.normal(E.compare("gt", request, tail).term)
                need(any(L.normal(g) == guard and t is True for g, t in path["guards"]),
                     "strict subtraction guard before positive alternate return")
                return_kinds.append({"segment": label, "kind": "strictly positive guarded difference"})
    _, _, _, blocks = E.parse(bodies["storagegrowth3845_increment"])
    all_instructions = {(name, i) for name, (_, lines) in blocks.items() for i in range(len(lines))}
    actual = set(tuple(x) for x in entry["visited"] + iteration["visited"])
    need(actual == all_instructions, "complete new growth helper covered, no hidden return/effect")
    return {"entry": entry, "iteration": iteration, "return_derivations": return_kinds,
            "complete_instructions": len(all_instructions),
            "contract": "For positive request R, every completed return r obeys 0<r<=R; request origin is unchanged on every backedge.",
            "old_new_equality_claimed": False,
            "termination_domain": "S in [4,65536], F<=S+1, legal owner; iteration index increments below F. Invalid checked geometry falls back to R.",
            "body_readonly_closure_required": True}


def has_guard(path, condition, truth):
    key = L.normal(condition.term)
    return any(L.normal(g) == key and t is truth for g, t in path["guards"])


def run_capacity(bodies):
    sig = L.callsignatures(bodies)
    sy = base_symbols()
    w, S, P = (sy[n] for n in ("w", "S", "P"))
    # The upper bound is a conclusion of this complete function, not an
    # imported allocator premise disguised as its own proof.
    N = bounded("request", 0, E.MAX)
    family = bounded("optional_family", 0, 8)
    initial = [(w, physical(C(16)), S), (w, physical(C(24)), P)]
    entry = L.segment(bodies["storage_capacity"], [w, family, N], sig, SUMMARY,
                      cuts=["b16"], initial=initial)
    increment = bounded("positive_increment", 1, MAX_POOL)
    slot_hint = bounded("slot_hint", 4, 2 * MAX_SLOTS)
    pool_hint = bounded("pool_hint", 16, 2 * MAX_POOL)
    iteration = L.segment(bodies["storage_capacity"],
                          [w, increment, S, P, slot_hint, pool_hint], sig, SUMMARY,
                          start="b16", cuts=["b16"], initial=initial)
    room = opaque("so_extent_room", [w, N], 0, 1)
    available = opaque("so_slot_available", [w, family], 0, 1)
    conclusions = []
    for label, report in (("entry", entry), ("iteration", iteration)):
        for number, path in enumerate(report["paths"]):
            for write in path["writes"]:
                need(L.same(write["owner"], w) and E.is_constant(write["address"])
                     and write["address"].term[1] in (0, 48, 56)
                     and L.same(write["length"], C(8)),
                     "capacity writes only three physical header words, never S")
            if path["kind"] == "cut":
                values = path["arguments"]
                need(path["target"] == "b16" and len(values) == 6, "exact capacity loop cut")
                if label == "entry":
                    growth = opaque("storagegrowth3845_increment", [w, align(N), P])
                    need(all(L.same(a, b) for a, b in zip(values[:4], [w, growth, S, P])),
                         "actual new growth call and capacity loop operands")
                    need(L.same(values[5], P) and
                         (L.same(values[4], S) or L.same(values[4], mul(S, C(2)))),
                         "initial doubling hints")
                    need(has_guard(path, E.compare("gt", N, C(MAX_POOL)), False)
                         and has_guard(path, E.compare("eq", room, C(0)), True),
                         "growth reached only after bounded request and no room")
                    need(has_guard(path, E.compare("gt", growth, sub(C(MAX_POOL), P)), False),
                         "new target bound is actually guarded before loop")
                else:
                    expected = [w, increment, S, P, slot_hint, mul(pool_hint, C(2))]
                    need(all(L.same(a, b) for a, b in zip(values, expected))
                         and has_guard(path, E.compare("lt", pool_hint, add(P, increment)), True),
                         "exact guarded pool doubling with unchanged S/P/increment")
                need(not path["writes"], "all capacity loop backedges read-only")
                continue
            need(E.is_constant(path["value"]) and path["value"].term[1] in (0, 1),
                 "all actual capacity returns are zero or one")
            if path["value"].term[1] == 0:
                continue
            need(not path["writes"], "successful capacity path performs no writes")
            if label == "entry":
                need(has_guard(path, E.compare("gt", N, C(MAX_POOL)), False)
                     and has_guard(path, E.compare("eq", room, C(0)), False),
                     "every direct success has original upper bound and positive room")
                if has_guard(path, E.compare("ne", family, C(0)), False):
                    kind = "no slot family requested"
                elif has_guard(path, E.compare("eq", available, C(0)), False):
                    kind = "requested family has an available slot"
                else:
                    condition = E.bool_or(E.compare("gt", mul(S, C(2)), S), E.compare("gt", P, P))
                    need(has_guard(path, condition, False), "exact impossible doubled-slot success guard")
                    kind = "infeasible: 2*S>S for S>=4 contradicts false-or guard"
            else:
                condition = E.bool_or(E.compare("gt", slot_hint, S), E.compare("gt", pool_hint, P))
                need(has_guard(path, E.compare("lt", pool_hint, add(P, increment)), False)
                     and has_guard(path, condition, False), "exact impossible no-room loop success guards")
                kind = "infeasible: hint>=P+increment>P contradicts hint<=P"
            conclusions.append({"segment": label, "path": number, "conclusion": kind})
    _, _, _, blocks = E.parse(bodies["storage_capacity"])
    all_instructions = {(name, i) for name, (_, lines) in blocks.items() for i in range(len(lines))}
    actual = set(tuple(x) for x in entry["visited"] + iteration["visited"])
    need(actual == all_instructions, "whole capacity source covered")
    return {"entry": entry, "iteration": iteration, "success_paths": conclusions,
            "complete_instructions": len(all_instructions),
            "conditional_contract": [
                "Under legal owner state and family in {0,...,8}, nonzero return implies request<=2^30, extent_room(request)=1, and family=0 or slot_available(family)=1.",
                "The zero-size room helper always returns one; consequently a no-room path has positive aligned request and the separately proved growth increment is positive.",
                "Success writes no bytes. On every completed path only physical status/hint words [0,8),[48,56),[56,64) may change; S at H+16 remains stable.",
                "The capacity-doubling loop preserves S/P and doubles a positive hint only while it is below P+increment<=2^30. This terminates without u64 wrap; an oversized resulting hint still returns zero."]}


def run_slot_lookup(bodies):
    sig = L.callsignatures(bodies)
    w = E.variable("owner", "mutbuf")
    S = bounded("slots", 4, MAX_SLOTS)
    family = bounded("lookup_family", 0, E.MAX)
    handle = bounded("lookup_handle", 0, E.MAX)
    index = E.bit_and(handle, C((1 << 24) - 1))
    generation = E.shift(handle, C(32))
    encoded_family = E.bit_and(E.shift(handle, C(24)), C(255))
    row = slot_row(S, family, index)
    recorded = bounded("recorded_generation", 0, E.MAX)
    live = bounded("recorded_live", 0, E.MAX)
    initial = [(w, physical(C(16)), S), (w, physical(row), recorded),
               (w, physical(add(row, C(8))), live)]
    outcomes = []
    before = Specification(initial)
    for condition in (E.compare("eq", family, C(0)), E.compare("gt", family, C(8)),
                      E.compare("ne", encoded_family, family)):
        rejected = copy.deepcopy(before)
        rejected.branch(condition, True)
        outcomes.append(rejected.end(C(0)))
        before.branch(condition, False)
    rejected = copy.deepcopy(before)
    rejected.branch(E.compare("eq", index, C(0)), True)
    outcomes.append(rejected.end(C(0)))
    before.branch(E.compare("eq", index, C(0)), False)
    before.call("so_uget", w, C(16))
    rejected = copy.deepcopy(before)
    rejected.branch(E.compare("gt", index, S), True)
    outcomes.append(rejected.end(C(0)))
    before.branch(E.compare("gt", index, S), False)
    before.call("so_slot_at", w, family, index)
    condition = E.compare("eq", generation, C(0))
    rejected = copy.deepcopy(before)
    rejected.branch(condition, True)
    outcomes.append(rejected.end(E.select(condition, C(0), row)))
    before.branch(condition, False)
    before.call("so_uget", w, row)
    condition = E.compare("ne", recorded, generation)
    rejected = copy.deepcopy(before)
    rejected.branch(condition, True)
    outcomes.append(rejected.end(E.select(condition, C(0), row)))
    before.branch(condition, False)
    before.call("so_uget", w, add(row, C(8)))
    outcomes.append(before.end(E.select(E.compare("ne", live, C(1)), C(0), row)))
    actual = L.segment(bodies["so_slot_lookup"], [w, family, handle], sig, SUMMARY, initial=initial)
    L.match(actual, outcomes, "whole generic slot lookup guard/equation source")
    return {"source": actual, "nonzero_requirements": [
        "1<=family<=8", "((handle>>24)&255)==family", "1<=(handle&0xffffff)<=S",
        "(handle>>32)!=0", "row.generation==(handle>>32)", "row.live==1"],
        "created_handle_bridge": "The separately derived handle has disjoint family/index/generation fields. slot_new writes exactly its generation and live=1 into that row; with no intervening mutation, all lookup guards hold and the result is the same nonzero row.",
        "zero_lookup_plus_offset_is_not_admitted": True}


def run_alloc_callsite(bodies):
    """Full caller control/dataflow. Opaque effects remain explicitly opaque."""
    sig = L.callsignatures(bodies)
    w, request = E.variable("owner", "mutbuf"), bounded("caller_request", 0, E.MAX)

    def summaries(name, args, memory):
        if name == "so_align16":
            return align(args[0])
        if name in ("terror", "so_uput", "memory_fill"):
            return C(0)
        if name == "putw":
            return args[2]
        need(name in ("storage_capacity", "so_extent_allocate", "so_slot_new", "so_slot_lookup"),
             "all actual caller callees named; no invisible effect")
        return opaque(name, args)

    actual = L.segment(bodies["alloc"], [w, request], sig, summaries)
    first = opaque("storage_capacity", [w, C(2), request])
    second = opaque("storage_capacity", [w, C(6), C(0)])
    allocated = opaque("so_extent_allocate", [w, request])
    storage = opaque("so_slot_new", [w, C(2)])
    version = opaque("so_slot_new", [w, C(6)])
    storage_row = opaque("so_slot_lookup", [w, C(2), storage])
    version_row = opaque("so_slot_lookup", [w, C(6), version])
    allocation_paths = []
    successful_paths = []
    for number, path in enumerate(actual["paths"]):
        calls = path["events"]
        need(all("callee" in event for event in calls), "no caller intrinsic write omitted")
        for position, event in enumerate(calls):
            if event["callee"] == "so_extent_allocate":
                need(len(event["arguments"]) == 2 and L.same(event["arguments"][0], w)
                     and L.same(event["arguments"][1], request), "request origin unchanged at allocation")
                need(has_guard(path, E.compare("eq", first, C(0)), False)
                     and has_guard(path, E.compare("eq", second, C(0)), False),
                     "both actual successful capacity guards dominate allocation")
                earlier = calls[:position]
                expected = [("storage_capacity", (w, C(2), request)),
                            ("storage_capacity", (w, C(6), C(0)))]
                need(len(earlier) == 2 and all(
                    e["callee"] == name and len(e["arguments"]) == len(args)
                    and all(L.same(a, b) for a, b in zip(e["arguments"], args))
                    for e, (name, args) in zip(earlier, expected)),
                    "no intermediate caller effect between reservations and allocation")
                allocation_paths.append(number)
            if event["callee"] == "so_slot_new":
                need(len(event["arguments"]) == 2 and L.same(event["arguments"][0], w)
                     and E.is_constant(event["arguments"][1]) and event["arguments"][1].term[1] in (2, 6),
                     "actual caller supplies legal fixed slot families")
        if any(event["callee"] == "memory_fill" for event in calls):
            need(has_guard(path, E.compare("eq", allocated, C(0)), False)
                 and has_guard(path, E.bool_or(E.compare("eq", storage, C(0)),
                                              E.compare("eq", version, C(0))), False),
                 "actual allocation and both new handles guard successful body")
            expected_tail = [
                ("so_slot_lookup", (w, C(2), storage)), ("so_slot_lookup", (w, C(6), version)),
                ("so_uput", (w, add(storage_row, C(16)), sub(allocated, C(1)))),
                ("so_uput", (w, add(storage_row, C(24)), request)),
                ("so_align16", (request,)),
                ("so_uput", (w, add(storage_row, C(32)), align(request))),
                ("so_uput", (w, add(storage_row, C(40)), C(1))),
                ("so_uput", (w, add(storage_row, C(48)), C(1))),
                ("so_uput", (w, add(version_row, C(16)), storage)),
                ("so_uput", (w, add(version_row, C(24)), C(1))),
                ("putw", (w, C(80), version)),
                ("memory_fill", (w, sub(add(C(E.T), allocated), C(1)), request, C(0)))]
            tail = calls[5:]
            need(len(tail) == len(expected_tail) and all(
                event["callee"] == name and len(event["arguments"]) == len(args)
                and all(L.same(a, b) for a, b in zip(event["arguments"], args))
                for event, (name, args) in zip(tail, expected_tail)),
                "complete alloc successful metadata/data call sequence")
            need(L.same(path["value"], sub(add(C(E.T), allocated), C(1))),
                 "actual returned tagged offset derives from the admitted allocation")
            successful_paths.append(number)
    need(allocation_paths and len(successful_paths) == 1, "complete actual caller success population")
    _, _, _, blocks = E.parse(bodies["alloc"])
    need(set(tuple(x) for x in actual["visited"]) ==
         {(label, i) for label, (_, lines) in blocks.items() for i in range(len(lines))},
         "whole alloc source covered")
    return {"source_control_and_arguments": actual,
            "opaque_callee_effects_are_not_pure": True,
            "this_report_alone_is_not_an_effect_proof": True,
            "allocation_guarded_paths": allocation_paths, "complete_successful_path": successful_paths[0],
            "composition_under_legal_prior_state": [
                "The first successful capacity call proves caller_request<=2^30, free room and an eligible family-2 slot. The second successful capacity call proves an eligible family-6 slot. Both calls write nothing on success.",
                "Extent allocation modifies only free-list/count metadata, disjoint from all slot rows, so both eligibility facts survive. Its room predicate was proved by the same unchanged search and it cannot fail in this state.",
                "Family-2 slot allocation changes only its selected row. Distinct families have disjoint rows; family 6 stays eligible. Both new handles are therefore nonzero and their source-checked lookup guards succeed.",
                "All remaining so_uput calls use fields within the two admitted 64-byte rows. The putw uses physical [80,88). None overlaps S. memory_fill writes exactly N bytes in the fresh aligned reservation of length A>=N.",
                "The returned nonzero pointer is T+Q with Q+N<=Q+A<=P. For N=0 it is T and the fill is empty; no distinct nonempty allocation is claimed.",
                "All of these are conditional on a legal prior allocator state, exclusive owner, valid capacity, and the complete primitive/slot/capacity contracts. Release and clone/resize preservation remain separate obligations."]}

