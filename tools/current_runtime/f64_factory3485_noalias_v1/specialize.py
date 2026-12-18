"""Inline the fixed 60029 path, retaining each reachable original instruction.

This checks source relations, not HIA execution or numerical qualification.
"""
import hashlib
import json
import re

NAME = r"[A-Za-z_][A-Za-z_0-9]*"
HEAD = re.compile(r"fn (" + NAME + r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((" + NAME + r")\)\n")
BLOCK = re.compile(r"^block (" + NAME + r")\(([^\n]*)\)\n", re.M)
INS = re.compile(r"  (" + NAME + r"):([a-z0-9]+) = ([a-zA-Z0-9_.]+)\(([^)]*)\)(?: (\{[^\n]*\}))?\n")
EDGE = re.compile(r"(" + NAME + r")\(([^)]*)\)")
PARAMS = ("readbuf", "mutbuf", "mutbuf", "mutbuf", "u64", "u64", "u64")
VALUES = ("input_read", "output_write", "state_write", "unused_scratch", "record", "output_at", "floor")
HELPERS = ("f64factory60029_typed_command", "f64factory60029_scalar_typed_command", "f64factory60029_command")
PREFIXES = ("ff_typed_", "ff_scalar_", "ff_body_")


def need(ok, message):
    if not ok:
        raise ValueError("60029 alias-free specialization: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def params(text):
    pairs = [x.split(":") for x in text.split(",")] if text else []
    need(all(len(p) == 2 and re.fullmatch(NAME, p[0]) and re.fullmatch(NAME, p[1]) for p in pairs), "complete parameter declarations")
    return pairs


def arguments(text):
    return text.split(",") if text else []


def parse(raw):
    text = raw.decode("ascii")
    head = HEAD.match(text)
    need(head is not None and text.endswith("end\n"), "whole helper function")
    rows = list(BLOCK.finditer(text))
    need(rows and rows[0].start() == head.end(), "entry follows the complete function header")
    result = {}
    for i, match in enumerate(rows):
        finish = rows[i + 1].start() if i + 1 < len(rows) else len(text) - len("end\n")
        need(match[1] not in result, "unique complete block")
        lines = text[match.end():finish].splitlines(keepends=True)
        need(lines and all(line.endswith("\n") for line in lines), "complete block lines")
        result[match[1]] = dict(params=params(match[2]), lines=lines, original=text[match.start():finish])
    need(head[5] in result and params(head[2]) == result[head[5]]["params"], "identical ordered entry names")
    need(tuple(p[1] for p in params(head[2])) == PARAMS and head[3] == "u64"
         and head[4] == "read,write,trap", "the original seven-argument helper contract")
    return head, result


def same(a, b):
    return type(a) is type(b) and a == b


def evaluate(op, values, attributes):
    if op == "const":
        value = attributes["value"]
        need(type(value) is int and 0 <= value < 1 << 64, "original unsigned constant")
        return value
    if op == "call":
        if attributes["function"] == "getr" and values == ["input_read", "record"]:
            return 60029
        return None
    if op.startswith("compare.") and all(type(v) is int for v in values):
        need(len(values) == 2, "comparison arity")
        a, b = values
        return {"eq": a == b, "ne": a != b, "lt": a < b, "le": a <= b, "gt": a > b, "ge": a >= b}[op.split(".")[1]]
    if op == "bool.and":
        if any(v is False for v in values): return False
        if all(v is True for v in values): return True
    if op == "bool.or":
        if any(v is True for v in values): return True
        if all(v is False for v in values): return False
    if op == "bool.not" and type(values[0]) is bool:
        return not values[0]
    if op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap") and all(type(v) is int for v in values):
        a, b = values
        return {"int.add.wrap": a + b, "int.sub.wrap": a - b, "int.mul.wrap": a * b}[op] % (1 << 64)
    if op == "select" and type(values[0]) is bool:
        return values[1] if values[0] else values[2]
    return None


def analyse(raw):
    head, blocks = parse(raw)
    incoming = {head[5]: VALUES}
    pending = [head[5]]
    environments, decisions = {}, {}
    visits = 0
    while pending:
        visits += 1
        need(visits < 4096, "bounded fixed-source dataflow")
        name = pending.pop(0)
        block = blocks[name]
        env = dict(zip((p[0] for p in block["params"]), incoming[name], strict=True))
        for line in block["lines"][:-1]:
            match = INS.fullmatch(line)
            need(match is not None, "complete supported fixed helper instruction")
            args = arguments(match[4])
            need(all(arg in env for arg in args), "declared operands in their original block")
            env[match[1]] = evaluate(match[3], [env[arg] for arg in args], json.loads(match[5]) if match[5] else {})
        terminal = block["lines"][-1]
        edges, selected = [], None
        if terminal.startswith("  branch "):
            condition = terminal.split()[1]
            need(condition in env, "declared branch condition")
            edges = [(m[1], arguments(m[2])) for m in EDGE.finditer(terminal)]
            need(len(edges) == 2, "two complete branch edges")
            if type(env[condition]) is bool:
                selected = 0 if env[condition] else 1
                edges = [edges[selected]]
        elif terminal.startswith("  jump "):
            edges = [(m[1], arguments(m[2])) for m in EDGE.finditer(terminal)]
            need(len(edges) == 1, "one complete jump edge")
        else:
            need(re.fullmatch(r"  ret\(" + NAME + r"\)\n", terminal) is not None, "one complete original return")
        environments[name], decisions[name] = env, selected
        for target, actual in edges:
            need(target in blocks and len(actual) == len(blocks[target]["params"])
                 and all(v in env for v in actual), "every original full CFG edge")
            candidate = tuple(env[v] for v in actual)
            previous = incoming.get(target)
            merged = candidate if previous is None else tuple(a if same(a, b) else None for a, b in zip(previous, candidate, strict=True))
            if previous is None or not all(same(a, b) for a, b in zip(previous, merged, strict=True)):
                incoming[target] = merged
                if target not in pending: pending.append(target)
    return head, blocks, incoming, environments, decisions


def inline_helper(raw, prefix, next_target=None):
    head, blocks, incoming, environments, decisions = analyse(raw)
    scratch = {}
    for name, values in incoming.items():
        positions = [i for i, value in enumerate(values) if value == "unused_scratch"]
        need(positions == [3] and blocks[name]["params"][3][1] == "mutbuf", "only the unchanged fourth scratch capability is erased")
        scratch[name] = blocks[name]["params"][3][0]
    renames = {name: prefix + name for name in blocks}
    for block in blocks.values():
        renames.update({name: prefix + name for name, _ in block["params"]})
        for line in block["lines"][:-1]:
            match = INS.fullmatch(line)
            need(match is not None, "every original instruction is accounted for")
            renames[match[1]] = prefix + match[1]
    def renamed(text):
        return re.sub(NAME, lambda match: renames.get(match[0], match[0]), text)
    def edge_text(target, actual):
        need(target in incoming and len(actual) == len(blocks[target]["params"]), "reachable whole edge before erasure")
        need(actual[3] == scratch[current_name], "scratch is only forwarded to the same erased position")
        return target + "(" + ",".join(actual[:3] + actual[4:]) + ")"
    result, records, tail = [], [], []
    for current_name, block in blocks.items():
        if current_name not in incoming: continue
        row = dict(original_block=current_name, original=pin(block["original"].encode()),
                   scratch_parameter=block["params"][3][0], retained_instructions=[], branch_fold=None)
        new_params = block["params"][:3] + block["params"][4:]
        lines = ["block " + current_name + "(" + ",".join(":".join(p) for p in new_params) + ")\n"]
        instructions = list(block["lines"][:-1])
        terminal = block["lines"][-1]
        is_tail = next_target is not None and instructions and ('{"function":"' + next_target[0] + '"}') in instructions[-1]
        if is_tail:
            call = INS.fullmatch(instructions.pop())
            need(call is not None and call[3] == "call" and json.loads(call[5]) == {"function": next_target[0]}, "exact original tail call")
            args = arguments(call[4])
            need(len(args) == 7 and tuple(environments[current_name][a] for a in args) == VALUES
                 and terminal == "  ret(" + call[1] + ")\n", "whole original tail-call argument provenance and return")
            need(args[3] == scratch[current_name], "the erased scratch has no remaining call use")
            terminal = "  jump " + next_target[1] + "(" + ",".join(args[:3] + args[4:]) + ")\n"
            tail.append(dict(block=current_name, original_call=call[0], original_return=block["lines"][-1], replacement=terminal))
        for line in instructions:
            match = INS.fullmatch(line)
            need(scratch[current_name] not in arguments(match[4]), "no retained instruction consumes the erased scratch")
            lines.append(line)
            row["retained_instructions"].append(pin(line.encode()))
        if is_tail:
            lines.append(terminal)
        elif terminal.startswith("  branch "):
            condition = terminal.split()[1]
            edges = [(m[1], arguments(m[2])) for m in EDGE.finditer(terminal)]
            decision = decisions[current_name]
            if decision is None:
                lines.append("  branch " + condition + " " + " ".join(edge_text(t, a) for t, a in edges) + "\n")
            else:
                target, args = edges[decision]
                replacement = "  jump " + edge_text(target, args) + "\n"
                lines.append(replacement)
                row["branch_fold"] = dict(original=terminal, condition_value=environments[current_name][condition], replacement=replacement)
        elif terminal.startswith("  jump "):
            match = EDGE.search(terminal)
            lines.append("  jump " + edge_text(match[1], arguments(match[2])) + "\n")
        else:
            need(scratch[current_name] not in arguments(EDGE.search(terminal)[2]), "scratch is not returned")
            lines.append(terminal)
        rendered = renamed("".join(lines))
        need(not re.search(r"\b" + re.escape(prefix + scratch[current_name]) + r"\b", rendered), "erased scratch is absent from the whole block")
        result.append(rendered)
        row["derived_block"], row["derived"] = prefix + current_name, pin(rendered.encode())
        records.append(row)
    need((len(tail) == 1) == (next_target is not None), "all original cross-helper tail calls are accounted for")
    return "".join(result).encode(), dict(helper=head[1], prefix=prefix, input=pin(raw), output=pin("".join(result).encode()),
        assumption="immutable input opcode at original record is exactly 60029", complete_source_blocks=list(blocks),
        reachable_blocks=[name for name in blocks if name in incoming], unreachable_blocks=[name for name in blocks if name not in incoming],
        blocks=records, tail_calls=tail, compiler_executed=False, native_equivalence_claimed=False)


def derive(command, helpers, getr):
    need(tuple(helpers) == HELPERS, "all three fixed original helpers in order")
    need(b"buffer.load(" in getr and b" = call(" not in getr and b"buffer.store(" not in getr
         and b"borrow." not in getr and b"owner." not in getr, "the complete opcode reader has no calls or stores")
    allowed = {"const", "compare.lt", "int.add.wrap", "int.cast", "buffer.load", "int.mul.wrap", "int.shl.checked", "bit.or"}
    operations = set(re.findall(rb" = ([a-zA-Z0-9_.]+)\(", getr))
    need({x.decode() for x in operations} == allowed, "every opcode-reader instruction is an original pure computation or checked read")
    old = (b'  factory_result:u64 = call(fr,fo,fs,fs,frec,fat,ffloor) {"function":"f64factory60029_typed_command"}\n'
           b'  ret(factory_result)\n')
    need(command.count(old) == 1 and command.count(b'  branch selected factory(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)\n') == 1
         and b'  selected:bool = compare.eq(opcode,factory_opcode)\n' in command
         and b'  factory_opcode:u64 = const() {"value":60029}\n' in command
         and b'  opcode:u64 = call(r,rec) {"function":"getr"}\n' in command,
         "the original exact public 60029 selector and offending call")
    pieces, relations = [], []
    for i, name in enumerate(HELPERS):
        next_target = (HELPERS[i + 1], PREFIXES[i + 1] + "b0") if i + 1 < len(HELPERS) else None
        raw, relation = inline_helper(helpers[name], PREFIXES[i], next_target)
        pieces.append(raw)
        relations.append(relation)
    replacement = b"  jump ff_typed_b0(fr,fo,fs,frec,fat,ffloor)\n" + b"".join(pieces)
    offset = command.index(old)
    current = command[:offset] + replacement + command[offset + len(old):]
    need(current[:offset] + old + current[offset + len(replacement):] == command, "whole original public-command inverse")
    need(b'"function":"native_dropout"' not in replacement and b'"function":"f64factory60029_from_wire"' in replacement
         and b'"function":"publish_tensor"' in replacement and b'"function":"finish_command"' in replacement,
         "actual factory parsing, publication and cleanup remain; no unused RNG path is substituted")
    return current, dict(status="PASS_FIXED60029_INSTRUCTION_AND_CFG_SOURCE_RELATION_ONLY", original=pin(command), derived=pin(current),
        original_offset=offset, old_extent=pin(old), replacement_extent=pin(replacement),
        helpers=relations, original_getr=pin(getr), repeated_opcode_reads_retained=True,
        new_allocations=False, compiler_loan_checks_modified=False, old_helpers_modified=False,
        whole_old_dispatcher_suffix_unchanged=True, native_compiler_executed=False, numerical_qualification_transferred=False)
