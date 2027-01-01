"""Independent forward-use proof for deletion of total scalar HIA operations."""
import collections
import hashlib

class SemanticRefusal(AssertionError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(code + ": " + message)

def need(value, code, message):
    if not value:
        raise SemanticRefusal(code, message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def exact(raw, expected, label):
    need(pin(raw) == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
         "PIN", label)

def total_u64_scalar(inst, input_types):
    """A separate, deliberately narrow totality theorem; no producer facts."""
    need(inst[0] == "op", "TOTAL_OPCODE", "only an operation can be deleted")
    _, outputs, op, names, attrs = inst
    need(len(outputs) == 1, "TOTAL_RESULTS", "one scalar result")
    out = outputs[0][1]
    ins = tuple(input_types)
    need(len(ins) == len(names), "TOTAL_TYPES", "complete argument types")
    if op == "const":
        need(out == "u64" and ins == () and set(attrs) == {"value"},
             "TOTAL_TYPES", "unsigned64 literal shape")
        value = attrs["value"]
        need(type(value) is int and 0 <= value < (1 << 64),
             "TOTAL_LITERAL", "literal is in the complete u64 domain")
        theorem = "closed unsigned64 literal; original VM result-type check succeeds"
    else:
        need(attrs == {}, "TOTAL_ATTRIBUTES", "no unproved semantic attributes")
        if op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
            need(out == "u64" and ins == ("u64", "u64"), "TOTAL_TYPES", op)
            theorem = "unsigned64 ring operation modulo 2^64; no checked/division/shift form"
        elif op in ("bit.and", "bit.or"):
            need(out == "u64" and ins == ("u64", "u64"), "TOTAL_TYPES", op)
            theorem = "bitwise operation stays within unsigned64"
        elif op in ("bool.and", "bool.or"):
            need(out == "bool" and ins == ("bool", "bool"), "TOTAL_TYPES", op)
            theorem = "Boolean truth-table operation"
        elif op in ("compare.eq", "compare.ne", "compare.lt", "compare.le",
                    "compare.gt", "compare.ge"):
            need(out == "bool" and ins == ("u64", "u64"), "TOTAL_TYPES", op)
            theorem = "total comparison on the complete unsigned64 domain"
        elif op == "select":
            need(out == "u64" and ins == ("bool", "u64", "u64"),
                 "TOTAL_TYPES", op)
            theorem = "Boolean selection between two unsigned64 values"
        else:
            raise SemanticRefusal("TOTAL_OPCODE", "unproved or potentially observable/trapping opcode " + op)
    return {"opcode": op, "input_types": list(ins), "output_type": out,
            "attributes": attrs, "theorem": theorem,
            "no_memory_call_control_or_possible_trap": True}

def textual_blocks(raw, parser):
    text = raw.decode("ascii")
    lines = text.splitlines()
    frame = parser.parse(text)
    need(lines and lines[-1] == "end" and raw.endswith(b"\nend\n"), "STRUCTURE", "complete function")
    headers = {}; blocks = {}; current = None
    for line in lines[1:-1]:
        match = parser.BLOCK.fullmatch(line)
        if match:
            current = match[1]
            headers[current] = line
            blocks[current] = []
        else:
            need(current is not None, "STRUCTURE", "instruction has a block")
            blocks[current].append(line)
    need(list(blocks) == list(frame["blocks"]), "STRUCTURE", "complete block order")
    for label, code in blocks.items():
        need(len(code) == len(frame["blocks"][label]["code"]),
             "STRUCTURE", "one complete textual line per parsed instruction")
    return frame, lines[0], headers, blocks

def forward_graph(frame, ordinal_maps=None):
    """Build def-to-use edges in source order, resetting bindings at every block."""
    need(frame["entry"] in frame["blocks"] and
         frame["params"] == frame["blocks"][frame["entry"]]["params"],
         "ENTRY", "function ABI is the entry block ABI")
    operations = {}; consumers = collections.defaultdict(list); inputs = {}
    terminals = {}; values = {}
    for label, block in frame["blocks"].items():
        names = [name for name, typ in block["params"]]
        need(len(set(names)) == len(names), "PARAMETERS", "unique block formals")
        scope = {}
        for slot, (name, typ) in enumerate(block["params"]):
            value = (label, "parameter", slot, 0)
            scope[name] = (value, typ)
            values[value] = {"name": name, "type": typ}
        need(block["code"] and block["code"][-1][0] in ("jump", "branch", "ret"),
             "TERMINATOR", "one terminal instruction at the end")
        for local_ordinal, inst in enumerate(block["code"]):
            ordinal = local_ordinal if ordinal_maps is None else ordinal_maps[label][local_ordinal]
            key = (label, ordinal)
            def operands(names, role):
                result = []
                for argument, name in enumerate(names):
                    need(name in scope, "UNDEFINED_OPERAND", label + "/" + str(ordinal) + "/" + name)
                    value, typ = scope[name]
                    result.append((value, typ))
                    consumers[value].append({"kind": role, "block": label, "ordinal": ordinal,
                                             "argument": argument})
                return result
            if inst[0] == "op":
                refs = operands(inst[3], "op")
                inputs[key] = refs
                output_values = []
                for slot, (name, typ) in enumerate(inst[1]):
                    value = (label, "operation", ordinal, slot)
                    need(value not in values, "DEFINITION", "unique result identity")
                    values[value] = {"name": name, "type": typ}
                    scope[name] = (value, typ)
                    output_values.append(value)
                operations[key] = {"instruction": inst, "input_types": [t for v, t in refs],
                                   "inputs": [v for v, t in refs], "outputs": output_values}
            else:
                need(local_ordinal == len(block["code"]) - 1, "TERMINATOR", "no ignored following instruction")
                if inst[0] == "ret":
                    refs = operands(inst[1], "terminal")
                    need([t for v, t in refs] == frame["returns"], "RETURN_TYPES", "whole return ABI")
                    terminals[key] = {"instruction": inst, "inputs": refs}
                else:
                    refs = []
                    edges = [(inst[1], inst[2])] if inst[0] == "jump" else [(inst[2], inst[3]), (inst[4], inst[5])]
                    if inst[0] == "branch":
                        test = operands([inst[1]], "terminal")
                        need(test[0][1] == "bool", "BRANCH_TYPE", "Boolean branch")
                        refs.extend(test)
                    else:
                        need(inst[0] == "jump", "TERMINATOR", "known terminal")
                    for target, names in edges:
                        need(target in frame["blocks"], "EDGE", "existing target")
                        args = operands(names, "terminal")
                        need([t for v, t in args] == [t for n, t in frame["blocks"][target]["params"]],
                             "EDGE_TYPES", "whole ordered target ABI")
                        refs.extend(args)
                    terminals[key] = {"instruction": inst, "inputs": refs}
    return {"operations": operations, "consumers": consumers, "inputs": inputs,
            "terminals": terminals, "values": values}

def check_deletion(before, after, expected_before, expected_after, parser, declared_removed=None):
    exact(before, expected_before, "complete before function")
    exact(after, expected_after, "complete after function")
    old, old_header, old_headers, old_lines = textual_blocks(before, parser)
    new, new_header, new_headers, new_lines = textual_blocks(after, parser)
    need(old_header == new_header and old_headers == new_headers and
         list(old["blocks"]) == list(new["blocks"]), "FUNCTION_FRAME",
         "entire function header, block formals, block order and effects")
    removed = {}; ordinal_maps = {}; kept = []
    for label in old["blocks"]:
        needle = 0; gone = []; mapping = []
        for ordinal, line in enumerate(old_lines[label]):
            if needle < len(new_lines[label]) and line == new_lines[label][needle]:
                mapping.append(ordinal); kept.append((label, ordinal)); needle += 1
            else:
                need(old["blocks"][label]["code"][ordinal][0] == "op",
                     "TERMINAL_DELETION", "terminal/control line cannot be deleted")
                gone.append(ordinal)
        need(needle == len(new_lines[label]), "PROJECTION", "after is an exact deletion-only projection")
        if gone:
            removed[label] = gone
        ordinal_maps[label] = mapping
    if declared_removed is not None:
        expected = {k: v for k, v in declared_removed.items() if v}
        need(removed == expected, "REMOVAL_CENSUS", "independently inferred exact removed positions")
    dropped = {(label, ordinal) for label, ordinals in removed.items() for ordinal in ordinals}
    need(dropped, "EMPTY_CHANGE", "a changed function removes an operation")
    graph = forward_graph(old)
    facts = {}
    for key in sorted(dropped):
        node = graph["operations"][key]
        facts[key] = total_u64_scalar(node["instruction"], node["input_types"])
    traces = []
    for root_key in sorted(dropped):
        root_node = graph["operations"][root_key]
        queue = collections.deque(root_node["outputs"]); seen = set(); edges = []
        while queue:
            value = queue.popleft()
            if value in seen:
                continue
            seen.add(value)
            for user in graph["consumers"].get(value, []):
                need(user["kind"] == "op", "FORWARD_REACHES_TERMINAL",
                     "deleted value reaches a return, branch or jump argument")
                target = (user["block"], user["ordinal"])
                need(target in dropped, "FORWARD_REACHES_RETAINED",
                     "deleted value reaches a retained operation")
                next_node = graph["operations"][target]
                total_u64_scalar(next_node["instruction"], next_node["input_types"])
                need(target[0] == value[0] and target[1] > value[2],
                     "FORWARD_ORDER", "strict forward local def-use edge")
                edges.append({"from": list(value), "consumer": [target[0], target[1]],
                              "argument": user["argument"]})
                queue.extend(next_node["outputs"])
        traces.append({"root": list(root_key), "visited_values": [list(x) for x in sorted(seen)],
                       "forward_edges": edges, "only_deleted_total_scalars_reachable": True})
    after_graph = forward_graph(new, ordinal_maps)
    for key in kept:
        if key in graph["operations"]:
            need(after_graph["operations"][key]["instruction"] == graph["operations"][key]["instruction"] and
                 after_graph["inputs"][key] == graph["inputs"][key],
                 "RETAINED_BINDING", "every retained operation and resolved operand identity unchanged")
        else:
            need(after_graph["terminals"][key] == graph["terminals"][key],
                 "TERMINAL_BINDING", "every retained terminal and resolved operand identity unchanged")
    return {"function": old["name"], "removed_operations": len(dropped),
            "independently_inferred_removed_ordinals": removed,
            "total_scalar_facts": [{"block": k[0], "ordinal": k[1], **facts[k]} for k in sorted(facts)],
            "forward_traces": traces,
            "all_retained_operations_and_resolved_operands_unchanged": True,
            "all_ABI_block_parameters_terminals_and_control_edges_unchanged": True,
            "producer_typed_dead_scalar_facts_used_as_authority": False}

