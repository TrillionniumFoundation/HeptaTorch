"""Total integer/Boolean constant folding and forward zero-use peeling.

This producer emits proposals.  A separate checker must verify each complete
before/intermediate/after body before any package is admitted.  It never changes
a call, memory operation, potentially trapping operation, terminal or ABI.
"""
import collections
import json

UNSIGNED = {"u8": 8, "u16": 16, "u32": 32, "u64": 64, "usize": 64}
RING64 = {"u64", "usize"}

def literal_ok(typ, value):
    return ((typ == "bool" and type(value) is bool) or
            (typ in UNSIGNED and type(value) is int and
             0 <= value < (1 << UNSIGNED[typ])))

def is_total(inst, types):
    if inst[0] != "op" or len(inst[1]) != 1:
        return False
    _, outputs, op, names, attr = inst
    out = outputs[0][1]
    if len(names) != len(types):
        return False
    if op == "const":
        return not types and set(attr) == {"value"} and literal_ok(out, attr["value"])
    if op == "int.cast":
        return (len(types) == 1 and types[0] in UNSIGNED and out in UNSIGNED
                and attr == {"mode": "wrap"})
    if attr:
        return False
    if op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
        return out in RING64 and types == [out, out]
    if op in ("bit.and", "bit.or", "bit.xor"):
        return out in UNSIGNED and types == [out, out]
    if op in ("bool.and", "bool.or"):
        return out == "bool" and types == ["bool", "bool"]
    if op == "bool.not":
        return out == "bool" and types == ["bool"]
    if op in ("compare.eq", "compare.ne", "compare.lt", "compare.le",
              "compare.gt", "compare.ge"):
        return (out == "bool" and len(types) == 2 and types[0] in UNSIGNED
                and types[0] == types[1])
    if op == "select":
        return (out in UNSIGNED or out == "bool") and types == ["bool", out, out]
    return False

def calculate(op, values, typ):
    if op == "int.cast":
        return values[0] & ((1 << UNSIGNED[typ]) - 1)
    if op == "int.add.wrap":
        return (values[0] + values[1]) & ((1 << 64) - 1)
    if op == "int.sub.wrap":
        return (values[0] - values[1]) & ((1 << 64) - 1)
    if op == "int.mul.wrap":
        return (values[0] * values[1]) & ((1 << 64) - 1)
    if op == "bit.and": return values[0] & values[1]
    if op == "bit.or": return values[0] | values[1]
    if op == "bit.xor": return values[0] ^ values[1]
    if op == "bool.and": return values[0] and values[1]
    if op == "bool.or": return values[0] or values[1]
    if op == "bool.not": return not values[0]
    if op == "select": return values[1] if values[0] else values[2]
    if op == "compare.eq": return values[0] == values[1]
    if op == "compare.ne": return values[0] != values[1]
    if op == "compare.lt": return values[0] < values[1]
    if op == "compare.le": return values[0] <= values[1]
    if op == "compare.gt": return values[0] > values[1]
    if op == "compare.ge": return values[0] >= values[1]
    raise ValueError("unproved constant calculation: " + op)

def infer_constant(inst, inputs):
    op = inst[2]
    typ = inst[1][0][1]
    if op == "const":
        return True, inst[4]["value"], "original-constant"
    if all(x["known"] for x in inputs):
        return True, calculate(op, [x["value"] for x in inputs], typ), "all-operands-constant"
    same = len(inputs) == 2 and inputs[0]["id"] == inputs[1]["id"]
    if same and op.startswith("compare."):
        return True, op in ("compare.eq", "compare.le", "compare.ge"), "same-unsigned-value"
    if same and op in ("int.sub.wrap", "bit.xor"):
        return True, 0, "same-value-cancellation"
    if op in ("int.mul.wrap", "bit.and") and any(
            x["known"] and type(x["value"]) is int and x["value"] == 0 for x in inputs):
        return True, 0, "zero-annihilator"
    if op == "bit.or" and any(
            x["known"] and x["value"] == (1 << UNSIGNED[typ]) - 1 for x in inputs):
        return True, (1 << UNSIGNED[typ]) - 1, "all-bits-annihilator"
    if op == "bool.and" and any(x["known"] and x["value"] is False for x in inputs):
        return True, False, "false-annihilator"
    if op == "bool.or" and any(x["known"] and x["value"] is True for x in inputs):
        return True, True, "true-annihilator"
    if op == "select":
        if inputs[0]["known"]:
            chosen = inputs[1] if inputs[0]["value"] else inputs[2]
            if chosen["known"]:
                return True, chosen["value"], "known-selected-arm"
        if inputs[1]["known"] and inputs[2]["known"] and inputs[1]["value"] == inputs[2]["value"]:
            return True, inputs[1]["value"], "same-constant-arms"
    return False, None, None

def split_text(raw, vm):
    text = raw.decode("ascii")
    f = vm.parse(text)
    lines = text.splitlines()
    assert raw.endswith(b"\nend\n") and lines[-1] == "end"
    labels, headers, instructions = [], {}, {}
    label = None
    for line in lines[1:-1]:
        m = vm.BLOCK.fullmatch(line)
        if m:
            label = m[1]; labels.append(label)
            headers[label] = line; instructions[label] = []
        else:
            assert label is not None
            instructions[label].append(line)
    assert labels == list(f["blocks"])
    for label in labels:
        assert len(instructions[label]) == len(f["blocks"][label]["code"])
    return f, lines[0], labels, headers, instructions

def render(header, labels, headers, lines):
    out = [header]
    for label in labels:
        out.append(headers[label]); out.extend(lines[label])
    return ("\n".join(out) + "\nend\n").encode("ascii")

def fold_body(before, vm):
    f, header, labels, headers, lines = split_text(before, vm)
    changed = {k: list(v) for k, v in lines.items()}
    folds = []
    for label in labels:
        b = f["blocks"][label]
        scope = {name: {"id": ("parameter", label, slot), "type": typ,
                        "known": False, "value": None}
                 for slot, (name, typ) in enumerate(b["params"])}
        assert len(scope) == len(b["params"])
        for ordinal, inst in enumerate(b["code"]):
            if inst[0] != "op":
                continue
            inputs = [scope[name] for name in inst[3]]
            types = [x["type"] for x in inputs]
            known, value, rule = False, None, None
            if is_total(inst, types):
                known, value, rule = infer_constant(inst, inputs)
                if known:
                    assert literal_ok(inst[1][0][1], value)
                if known and inst[2] != "const":
                    lhs = ",".join(name + ":" + typ for name, typ in inst[1])
                    changed[label][ordinal] = "  " + lhs + " = const() " + json.dumps(
                        {"value": value}, sort_keys=True, separators=(",", ":"), allow_nan=False)
                    folds.append({"block": label, "ordinal": ordinal, "opcode": inst[2],
                                  "rule": rule, "type": inst[1][0][1], "value": value})
            for slot, (name, typ) in enumerate(inst[1]):
                scope[name] = {"id": ("operation", label, ordinal, slot), "type": typ,
                               "known": known and slot == 0, "value": value if known else None}
    return render(header, labels, headers, changed), folds

def peel_body(intermediate, vm):
    f, header, labels, headers, lines = split_text(intermediate, vm)
    removed = {}
    for label in labels:
        b = f["blocks"][label]
        scope = {name: (("parameter", slot), typ)
                 for slot, (name, typ) in enumerate(b["params"])}
        nodes, uses = {}, collections.Counter()
        for ordinal, inst in enumerate(b["code"]):
            if inst[0] == "op":
                refs = [scope[name] for name in inst[3]]
                for value_id, _ in refs: uses[value_id] += 1
                ids = []
                for slot, (name, typ) in enumerate(inst[1]):
                    value_id = ("operation", ordinal, slot); ids.append(value_id)
                    scope[name] = (value_id, typ)
                nodes[ordinal] = {"inputs": [x[0] for x in refs], "outputs": ids,
                                  "total": is_total(inst, [x[1] for x in refs])}
            else:
                if inst[0] == "ret": names = inst[1]
                elif inst[0] == "jump": names = inst[2]
                else:
                    assert inst[0] == "branch"
                    names = [inst[1]] + inst[3] + inst[5]
                for name in names: uses[scope[name][0]] += 1
        queue = collections.deque(i for i, n in nodes.items() if n["total"]
                                  and all(uses[v] == 0 for v in n["outputs"]))
        gone = set()
        while queue:
            ordinal = queue.popleft()
            if ordinal in gone: continue
            node = nodes[ordinal]
            assert node["total"] and all(uses[v] == 0 for v in node["outputs"])
            gone.add(ordinal)
            for value_id in node["inputs"]:
                uses[value_id] -= 1
                assert uses[value_id] >= 0
                if value_id[0] == "operation":
                    parent = value_id[1]
                    p = nodes[parent]
                    if p["total"] and all(uses[v] == 0 for v in p["outputs"]):
                        queue.append(parent)
        if gone:
            removed[label] = sorted(gone)
            lines[label] = [line for i, line in enumerate(lines[label]) if i not in gone]
    return render(header, labels, headers, lines), removed

def optimize(before, vm):
    intermediate, folds = fold_body(before, vm)
    after, removed = peel_body(intermediate, vm)
    return intermediate, after, folds, removed
