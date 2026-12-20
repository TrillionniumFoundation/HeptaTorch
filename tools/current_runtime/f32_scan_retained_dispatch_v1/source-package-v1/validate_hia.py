from __future__ import annotations

import re


HEADER = re.compile(r"^fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z0-9_]+)\)$")
FUNCTION = re.compile(r"^fn ([A-Za-z0-9_]+)\(.*?^end\n", re.M | re.S)
BLOCK = re.compile(r"^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n", re.M)
ASSIGN = re.compile(r"^(?:([A-Za-z0-9_]+):([A-Za-z0-9_]+)|(_)) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$")
BRANCH = re.compile(r"^branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$")
JUMP = re.compile(r"^jump ([A-Za-z0-9_]+)\(([^)]*)\)$")
RETURN = re.compile(r"^ret\(([^)]*)\)$")


def fields(raw):
    if not raw:
        return []
    return [tuple(item.split(":", 1)) for item in raw.split(",")]


def operands(raw):
    return [] if not raw else raw.split(",")


def index_functions(source):
    found = list(FUNCTION.finditer(source))
    result = {m.group(1): m.group(0) for m in found}
    assert len(result) == len(found), "duplicate function names"
    assert len(re.findall(r"^fn ", source, re.M)) == len(result), "unparsed function"
    return result


def signatures(functions):
    result = {}
    for name, body in functions.items():
        match = HEADER.fullmatch(body.splitlines()[0])
        assert match and match.group(1) == name, name
        result[name] = (fields(match.group(2)), operands(match.group(3)))
    return result


def validate(body, table):
    import json
    header = HEADER.fullmatch(body.splitlines()[0])
    assert header
    name, raw_params, raw_results, effects, entry = header.groups()
    blocks_list = list(BLOCK.finditer(body))
    blocks = {m.group(1): fields(m.group(2)) for m in blocks_list}
    assert len(blocks) == len(blocks_list), name
    assert entry in blocks and [t for _, t in blocks[entry]] == [t for _, t in fields(raw_params)], name
    assert set(effects.split(",")) <= {"read", "write", "trap"}
    edges = {}
    calls = []
    assignment_count = 0

    for i, match in enumerate(blocks_list):
        block_name = match.group(1)
        start = match.end()
        stop = blocks_list[i + 1].start() if i + 1 < len(blocks_list) else body.rfind("end\n")
        lines = [line.strip() for line in body[start:stop].splitlines() if line.strip()]
        values = dict(fields(match.group(2)))
        assert len(values) == len(fields(match.group(2))), (name, block_name)
        terminated = False
        edges[block_name] = []

        def kinds(args):
            assert all(arg in values for arg in args), (name, block_name, "undefined operand", [a for a in args if a not in values])
            return [values[arg] for arg in args]

        def target(target_name, args):
            assert target_name in blocks, (name, block_name, target_name)
            assert kinds(args) == [t for _, t in blocks[target_name]], (name, block_name, "branch arguments", target_name)
            edges[block_name].append(target_name)

        for line in lines:
            assert not terminated, (name, block_name, "instruction after terminator")
            assignment = ASSIGN.fullmatch(line)
            if assignment:
                identifier, kind, ignored, operation, raw_arguments, raw_attrs = assignment.groups()
                arguments = operands(raw_arguments)
                types = kinds(arguments)
                attrs = json.loads(raw_attrs) if raw_attrs else None
                expected = None
                if operation == "const":
                    assert not arguments and kind in {"u64", "usize", "bool"}
                    assert isinstance(attrs, dict) and set(attrs) == {"value"}
                    assert isinstance(attrs["value"], (int, bool))
                    if kind == "u64":
                        assert 0 <= attrs["value"] < 1 << 64
                    expected = kind
                elif operation == "call":
                    assert isinstance(attrs, dict) and set(attrs) == {"function"}
                    callee = attrs["function"]
                    assert callee in table, (name, callee)
                    callee_params, callee_returns = table[callee]
                    assert types == [t for _, t in callee_params], (name, block_name, callee, types, callee_params)
                    assert len(callee_returns) == 1
                    expected = callee_returns[0]
                    calls.append(callee)
                elif operation.startswith("compare."):
                    assert len(types) == 2 and types[0] == types[1]
                    assert operation[8:] in {"eq", "ne", "lt", "le", "gt", "ge"}
                    expected = "bool"
                elif operation in {"bool.and", "bool.or"}:
                    assert types == ["bool", "bool"]
                    expected = "bool"
                elif operation == "select":
                    assert len(types) == 3 and types[0] == "bool" and types[1] == types[2]
                    expected = types[1]
                elif operation in {"int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked", "int.rem.checked", "int.shl.checked", "int.shr.checked", "bit.and", "bit.or", "bit.xor"}:
                    assert len(types) == 2 and types[0] == types[1] and types[0] in {"u64", "usize"}
                    expected = types[0]
                elif operation == "buffer.len":
                    assert types == ["mutbuf"] or types == ["buf"]
                    expected = "usize"
                elif operation == "int.cast":
                    assert len(types) == 1 and types[0] in {"u8", "u64", "usize", "bool"}
                    assert kind in {"u8", "u64", "usize"} and attrs == {"mode": "wrap"}
                    expected = kind
                else:
                    raise AssertionError((name, block_name, "unknown operation", operation))
                assert ignored is None and kind == expected, (name, block_name, kind, expected, operation)
                assert identifier not in values, (name, block_name, "SSA redefinition", identifier)
                values[identifier] = kind
                assignment_count += 1
                continue
            jump = JUMP.fullmatch(line)
            if jump:
                target(jump.group(1), operands(jump.group(2)))
                terminated = True
                continue
            branch = BRANCH.fullmatch(line)
            if branch:
                condition, first, first_args, second, second_args = branch.groups()
                assert kinds([condition]) == ["bool"]
                target(first, operands(first_args))
                target(second, operands(second_args))
                terminated = True
                continue
            ret = RETURN.fullmatch(line)
            if ret:
                assert kinds(operands(ret.group(1))) == operands(raw_results), (name, block_name, "return type")
                terminated = True
                continue
            raise AssertionError((name, block_name, "unparsed instruction", line))
        assert terminated, (name, block_name, "unterminated block")

    reachable = set()
    pending = [entry]
    while pending:
        block = pending.pop()
        if block not in reachable:
            reachable.add(block)
            pending.extend(edges[block])
    assert reachable == set(blocks), (name, "unreachable blocks", sorted(set(blocks) - reachable))
    return {"function": name, "blocks": len(blocks), "assignments": assignment_count, "calls": calls, "all_blocks_reachable": True, "types_and_targets_verified": True}
