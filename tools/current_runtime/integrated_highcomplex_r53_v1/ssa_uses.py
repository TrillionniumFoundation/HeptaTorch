"""Complete block-local operand binding and CFG/call signature checks for HIA.

This supplements, and does not replace, the original native compiler, SSA slot
checker, and declaration uniqueness checker. Every non-discard operand must
refer to an earlier definition in its own block. Branch destinations, block
argument types, call signatures, and return types are checked independently.
"""
import hashlib
import json
import re

NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
TYPED = re.compile(rb"(" + NAME + rb"):(" + NAME + rb")")
HEADER = re.compile(rb"fn (" + NAME + rb")\(([^\n]*)\) -> \(([^\n]*)\) "
                    rb"effects\(([^\n]*)\) entry\((" + NAME + rb")\)\n")
BLOCK = re.compile(rb"block (" + NAME + rb")\(([^\n]*)\)")
INSTRUCTION = re.compile(rb"([A-Za-z_][A-Za-z_0-9.]*)\(([^()]*)\)(?: (\{.*\}))?")
BRANCH = re.compile(rb"branch (" + NAME + rb") (" + NAME + rb")\(([^()]*)\) "
                    rb"(" + NAME + rb")\(([^()]*)\)")
JUMP = re.compile(rb"jump (" + NAME + rb")\(([^()]*)\)")
RETURN = re.compile(rb"ret\(([^()]*)\)")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def typed(raw):
    if raw.startswith(b"("):
        need(raw.endswith(b")"), "complete parenthesized result list")
        raw = raw[1:-1]
    rows = []
    for part in raw.split(b",") if raw else ():
        match = TYPED.fullmatch(part)
        need(match is not None, "complete typed declaration")
        rows.append(match.groups())
    return rows


def operands(raw):
    rows = raw.split(b",") if raw else []
    need(all(re.fullmatch(NAME, row) and row != b"_" for row in rows),
         "complete named operands; discard cannot be read")
    return rows


def inspect_function(body, signatures):
    header = HEADER.match(body)
    need(header is not None and body.endswith(b"\nend\n"), "complete HIA definition")
    blocks = {}
    for line in body[header.end():].splitlines():
        if line.startswith(b"block "):
            match = BLOCK.fullmatch(line)
            need(match is not None and match[1] not in blocks, "complete unique block header")
            blocks[match[1]] = typed(match[2])
    need(header[5] in blocks and blocks[header[5]] == typed(header[2]),
         "formal and entry binding identity")
    result_types = tuple(header[3].split(b",")) if header[3] else ()
    violations = []
    local = {}
    block = None
    ended = False
    operand_count = instruction_count = edge_count = call_count = 0

    def problem(kind, **details):
        violations.append({"kind": kind, "line": line_no,
                           "block": None if block is None else block.decode(), **details})

    def read_values(values):
        nonlocal operand_count
        operand_count += len(values)
        types = []
        for name in values:
            value_type = local.get(name)
            if value_type is None:
                problem("undefined_or_nonlocal_operand", name=name.decode())
            types.append(value_type)
        return tuple(types)

    def check_types(actual, expected, kind, **details):
        if len(actual) != len(expected) or any(a is not None and a != e for a, e in zip(actual, expected)):
            problem(kind, actual=[None if a is None else a.decode() for a in actual],
                    expected=[e.decode() for e in expected], **details)

    def edge(target, values):
        nonlocal edge_count
        edge_count += 1
        actual = read_values(operands(values))
        if target not in blocks:
            problem("undefined_block", target=target.decode())
        else:
            check_types(actual, tuple(t for _, t in blocks[target]),
                        "block_argument_signature", target=target.decode())

    for line_no, line in enumerate(body[header.end():].splitlines(), 2):
        if line.startswith(b"block "):
            if block is not None and not ended:
                problem("unterminated_block")
            match = BLOCK.fullmatch(line)
            block = match[1]
            local = {name: type_name for name, type_name in blocks[block] if name != b"_"}
            ended = False
        elif line == b"end":
            if not ended:
                problem("unterminated_block")
        else:
            need(block is not None and line.startswith(b"  "), "complete block instruction")
            if ended:
                problem("instruction_after_terminator")
            if b" = " in line:
                lhs, rhs = line[2:].split(b" = ", 1)
                match = INSTRUCTION.fullmatch(rhs)
                need(match is not None, "complete HIA operation")
                declared = [] if lhs == b"_" else typed(lhs)
                actual = read_values(operands(match[2]))
                attributes = json.loads(match[3]) if match[3] else {}
                need(isinstance(attributes, dict), "operation attributes object")
                instruction_count += 1
                if match[1] == b"call":
                    call_count += 1
                    name = attributes.get("function")
                    if name not in signatures:
                        problem("undefined_callee", callee=name)
                    else:
                        parameters, results, _ = signatures[name]
                        check_types(actual, parameters, "call_argument_signature", callee=name)
                        if lhs != b"_":
                            check_types(tuple(t for _, t in declared), results,
                                        "call_result_signature", callee=name)
                for name, type_name in declared:
                    if name != b"_":
                        local[name] = type_name
            else:
                statement = line[2:]
                branch = BRANCH.fullmatch(statement)
                jump = JUMP.fullmatch(statement)
                result = RETURN.fullmatch(statement)
                if branch:
                    check_types(read_values([branch[1]]), (b"bool",), "branch_condition_type")
                    edge(branch[2], branch[3]); edge(branch[4], branch[5])
                elif jump:
                    edge(jump[1], jump[2])
                elif result:
                    check_types(read_values(operands(result[1])), result_types, "return_signature")
                else:
                    raise ValueError("unparsed HIA terminator")
                ended = True
    return {"function": header[1].decode(), "source": pin(body),
            "status": "FAIL_OPERAND_BINDING" if violations else "PASS_OPERAND_BINDING",
            "blocks": len(blocks), "instructions": instruction_count,
            "operands": operand_count, "edges": edge_count, "calls": call_count,
            "violations": violations}


def scan(builder, runtime, units):
    parsed = builder.parse_source(runtime)
    aggregate_signatures = dict(parsed["signatures"])
    for entry, raw, unit in units:
        for name in unit["exports"]:
            signature = unit["signatures"][name]
            need(name not in aggregate_signatures or aggregate_signatures[name] == signature,
                 "aggregate and physical export signature identity")
            aggregate_signatures[name] = signature
    aggregate = [inspect_function(body, aggregate_signatures) for body in parsed["definitions"].values()]
    physical = []
    for entry, raw, supplied in units:
        checked = builder.parse_source(raw, unit=True)
        need(checked == supplied, "complete physical source parse identity")
        physical.append({"name": entry["name"], "source": pin(raw),
                         "functions": [inspect_function(body, checked["signatures"])
                                       for body in checked["definitions"].values()]})
    violations = [{"scope": "aggregate", "function": row["function"], **v}
                  for row in aggregate for v in row["violations"]]
    violations += [{"scope": unit["name"], "function": row["function"], **v}
                   for unit in physical for row in unit["functions"] for v in row["violations"]]
    return {"schema": "heptatorch.complete-hia-operand-binding.r53.v1",
            "status": "FAIL_COMPLETE_OPERAND_BINDING" if violations else "PASS_COMPLETE_OPERAND_BINDING",
            "runtime": pin(runtime), "aggregate_functions": len(aggregate),
            "unit_count": len(physical),
            "unit_function_instances": sum(len(u["functions"]) for u in physical),
            "aggregate_operands": sum(row["operands"] for row in aggregate),
            "aggregate": aggregate, "units": physical, "violations": violations,
            "compiler_executed": False, "native_executed": False,
            "checks": ["complete syntax consumption", "block-local prior definitions",
                       "branch predicates", "branch targets and argument types",
                       "call argument and result types", "return types", "block termination"]}


def controls():
    base = (b'fn control(s:u64,p:bool) -> (u64) effects() entry(start)\n'
            b'block start(s:u64,p:bool)\n  one:u64 = const() {"value":1}\n'
            b'  value:u64 = call(s,one) {"function":"add"}\n'
            b'  branch p done(value) done(s)\n'
            b'block done(result:u64)\n  ret(result)\nend\n')
    signatures = {"control": ((b"u64", b"bool"), (b"u64",), ()),
                  "add": ((b"u64", b"u64"), (b"u64",), ())}
    need(not inspect_function(base, signatures)["violations"], "positive binding control")
    attribute = base.replace(b'{"value":1}', b'{"value":1,"label":"missing,other:u64"}')
    need(not inspect_function(attribute, signatures)["violations"], "attribute strings are not operands")
    mutants = [
        ("missing_definition", base.replace(b'  one:u64 = const() {"value":1}\n', b''),
         "undefined_or_nonlocal_operand"),
        ("forward_definition", base.replace(
            b'  one:u64 = const() {"value":1}\n  value:u64 = call(s,one) {"function":"add"}\n',
            b'  value:u64 = call(s,one) {"function":"add"}\n  one:u64 = const() {"value":1}\n'),
         "undefined_or_nonlocal_operand"),
        ("nonlocal_definition", base.replace(b'ret(result)', b'ret(value)'),
         "undefined_or_nonlocal_operand"),
        ("branch_arity", base.replace(b'done(value)', b'done(value,s)'), "block_argument_signature"),
        ("branch_type", base.replace(b'done(value)', b'done(p)'), "block_argument_signature"),
        ("branch_target", base.replace(b'done(value)', b'absent(value)'), "undefined_block"),
        ("condition_type", base.replace(b'branch p ', b'branch s '), "branch_condition_type"),
        ("call_argument", base.replace(b'call(s,one)', b'call(s,p)'), "call_argument_signature"),
        ("call_result", base.replace(b'value:u64 = call', b'value:bool = call'), "call_result_signature"),
        ("return_type", base.replace(b'fn control(s:u64,p:bool) -> (u64)',
                                    b'fn control(s:u64,p:bool) -> (bool)'), "return_signature"),
        ("after_terminator", base.replace(b'block done(result:u64)',
              b'  late:u64 = const() {"value":0}\nblock done(result:u64)'), "instruction_after_terminator"),
    ]
    rows = []
    for name, raw, expected in mutants:
        result = inspect_function(raw, signatures)
        need(any(v["kind"] == expected for v in result["violations"]), "negative binding control: " + name)
        rows.append({"name": name, "source": pin(raw), "expected_rejection": expected,
                     "violations": result["violations"]})
    return {"status": "PASS_OPERAND_BINDING_CONTROLS", "positive_controls": 2,
            "negative_controls": len(rows), "controls": rows, "base": pin(base)}
