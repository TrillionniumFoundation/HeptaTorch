"""Same-block common total scalar values, with fresh canonical result names.

Only the original finite unsigned/Boolean total-op whitelist can be merged.
Calls, memory, checked/division/shift and floating operations are never merged.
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

def operation_line(line, inst, names, outputs, vm):
    left, right = line[2:].split(" = ", 1)
    match = vm.EXPR.fullmatch(right)
    assert match
    if names != inst[3]:
        right = right[:match.start(2)] + ",".join(names) + right[match.end(2):]
    if outputs != inst[1]:
        left = ",".join(name + ":" + typ for name, typ in outputs)
    return "  " + left + " = " + right

def terminal_line(line, inst, scope):
    mapped = lambda names: [scope[n] for n in names]
    if inst[0] == "ret":
        names = mapped(inst[1])
        return line if names == inst[1] else "  ret(" + ",".join(names) + ")"
    if inst[0] == "jump":
        names = mapped(inst[2])
        return line if names == inst[2] else "  jump " + inst[1] + "(" + ",".join(names) + ")"
    assert inst[0] == "branch"
    test = scope[inst[1]]; yes = mapped(inst[3]); no = mapped(inst[5])
    if test == inst[1] and yes == inst[3] and no == inst[5]:
        return line
    return ("  branch " + test + " " + inst[2] + "(" + ",".join(yes) + ") " +
            inst[4] + "(" + ",".join(no) + ")")

def optimize(before, vm):
    frame, header, labels, headers, lines = split_text(before, vm)
    all_names = set()
    for block in frame["blocks"].values():
        all_names.update(name for name, typ in block["params"])
        for inst in block["code"]:
            if inst[0] == "op":
                all_names.update(name for name, typ in inst[1]); all_names.update(inst[3])
    plan = {}; serial = 0
    for label in labels:
        block = frame["blocks"][label]
        next_class = 0; scope = {}; expressions = {}; groups = {}
        for name, typ in block["params"]:
            scope[name] = (next_class, typ); next_class += 1
        assert len(scope) == len(block["params"])
        for ordinal, inst in enumerate(block["code"]):
            if inst[0] != "op": continue
            inputs = [scope[name] for name in inst[3]]
            if is_total(inst, [typ for cls, typ in inputs]):
                key = (inst[2], inst[1][0][1],
                       json.dumps(inst[4], sort_keys=True, separators=(",", ":"), allow_nan=False),
                       tuple(cls for cls, typ in inputs))
                if key not in expressions:
                    expressions[key] = next_class; next_class += 1
                value_class = expressions[key]
                groups.setdefault(value_class, []).append(ordinal)
                scope[inst[1][0][0]] = (value_class, inst[1][0][1])
            else:
                for name, typ in inst[1]:
                    scope[name] = (next_class, typ); next_class += 1
        selected = {}
        for ordinals in groups.values():
            if len(ordinals) < 2: continue
            while True:
                fresh = "_cs" + str(serial); serial += 1
                if fresh not in all_names: break
            all_names.add(fresh)
            for ordinal in ordinals:
                selected[ordinal] = (fresh, ordinal == ordinals[0])
        if selected: plan[label] = selected
    if not plan: return before, before, [], {}
    changed = {}; removed = {}
    for label in labels:
        block = frame["blocks"][label]
        scope = {name:name for name, typ in block["params"]}
        selected = plan.get(label, {}); emitted = []; gone = []
        for ordinal, inst in enumerate(block["code"]):
            line = lines[label][ordinal]
            if inst[0] == "op":
                names = [scope[name] for name in inst[3]]
                outputs = [list(x) for x in inst[1]]
                if ordinal in selected:
                    fresh, keep = selected[ordinal]
                    assert len(outputs) == 1
                    original_name, typ = outputs[0]
                    scope[original_name] = fresh
                    if not keep:
                        gone.append(ordinal); continue
                    outputs = [[fresh, typ]]
                else:
                    for name, typ in outputs: scope[name] = name
                emitted.append(operation_line(line, inst, names, outputs, vm))
            else:
                emitted.append(terminal_line(line, inst, scope))
        changed[label] = emitted
        if gone: removed[label] = gone
    return before, render(header, labels, headers, changed), [], removed
