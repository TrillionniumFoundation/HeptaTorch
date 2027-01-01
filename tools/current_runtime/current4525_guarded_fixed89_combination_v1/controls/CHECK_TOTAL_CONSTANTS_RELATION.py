"""Independent semantic checker for complete scalar-fold/deletion relations.

The producer is not imported.  The pinned original VM parses every complete
body and evaluates every all-constant fold.  Nonconstant folds use only the
enumerated finite Boolean or unsigned ring/bit-vector identities below.
Deletion is checked by forward reachability from each deleted SSA result.
"""
import collections
import hashlib

class Refusal(AssertionError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(code + ": " + detail)

def need(ok, code, detail):
    if not ok: raise Refusal(code, detail)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

WIDTH = {"u8": 8, "u16": 16, "u32": 32, "u64": 64, "usize": 64}

def closed_literal(typ, value):
    if typ == "bool": return type(value) is bool
    return (typ in WIDTH and type(value) is int and
            0 <= value < (2 ** WIDTH[typ]))

def totality(inst, input_types):
    need(inst[0] == "op" and len(inst[1]) == 1, "TOTAL_SHAPE", "one operation result")
    _, outputs, op, names, attrs = inst
    t = outputs[0][1]; ts = tuple(input_types)
    need(len(names) == len(ts), "TOTAL_ARITY", op)
    if op == "const":
        need(not ts and set(attrs) == {"value"} and closed_literal(t, attrs["value"]),
             "TOTAL_LITERAL", "closed exact-type literal")
        theorem = "literal lies in its exact declared finite scalar domain"
    elif op == "int.cast":
        need(len(ts) == 1 and ts[0] in WIDTH and t in WIDTH and attrs == {"mode": "wrap"},
             "TOTAL_CAST", "unsigned source and unsigned wrap destination")
        theorem = "low destination-width bits of an unsigned finite input"
    else:
        need(attrs == {}, "TOTAL_ATTRIBUTES", "attributes have no unproved behavior")
        if op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
            need(t in ("u64", "usize") and ts == (t, t), "TOTAL_RING", "64-bit same-type ring")
            theorem = "addition/subtraction/multiplication modulo 2^64"
        elif op in ("bit.and", "bit.or", "bit.xor"):
            need(t in WIDTH and ts == (t, t), "TOTAL_BITS", "same unsigned width")
            theorem = "bitwise operation is closed at the unsigned operand width"
        elif op in ("bool.and", "bool.or"):
            need(t == "bool" and ts == ("bool", "bool"), "TOTAL_BOOLEAN", op)
            theorem = "complete two-input Boolean truth table"
        elif op == "bool.not":
            need(t == "bool" and ts == ("bool",), "TOTAL_BOOLEAN", op)
            theorem = "complete unary Boolean truth table"
        elif op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
            need(t == "bool" and len(ts) == 2 and ts[0] in WIDTH and ts[0] == ts[1],
                 "TOTAL_COMPARE", "only same-type finite unsigned operands")
            theorem = "total order comparison of finite unsigned values; no floating cases"
        elif op == "select":
            need((t in WIDTH or t == "bool") and ts == ("bool", t, t),
                 "TOTAL_SELECT", "Boolean condition and same-type scalar arms")
            theorem = "one of two already-defined same-type finite scalar values"
        else:
            raise Refusal("TOTAL_OPCODE", "unproved, observable or potentially trapping operation " + op)
    return {"opcode": op, "input_types": list(ts), "result_type": t,
            "attributes": attrs, "closed_totality_theorem": theorem}

def constant_justification(inst, refs, known, original_vm):
    """Return an independently derived constant, never the producer's assertion."""
    op = inst[2]; typ = inst[1][0][1]
    vals = [known.get(value_id) for value_id, _ in refs]
    if all(v is not None for v in vals):
        actual = original_vm.VM({}).op(op, [v[1] for v in vals], inst[4], inst[1])
        need(closed_literal(typ, actual), "VM_RESULT", "original VM exact typed result")
        return actual, {"rule": "complete-constant-operands-original-VM",
                        "arguments": [v[1] for v in vals], "result": actual}
    if len(refs) == 2 and refs[0][0] == refs[1][0]:
        if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
            value = op in ("compare.eq", "compare.le", "compare.ge")
            return value, {"rule": "unsigned-total-order-reflexivity", "resolved_value": list(refs[0][0])}
        if op in ("int.sub.wrap", "bit.xor"):
            return 0, {"rule": "unsigned-ring-or-bitvector-self-cancellation",
                       "resolved_value": list(refs[0][0])}
    if op in ("int.mul.wrap", "bit.and"):
        for i, v in enumerate(vals):
            if v is not None and type(v[1]) is int and v[1] == 0:
                return 0, {"rule": "unsigned-zero-annihilator", "constant_argument": i}
    if op == "bit.or":
        for i, v in enumerate(vals):
            if v is not None and v[1] == (2 ** WIDTH[typ]) - 1:
                return v[1], {"rule": "finite-width-all-ones-annihilator", "constant_argument": i}
    if op in ("bool.and", "bool.or"):
        value = op == "bool.or"
        for i, v in enumerate(vals):
            if v is not None and v[1] is value:
                return value, {"rule": "complete-Boolean-annihilator", "constant_argument": i}
    if op == "select":
        if vals[0] is not None:
            selected = 1 if vals[0][1] else 2
            if vals[selected] is not None:
                return vals[selected][1], {"rule": "known-Boolean-selected-constant-arm", "selected_argument": selected}
        if vals[1] is not None and vals[2] is not None and vals[1] == vals[2]:
            return vals[1][1], {"rule": "two-identical-exact-type-constant-arms"}
    raise Refusal("UNPROVED_FOLD", "no complete-domain identity or complete constant operands")

def check_folds(before, intermediate, vm, graph_module):
    old, old_header, old_heads, old_lines = graph_module.textual_blocks(before, vm)
    new, new_header, new_heads, new_lines = graph_module.textual_blocks(intermediate, vm)
    need(old_header == new_header and old_heads == new_heads and
         list(old["blocks"]) == list(new["blocks"]), "FOLD_FRAME", "full ABI/block frame")
    original = graph_module.forward_graph(old)
    updated = graph_module.forward_graph(new)
    known = {}; facts = []
    for label in old["blocks"]:
        a = old["blocks"][label]["code"]; b = new["blocks"][label]["code"]
        need(len(a) == len(b), "FOLD_LENGTH", "fold stage replaces one complete operation with one")
        for ordinal, (left, right) in enumerate(zip(a, b)):
            key = (label, ordinal)
            if old_lines[label][ordinal] != new_lines[label][ordinal]:
                need(left[0] == "op" and right[0] == "op" and
                     left[1] == right[1] and right[2] == "const" and right[3] == [],
                     "FOLD_SHAPE", "only opcode/operands/attrs become a constant; outputs stay")
                node = original["operations"][key]
                theorem = totality(left, node["input_types"])
                totality(right, [])
                actual, reason = constant_justification(left, original["inputs"][key], known, vm)
                need(type(actual) is type(right[4]["value"]) and actual == right[4]["value"],
                     "FOLD_VALUE", "exact type and value equal the independent result")
                facts.append({"block": label, "ordinal": ordinal, "before": old_lines[label][ordinal],
                              "after": new_lines[label][ordinal], "totality": theorem,
                              "independent_constant_proof": reason})
            else:
                need(left == right, "FOLD_UNCHANGED_PARSE", "same complete line has same parsed instruction")
                if left[0] == "op":
                    need(original["inputs"][key] == updated["inputs"][key],
                         "FOLD_RETAINED_BINDING", "unchanged operation resolves identical value identities")
                else:
                    need(original["terminals"][key] == updated["terminals"][key],
                         "FOLD_TERMINAL", "terminal operands and control edges exactly unchanged")
            if right[0] == "op":
                for slot, (name, typ) in enumerate(right[1]):
                    identity = (label, "operation", ordinal, slot)
                    if len(right[1]) == 1 and right[2] == "const":
                        try: totality(right, [])
                        except Refusal: pass
                        else: known[identity] = (typ, right[4]["value"])
    return facts

def check_removals(intermediate, after, vm, graph_module):
    old, oh, obh, olines = graph_module.textual_blocks(intermediate, vm)
    new, nh, nbh, nlines = graph_module.textual_blocks(after, vm)
    need(oh == nh and obh == nbh and list(old["blocks"]) == list(new["blocks"]),
         "DELETE_FRAME", "function ABI and every complete block header/order")
    dropped = set(); maps = {}; kept = []
    for label in old["blocks"]:
        index = 0; mapping = []
        for ordinal, line in enumerate(olines[label]):
            if index < len(nlines[label]) and line == nlines[label][index]:
                kept.append((label, ordinal)); mapping.append(ordinal); index += 1
            else:
                need(old["blocks"][label]["code"][ordinal][0] == "op",
                     "DELETE_TERMINAL", "no control instruction may be removed")
                dropped.add((label, ordinal))
        need(index == len(nlines[label]), "DELETE_PROJECTION", "whole after body is deletion-only")
        maps[label] = mapping
    g = graph_module.forward_graph(old)
    h = graph_module.forward_graph(new, maps)
    facts = {}
    for key in sorted(dropped):
        node = g["operations"][key]
        facts[key] = totality(node["instruction"], node["input_types"])
    traces = []
    for root in sorted(dropped):
        queue = collections.deque(g["operations"][root]["outputs"])
        seen = set(); edges = []
        while queue:
            value = queue.popleft()
            if value in seen: continue
            seen.add(value)
            for user in g["consumers"].get(value, []):
                need(user["kind"] == "op", "DELETE_REACHES_TERMINAL", "deleted result reaches a terminal")
                destination = (user["block"], user["ordinal"])
                need(destination in dropped, "DELETE_REACHES_RETAINED", "deleted result reaches a retained instruction")
                node = g["operations"][destination]
                totality(node["instruction"], node["input_types"])
                need(destination[0] == value[0] and destination[1] > value[2],
                     "DELETE_FORWARD_ORDER", "each dependency follows source order")
                edges.append({"from": list(value), "consumer": list(destination),
                              "argument": user["argument"]})
                queue.extend(node["outputs"])
        traces.append({"root": list(root), "visited_values": [list(x) for x in sorted(seen)],
                       "edges": edges, "only_removed_total_operations_reachable": True})
    for key in kept:
        if key in g["operations"]:
            need(h["operations"][key]["instruction"] == g["operations"][key]["instruction"] and
                 h["inputs"][key] == g["inputs"][key], "DELETE_RETAINED_BINDING",
                 "all retained complete operations and SSA operand identities are unchanged")
        else:
            need(h["terminals"][key] == g["terminals"][key], "DELETE_TERMINAL_BINDING",
                 "all complete terminals and SSA operand identities are unchanged")
    return {"removed": len(dropped),
            "ordinals": {label: sorted(i for b, i in dropped if b == label)
                         for label in old["blocks"] if any(b == label for b, i in dropped)},
            "totality": [{"block": k[0], "ordinal": k[1], **facts[k]} for k in sorted(facts)],
            "forward_traces": traces}

def verify(before, intermediate, after, expected_pins, vm, graph_module):
    actual_pins = [pin(before), pin(intermediate), pin(after)]
    need(actual_pins == expected_pins, "WHOLE_BODY_PINS", "all complete before/intermediate/after bytes")
    folds = check_folds(before, intermediate, vm, graph_module)
    deletion = check_removals(intermediate, after, vm, graph_module)
    return {"before": actual_pins[0], "intermediate": actual_pins[1], "after": actual_pins[2],
            "folds": folds, "deletion": deletion,
            "same_complete_ABI_blocks_terminals": True,
            "all_calls_memory_and_potentially_trapping_operations_preserved_in_order": True,
            "proof_scope": "typed HIA value/effect/trap semantics; VM instrumentation step counts and step-limit outcomes are excluded",
            "producer_imported_or_assertions_trusted": False}
