"""Read complete frozen HIA and conservatively enumerate selected query paths.

This is static source analysis. It does not execute HIA, native code or a model.
Unknown values retain both successors. The common entry/GC invariants require
the accompanying source review; this file never labels them primitive reads.
"""
import collections
import hashlib
import json
import pathlib
import re
import struct

ROOT = pathlib.Path(__file__).resolve().parent
PIN = (15712633, "8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395")
UNKNOWN = "?"
MASK = (1 << 64) - 1
PURE_PRIMITIVES = {
    "const", "int.add.checked", "int.add.wrap", "int.sub.checked", "int.sub.wrap",
    "int.mul.checked", "int.mul.wrap", "int.div.checked", "int.rem.checked",
    "int.shl.checked", "int.shr.checked", "int.cast", "bit.and", "bit.or",
    "bit.xor", "bool.and", "bool.or", "bool.not", "compare.eq", "compare.ne",
    "compare.ge", "compare.gt", "compare.le", "compare.lt", "select",
    "buffer.len", "buffer.load", "call",
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()


def create(name, raw):
    path = ROOT / name
    if path.exists():
        assert path.read_bytes() == raw, ("existing bytes differ", name)
    else:
        with path.open("xb") as out:
            out.write(raw)
    assert path.read_bytes() == raw
    return {"name": name, **pin(raw)}


def parsed(source):
    starts = list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(", source))
    result = {}
    for i, start in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(source)
        text = source[start.start():end]
        header, *lines = text.splitlines()
        name = start.group(1)
        assert name not in result and text.rstrip().endswith("\nend")
        entry = re.search(r" entry\(([A-Za-z0-9_]+)\)$", header).group(1)
        blocks = {}
        current = None
        for line in lines:
            if line.startswith("block "):
                m = re.fullmatch(r"block ([A-Za-z0-9_]+)\((.*)\)", line)
                assert m
                label, arguments = m.groups()
                assert label not in blocks
                params = [a.split(":")[0] for a in arguments.split(",") if a]
                current = {"params": params, "lines": []}
                blocks[label] = current
            elif line.strip() and line != "end":
                assert current is not None
                current["lines"].append(line.strip())
        assert entry in blocks
        result[name] = {"text": text, "entry": entry, "blocks": blocks,
                        "calls": sorted(set(re.findall(r'\{"function":"([^"]+)"\}', text))),
                        "start": start.start(), "end": end}
    assert len(result) == 4470
    return result


def operation(op, args, attrs, packet):
    if op == "const":
        return attrs["value"]
    if op == "call":
        if attrs["function"] == "getr" and args[0] == "REQUEST" and isinstance(args[1], int):
            if not 0 <= args[1] <= len(packet) - 8:
                return UNKNOWN
            if args[1] == 40:
                return UNKNOWN  # The public handle is arbitrary, not exemplar 17.
            return struct.unpack_from("<Q", packet, args[1])[0]
        return UNKNOWN
    if op == "buffer.len":
        return len(packet) if args[0] == "REQUEST" else UNKNOWN
    if op == "bool.and" and False in args:
        return False
    if op == "bool.or" and True in args:
        return True
    if op == "select":
        return args[1] if args[0] is True else args[2] if args[0] is False else args[1] if args[1] == args[2] else UNKNOWN
    if any(not isinstance(a, (int, bool)) for a in args):
        return UNKNOWN
    if op == "int.cast":
        return args[0]
    if op.startswith("compare."):
        a, b = args
        return {"eq": a == b, "ne": a != b, "ge": a >= b,
                "gt": a > b, "le": a <= b, "lt": a < b}[op.split(".")[1]]
    if op == "bool.and": return bool(args[0] and args[1])
    if op == "bool.or": return bool(args[0] or args[1])
    if op == "bool.not": return not args[0]
    if op == "bit.and": return args[0] & args[1]
    if op == "bit.or": return args[0] | args[1]
    if op == "bit.xor": return args[0] ^ args[1]
    if op.startswith("int."):
        kind = op.split(".")[1]
        a, b = args
        if kind == "add": value = a + b
        elif kind == "sub": value = a - b
        elif kind == "mul": value = a * b
        elif kind == "div": value = a // b if b else UNKNOWN
        elif kind == "rem": value = a % b if b else UNKNOWN
        elif kind == "shl": value = a << b if b < 64 else UNKNOWN
        elif kind == "shr": value = a >> b if b < 64 else UNKNOWN
        else: raise AssertionError(op)
        if value == UNKNOWN: return UNKNOWN
        if op.endswith(".wrap"): return value & MASK
        return value if 0 <= value <= MASK else UNKNOWN
    return UNKNOWN


def walk(functions, name, arguments, packet):
    function = functions[name]
    incoming = {}
    todo = collections.deque()
    calls, edges, writes = {}, set(), set()

    def push(label, values):
        params = function["blocks"][label]["params"]
        assert len(params) == len(values), (name, label)
        prior = incoming.get(label)
        joined = tuple(values) if prior is None else tuple(a if a == b else UNKNOWN for a, b in zip(prior, values))
        if prior != joined:
            incoming[label] = joined
            todo.append(label)

    def target(text, environment):
        m = re.fullmatch(r"([A-Za-z0-9_]+)\((.*)\)", text)
        assert m, (name, text)
        label, values = m.groups()
        return label, [environment[v] for v in values.split(",") if v]

    push(function["entry"], arguments)
    visits = 0
    while todo:
        label = todo.popleft()
        block = function["blocks"][label]
        env = dict(zip(block["params"], incoming[label]))
        visits += 1
        assert visits <= 10000, (name, "abstract fixed point did not converge")
        for line in block["lines"]:
            if line.startswith("branch "):
                m = re.fullmatch(r"branch ([A-Za-z0-9_]+) (\w+\([^)]*\)) (\w+\([^)]*\))", line)
                assert m, (name, line)
                condition = env[m.group(1)]
                targets = [m.group(2)] if condition is True else [m.group(3)] if condition is False else [m.group(2), m.group(3)]
                for text in targets:
                    dest, values = target(text, env)
                    edges.add((label, dest))
                    push(dest, values)
                break
            if line.startswith("jump "):
                dest, values = target(line[5:], env)
                edges.add((label, dest))
                push(dest, values)
                break
            if line.startswith("ret("):
                break
            m = re.fullmatch(r"(.+?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
            assert m, (name, label, line)
            destinations, op, argument_text, attribute_text = m.groups()
            args = [env[v] for v in argument_text.split(",") if v]
            attrs = json.loads(attribute_text) if attribute_text else {}
            if op == "call":
                row = {"block": label, "function": attrs["function"], "arguments": args}
                calls[json.dumps(row, sort_keys=True)] = row
            if op not in PURE_PRIMITIVES:
                writes.add((label, op))
            value = operation(op, args, attrs, packet)
            for destination in destinations.split(","):
                env[destination.strip().split(":")[0]] = value
    return {"function": name, "arguments": arguments, "reachable_blocks": sorted(incoming),
            "edges": [list(e) for e in sorted(edges)], "calls": sorted(calls.values(), key=lambda x: json.dumps(x, sort_keys=True)),
            "direct_nonread_primitives": [list(w) for w in sorted(writes)], "abstract_block_visits": visits}


def main():
    raw = (ROOT / "runtime.hepta").read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == PIN
    functions = parsed(raw.decode("ascii"))
    routes = []
    for mode, action in [(4, 0), (6, 0), (7, 2), (7, 3)]:
        packet = b"HTINSP01" + struct.pack("<11Q", 1, 96, 1, 96, 17, mode, action, 0, 0, 0, 0)
        inputs = ["REQUEST", "OUTPUT", "OWNER", "WORK", 32, 32, 96]
        selected = []
        for name, args in [
            ("complex_command_refusal_v1", ["REQUEST", "OUTPUT", "OWNER", 32, 32]),
            ("publicinspect_typed_dispatch_v1", inputs),
        ]:
            selected.append(walk(functions, name, args, packet))
        if mode in (4, 6):
            for name, args in [
                ("publicinspect_scalar_dispatch_v1", inputs),
                ("publicinspect_view_v1", ["OWNER", UNKNOWN, mode]),
                ("publicinspect_lookup_v1", ["OWNER", UNKNOWN, 96, mode]),
                ("publicinspect_typed_body_v1", inputs),
            ]:
                selected.append(walk(functions, name, args, packet))
        else:
            selected.append(walk(functions, "native_f32_owned_graph_query_r46_v1", inputs, packet))
        routes.append({"mode": mode, "action": action, "packet": pin(packet), "selected_paths": selected})
    manual = {"getr", "putw", "finish_command", "publicinspect_typed_dispatch_v1",
              "publicinspect_scalar_dispatch_v1", "publicinspect_view_v1", "publicinspect_lookup_v1",
              "publicinspect_typed_body_v1", "native_f32_owned_graph_query_r46_v1"}
    roots = sorted({call["function"] for route in routes for path in route["selected_paths"] for call in path["calls"]} - manual)
    closure, todo = set(), list(roots)
    while todo:
        name = todo.pop()
        if name in closure: continue
        assert name in functions, ("selected helper is external", name)
        closure.add(name)
        todo.extend(functions[name]["calls"])
    primitives = collections.Counter()
    writes = []
    for name in sorted(closure):
        for line in functions[name]["text"].splitlines():
            m = re.match(r"\s*[^=]+ = ([A-Za-z0-9_.]+)\(", line)
            if not m: continue
            op = m.group(1)
            primitives[op] += 1
            if op not in PURE_PRIMITIVES:
                writes.append({"function": name, "primitive": op, "line": line.strip()})
    assert writes == [{"function": "putw", "primitive": "buffer.store", "line": "_ = buffer.store(v11,v23,v24)"}], writes
    source_names = sorted(closure | {p["function"] for r in routes for p in r["selected_paths"]} |
                          {"entry", "publicinspect_entry_v1", "publicinspect_ua_entry_v1", "publicinspect_frame_v1",
                           "finish_command", "graph_collect_since", "to_view_sync_requires", "ua_frame_family"})
    bundle = {"schema": "r54.inspection.full-hia-source-closure.v1", "runtime": pin(raw),
              "functions": [{"name": n, "source": functions[n]["text"],
                             "start": functions[n]["start"], "end": functions[n]["end"],
                             **pin(functions[n]["text"].encode())} for n in source_names]}
    report = {"schema": "r54.inspection.selected-path-static-audit.v1", "runtime": pin(raw),
              "all_functions": len(functions), "routes": routes, "helper_roots": roots,
              "helper_closure": sorted(closure), "helper_primitives": dict(sorted(primitives.items())),
              "helper_primitive_writes": writes, "native_executed": False,
              "public_handle_word_is_symbolic": True,
              "common_entry_gc_invariant_automatically_proved": False,
              "graph_owner_neutral_qualification": None}
    outputs = [create("HIA_EFFECTS_SOURCE_CLOSURE.json", encode(bundle)),
               create("HIA_SELECTED_PATHS.json", encode(report))]
    print(json.dumps({"outputs": outputs, "helper_functions": len(closure), "full_functions": len(source_names)}, sort_keys=True))


if __name__ == "__main__":
    main()
