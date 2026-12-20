"""Whole typed source transitions, with explicit loop cutpoints and byte effects.

This is a new loop-induction checker.  It does not increase the 4096/128
budgets of the historical command GuardVM or confer its qualification.
"""
import collections
import copy
import json
import address_word_derivation as E

C = E.constant
need = E.need
U = E.U
MAX = E.MAX


def _poly(term):
    if term[0] == "const" and type(term[1]) is int:
        return {(): term[1] % U} if term[1] % U else {}
    if term[0] == "add64":
        result = {}
        for item in term[1]:
            for mono, coefficient in _poly(item).items():
                result[mono] = (result.get(mono, 0) + coefficient) % U
        return {m: a for m, a in result.items() if a}
    if term[0] == "mul64":
        result = {(): 1}
        for item in term[1]:
            following = {}
            for left, a in result.items():
                for right, b in _poly(item).items():
                    mono = tuple(sorted(left + right, key=repr))
                    following[mono] = (following.get(mono, 0) + a * b) % U
            result = {m: a for m, a in following.items() if a}
        return result
    return {(canonical_atom(term),): 1}


def canonical_atom(term):
    if not isinstance(term, tuple):
        return term
    if term and term[0] in ("add64", "mul64"):
        return normal(term)
    return tuple(canonical_atom(item) if isinstance(item, tuple) else item
                 for item in term)


def normal(term):
    if term[0] not in ("add64", "mul64"):
        return canonical_atom(term)
    polynomial = _poly(term)
    if not polynomial:
        return ("const", 0)
    if set(polynomial) == {()}:
        return ("const", polynomial[()])
    if len(polynomial) == 1:
        mono, coefficient = next(iter(polynomial.items()))
        if coefficient == 1 and len(mono) == 1:
            return mono[0]
    return ("poly64", tuple(sorted(polynomial.items(), key=repr)))


def same(a, b):
    return a.tp == b.tp and normal(a.term) == normal(b.term)


def constant_difference(a, b):
    difference = _poly(E.subtract(a, b).term)
    if not difference:
        return 0
    if set(difference) == {()}:
        return difference[()]
    return None


def bool_and(a, b):
    need(a.tp == b.tp == "bool", "typed Boolean and")
    if E.is_constant(a):
        return b if a.term[1] else a
    if E.is_constant(b):
        return a if b.term[1] else b
    parts = []
    for value in (a, b):
        parts.extend(value.term[1] if value.term[0] == "bool_and" else (value.term,))
    return E.V("bool", ("bool_and", tuple(sorted(parts, key=repr))), 0, 1)


def callsignatures(bodies):
    result = {}
    for name, raw in bodies.items():
        actual, _, ps, _ = E.parse(raw)
        need(name == actual, "whole named function identity")
        result[name] = (tuple(tp for _, tp in ps), "u64")
    return result


def validate(raw, signatures):
    name, entry, arguments, blocks = E.parse(raw)
    need(entry in blocks and blocks, "actual entry exists")
    graph = {label: set() for label in blocks}
    call_names = set()
    instruction_count = 0
    for label, (ps, lines) in blocks.items():
        types = {}
        for variable, tp in ps:
            need(variable not in types and tp in set(E.WIDTH) | E.BUFFER | {"bool"},
                 "complete unique formal types")
            types[variable] = tp
        terminated = False
        for position, line in enumerate(lines):
            instruction_count += 1
            j, b, r = E.JUMP.fullmatch(line), E.BRANCH.fullmatch(line), E.RET.fullmatch(line)
            if j or b or r:
                need(position == len(lines) - 1, "terminal is last in whole block")
                terminated = True
                if r:
                    need(types.get(r[1]) == "u64", "typed return")
                    continue
                choices = [(j[1], j[2])] if j else [(b[2], b[3]), (b[4], b[5])]
                if b:
                    need(types.get(b[1]) == "bool", "typed branch")
                for target, spelling in choices:
                    need(target in blocks, "every CFG target exists")
                    actual = tuple(types.get(v) for v in E.words(spelling))
                    expected = tuple(tp for _, tp in blocks[target][0])
                    need(actual == expected, "whole call-free CFG argument identity")
                    graph[label].add(target)
                continue
            m = E.ASSIGN.fullmatch(line)
            need(m is not None, "every whole source instruction parsed")
            out, op, spelling = m[1], m[2], m[3]
            av = tuple(types.get(v) for v in E.words(spelling))
            need(None not in av, "every operand is defined in this block")
            extra = json.loads(m[4]) if m[4] else {}
            variable, tp = out.split(":") if out != "_" else (None, None)
            if variable:
                need(variable not in types, "no SSA overwrite")
            if op == "const":
                need(not av and set(extra) == {"value"}, "complete typed literal")
                E.constant(extra["value"], tp)
            elif op == "call":
                need(set(extra) == {"function"} and extra["function"] in signatures,
                     "no unknown callee/effect omitted")
                expected, result = signatures[extra["function"]]
                need(av == expected and tp == result, "whole callee signature")
                call_names.add(extra["function"])
            elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or",
                        "int.shl.checked", "int.shr.checked"):
                need(av == ("u64", "u64") and tp == "u64" and not extra,
                     "only actual u64 binary arithmetic")
            elif op == "int.cast":
                need(len(av) == 1 and av[0] in E.WIDTH and tp in E.WIDTH
                     and extra == {"mode": "wrap"}, "unsigned cast with explicit usize64 premise")
            elif op.startswith("compare."):
                need(op[8:] in ("eq", "ne", "lt", "le", "gt", "ge") and len(av) == 2
                     and av[0] == av[1] and av[0] in set(E.WIDTH) | {"bool"}
                     and tp == "bool" and not extra, "unsigned/Boolean comparison only")
            elif op in ("bool.and", "bool.or"):
                need(av == ("bool", "bool") and tp == "bool" and not extra, "typed Boolean op")
            elif op == "select":
                need(len(av) == 3 and av[0] == "bool" and av[1] == av[2] == tp and not extra,
                     "typed select")
            elif op == "buffer.len":
                need(len(av) == 1 and av[0] in E.BUFFER and tp == "usize" and not extra,
                     "actual readonly length intrinsic")
            elif op == "buffer.fill_range":
                need(av == ("mutbuf", "usize", "usize", "u8") and out == "_" and not extra,
                     "actual complete fill primitive")
            else:
                raise ValueError("unknown whole operation: " + op)
            if variable:
                types[variable] = tp
        need(terminated, "whole block has a terminal")
    reached, queue = set(), [entry]
    while queue:
        label = queue.pop()
        if label not in reached:
            reached.add(label)
            queue.extend(graph[label] - reached)
    need(reached == set(blocks), "no unexplained structurally unreachable block")
    return {"name": name, "entry": entry, "blocks": sorted(blocks),
            "instructions": instruction_count, "calls": sorted(call_names),
            "all_operations_typed": True, "all_cfg_targets_typed": True}


def unsigned_interval_separation(read_address, write_address, write_length):
    """A conservative separation test for two nonwrapping physical intervals.

    Every bound is an unsigned enclosure supplied by typed source evaluation
    or an explicit induction hypothesis.  Unknown, malformed, or potentially
    wrapping byte intervals retain the possible interference.
    """
    values = (read_address, write_address, write_length)
    if any(v.tp != "u64" or type(v.lo) is not int or type(v.hi) is not int
           or not (0 <= v.lo <= v.hi < U) for v in values):
        return False
    if read_address.hi + 8 >= U or write_address.hi + write_length.hi >= U:
        return False
    return (read_address.hi + 8 <= write_address.lo
            or write_address.hi + write_length.hi <= read_address.lo)


class Memory:
    """A path-local byte-effect log. A read is never silently moved over a write."""
    def __init__(self, initial=()):
        self.initial = {(owner.term, normal(address.term)): value
                        for owner, address, value in initial}
        self.writes = []
        self.alias_checks = []

    def write(self, owner, address, length, payload, source):
        self.writes.append({"owner": owner, "address": address, "length": length,
                            "payload": payload, "source": source})

    def read(self, owner, address):
        interfering = []
        for prior in self.writes:
            if prior["owner"].term != owner.term:
                # Distinct symbolic names are NOT an alias proof.
                interfering.append(prior)
                continue
            length = prior["length"]
            delta = constant_difference(address, prior["address"])
            circular = (E.is_constant(length) and delta is not None
                        and delta >= length.term[1] and U - delta >= 8)
            intervals = unsigned_interval_separation(address, prior["address"], length)
            disjoint = circular or intervals
            if disjoint:
                self.alias_checks.append({"read": address.term, "write": prior["address"].term,
                                          "write_length": length.term, "modular_delta": delta,
                                          "basis": ("two complete byte intervals disjoint even on u64 circle"
                                                    if circular else "nonwrapping unsigned interval enclosure"),
                                          "read_range": [address.lo, address.hi],
                                          "write_range": [prior["address"].lo, prior["address"].hi],
                                          "length_range": [length.lo, length.hi]})
            else:
                interfering.append(prior)
        if not interfering:
            known = self.initial.get((owner.term, normal(address.term)))
            if known is not None:
                return known
        history = tuple((p["owner"].term, normal(p["address"].term), p["length"].term,
                         p["payload"], p["source"]) for p in interfering)
        return E.V("u64", ("word64", owner.term, normal(address.term), history), 0, MAX)


def segment(raw, arguments, signatures, delegates, *, start=None, cuts=(), initial=()):
    checked = validate(raw, signatures)
    name, entry, params, blocks = E.parse(raw)
    start = entry if start is None else start
    need(start in blocks and set(cuts) <= set(blocks), "explicit actual cutpoints")
    need(tuple(v.tp for v in arguments) == tuple(tp for _, tp in blocks[start][0]),
         "actual segment-entry signature")
    pending = collections.deque([(start, tuple(arguments), [], [], [], Memory(initial))])
    finished, steps, visited = [], 0, set()
    while pending:
        label, incoming, guards, events, trace, memory = pending.popleft()
        ps, lines = blocks[label]
        need(tuple(v.tp for v in incoming) == tuple(tp for _, tp in ps), "runtime CFG types")
        env = {v: value for (v, _), value in zip(ps, incoming)}
        for position, line in enumerate(lines):
            steps += 1
            need(steps <= 4096, "unchanged 4096 source-transition step budget")
            visited.add((label, position))
            trace = trace + [{"block": label, "position": position, "source": line}]
            j, b, r = E.JUMP.fullmatch(line), E.BRANCH.fullmatch(line), E.RET.fullmatch(line)
            if j or b or r:
                if r:
                    finished.append({"kind": "return", "value": env[r[1]], "guards": guards,
                                     "events": events, "trace": trace, "writes": memory.writes,
                                     "alias_checks": memory.alias_checks})
                else:
                    choices = [(j[1], j[2], None, None)] if j else [
                        (b[2], b[3], env[b[1]], True), (b[4], b[5], env[b[1]], False)]
                    for target, spelling, condition, truth in choices:
                        if condition is not None and E.is_constant(condition):
                            if condition.term[1] is not truth:
                                continue
                            next_guards = guards
                        elif condition is not None:
                            key = normal(condition.term)
                            if any(normal(old) == key and old_truth != truth for old, old_truth in guards):
                                continue  # Same immutable Boolean atom cannot be both true and false.
                            next_guards = (guards if any(normal(old) == key and old_truth == truth
                                                        for old, old_truth in guards)
                                           else guards + [(condition.term, truth)])
                        else:
                            next_guards = guards
                        need(len(next_guards) <= 128, "unchanged 128 guard-depth budget")
                        values = tuple(env[x] for x in E.words(spelling))
                        if target in cuts:
                            finished.append({"kind": "cut", "target": target, "arguments": values,
                                             "guards": next_guards, "events": list(events),
                                             "trace": list(trace), "writes": list(memory.writes),
                                             "alias_checks": list(memory.alias_checks)})
                        else:
                            pending.append((target, values, next_guards, list(events), list(trace),
                                            copy.deepcopy(memory)))
                break
            m = E.ASSIGN.fullmatch(line)
            out, op, spelling = m[1], m[2], m[3]
            av = tuple(env[x] for x in E.words(spelling))
            extra = json.loads(m[4]) if m[4] else {}
            variable, tp = out.split(":") if out != "_" else (None, None)
            if op == "const":
                result = E.constant(extra["value"], tp)
            elif op == "call":
                result = delegates(extra["function"], av, memory)
                events.append({"callee": extra["function"], "arguments": av, "result": result})
            elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or"):
                result = {"int.add.wrap": E.add, "int.sub.wrap": E.subtract,
                          "int.mul.wrap": E.multiply, "bit.and": E.bit_and,
                          "bit.or": E.bit_or}[op](*av)
            elif op in ("int.shl.checked", "int.shr.checked"):
                result = E.shift(*av, left=op == "int.shl.checked")
            elif op == "int.cast":
                result = E.cast(av[0], tp)
            elif op.startswith("compare."):
                result = E.compare(op[8:], *av)
            elif op == "bool.and":
                result = bool_and(*av)
            elif op == "bool.or":
                result = E.bool_or(*av)
            elif op == "select":
                result = E.select(*av)
            elif op == "buffer.len":
                result = E.V("usize", ("length", av[0].term), 0, MAX)
                events.append({"intrinsic": op, "arguments": av, "result": result})
            elif op == "buffer.fill_range":
                memory.write(av[0], E.cast(av[1], "u64"), E.cast(av[2], "u64"),
                             ("fill", av[3].term), op)
                events.append({"intrinsic": op, "arguments": av})
                result = None
            else:
                raise ValueError("unhandled validated operation " + op)
            if variable:
                need(result is not None and result.tp == tp, "actual instruction result type")
                env[variable] = result
        else:
            raise ValueError("whole source block missing terminator")
    need(finished, "segment has finite returned/cut paths")
    return {"name": name, "start": start, "cuts": sorted(cuts), "paths": finished,
            "steps": steps, "visited": sorted(visited), "validated": checked,
            "no_pending_paths": True}


def payload(value):
    if isinstance(value, E.V):
        return {"type": value.tp, "expression": normal(value.term),
                "conservative_range": [value.lo, value.hi]}
    if isinstance(value, dict):
        return {k: payload(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [payload(v) for v in value]
    return value


def signature(path):
    def term(value):
        return (value.tp, normal(value.term))
    result = {"kind": path["kind"], "guards": [(normal(g), t) for g, t in path["guards"]],
              "events": [], "writes": []}
    if path["kind"] == "cut":
        result.update(target=path["target"], arguments=tuple(term(v) for v in path["arguments"]))
    else:
        result["value"] = term(path["value"])
    for event in path["events"]:
        row = {k: v for k, v in event.items() if k not in ("arguments", "result")}
        row["arguments"] = tuple(term(v) for v in event["arguments"])
        if "result" in event:
            row["result"] = term(event["result"])
        result["events"].append(row)
    for write in path["writes"]:
        result["writes"].append({"owner": term(write["owner"]), "address": term(write["address"]),
                                 "length": term(write["length"]), "payload": canonical_atom(write["payload"]),
                                 "source": write["source"]})
    return result


def match(actual, expected, message):
    left = [signature(path) for path in actual["paths"]]
    right = [signature(path) for path in expected]
    need(len(left) == len(right), message + ": complete path count")
    remaining = list(right)
    for row in left:
        indices = [i for i, value in enumerate(remaining) if row == value]
        need(len(indices) == 1, message + ": complete guards/results/effects/arguments")
        remaining.pop(indices[0])
    need(not remaining, message + ": no unproved path")

