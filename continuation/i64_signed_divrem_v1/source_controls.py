"""SOURCE-only controls for three complete I64 HIA function bodies."""
import hashlib
import json
import re
import types

MASK = (1 << 64) - 1
MIN = -(1 << 63)
MAX = (1 << 63) - 1
TARGETS = ("rankn_i64_binary_combine", "rankn_i64_default_fill", "rankn_i64_default_command")
SCHEMA = "heptatorch.i64-signed-divrem.source-controls.v1"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def tokens(value):
    return [] if not value else value.split(",")


def parameters(value):
    result = []
    for token in tokens(value):
        name, kind = token.split(":")
        need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) is not None, "parameter name")
        result.append((name, kind))
    need(len({name for name, _ in result}) == len(result), "unique block parameters")
    return result


def parse_function(raw, signatures):
    text = raw.decode("ascii")
    header = re.fullmatch(r"fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n([\s\S]*)end\n", text)
    need(header is not None, "complete HIA function")
    blocks, ordered, all_names = {}, [], set()
    current = None
    for line in header[6].splitlines():
        match = re.fullmatch(r"block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)", line)
        if match:
            name, args = match[1], parameters(match[2])
            need(name not in blocks and len(args) <= 16, "unique bounded block")
            need(all(name not in all_names for name, _ in args), "global SSA parameter uniqueness")
            all_names.update(name for name, _ in args)
            current = dict(parameters=args, instructions=[], terminator=None)
            blocks[name] = current
            ordered.append(name)
            continue
        need(current is not None and current["terminator"] is None, "instruction after terminator")
        match = re.fullmatch(r"  ([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*) = ([A-Za-z_.0-9]+)\(([^\n()]*)\)(?: (\{[^\n]*\}))?", line)
        if match:
            name, kind, operation, args, attrs = match[1], match[2], match[3], tokens(match[4]), match[5]
            need(name not in all_names, "global SSA result uniqueness")
            all_names.add(name)
            current["instructions"].append((name, kind, operation, args, json.loads(attrs) if attrs else {}))
            continue
        match = re.fullmatch(r"  ret\(([^\n]*)\)", line)
        if match:
            current["terminator"] = ("ret", tokens(match[1]))
            continue
        match = re.fullmatch(r"  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)", line)
        if match:
            current["terminator"] = ("jump", match[1], tokens(match[2]))
            continue
        match = re.fullmatch(r"  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^\n()]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^\n()]*)\)", line)
        need(match is not None, "complete bounded HIA instruction grammar")
        current["terminator"] = ("branch", match[1], match[2], tokens(match[3]), match[4], tokens(match[5]))
    need(header[5] in blocks and blocks[header[5]]["parameters"] == parameters(header[2]), "entry ABI")
    returned = tokens(header[3])
    edges = {}
    for name, block in blocks.items():
        available = dict(block["parameters"])
        for target, kind, operation, args, attrs in block["instructions"]:
            need(all(arg in available for arg in args), "block-local SSA use before definition")
            arg_types = [available[arg] for arg in args]
            if operation == "const":
                need(not args and set(attrs) == {"value"} and kind == "u64" and
                     type(attrs["value"]) is int and 0 <= attrs["value"] <= MASK, "typed u64 constant")
            elif operation == "call":
                need(set(attrs) == {"function"} and attrs["function"] in signatures, "declared original callee")
                signature = signatures[attrs["function"]]
                need(tuple(t.encode() for t in arg_types) == signature[0] and
                     signature[1] == (kind.encode(),), "complete call ABI")
            elif operation.startswith("compare."):
                need(not attrs and len(args) == 2 and arg_types[0] == arg_types[1] and kind == "bool"
                     and operation in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"),
                     "typed comparison")
            elif operation in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked", "int.rem.checked",
                               "bit.and", "bit.or"):
                need(not attrs and arg_types == ["u64", "u64"] and kind == "u64", "typed integer operation")
            elif operation in ("bool.and", "bool.or"):
                need(not attrs and arg_types == ["bool", "bool"] and kind == "bool", "typed boolean operation")
            else:
                need(operation == "select" and not attrs and len(args) == 3 and
                     arg_types[0] == "bool" and arg_types[1] == arg_types[2] == kind, "typed select")
            available[target] = kind
        term = block["terminator"]
        need(term is not None, "every complete block terminates")
        if term[0] == "ret":
            need(all(arg in available for arg in term[1]) and [available[arg] for arg in term[1]] == returned,
                 "exact return ABI")
            edges[name] = []
        else:
            jumps = [(term[1], term[2])] if term[0] == "jump" else [(term[2], term[3]), (term[4], term[5])]
            if term[0] == "branch":
                need(available.get(term[1]) == "bool", "boolean branch condition")
            for destination, args in jumps:
                need(destination in blocks and all(arg in available for arg in args) and
                     [available[arg] for arg in args] == [kind for _, kind in blocks[destination]["parameters"]],
                     "exact whole branch ABI")
            edges[name] = [destination for destination, _ in jumps]
    reached, pending = set(), [header[5]]
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(edges[name])
    need(reached == blocks.keys(), "all blocks reachable")
    return dict(name=header[1], entry=header[5], blocks=blocks, order=ordered,
                results=returned, SSA_names=len(all_names), edges=edges)


def execute_pure(function, arguments):
    block_name, values = function["entry"], list(arguments)
    for _ in range(16):
        block = function["blocks"][block_name]
        need(len(values) == len(block["parameters"]), "model block argument count")
        local = {name: value for (name, _), value in zip(block["parameters"], values)}
        for name, kind, operation, args, attrs in block["instructions"]:
            value_args = [local[arg] for arg in args]
            if operation == "const":
                value = attrs["value"]
            elif operation.startswith("compare."):
                left, right = value_args
                value = {"compare.eq": lambda: left == right, "compare.ne": lambda: left != right,
                         "compare.lt": lambda: left < right, "compare.le": lambda: left <= right,
                         "compare.gt": lambda: left > right, "compare.ge": lambda: left >= right}[operation]()
            elif operation == "select":
                value = value_args[1] if value_args[0] else value_args[2]
            elif operation in ("bool.and", "bool.or"):
                value = all(value_args) if operation == "bool.and" else any(value_args)
            elif operation in ("int.div.checked", "int.rem.checked"):
                need(value_args[1] != 0, "model detected an unguarded zero divisor")
                value = value_args[0] // value_args[1] if operation == "int.div.checked" else value_args[0] % value_args[1]
            else:
                need(operation in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or"),
                     "pure model may not call or touch memory")
                left, right = value_args
                value = {"int.add.wrap": lambda: left + right, "int.sub.wrap": lambda: left - right,
                         "int.mul.wrap": lambda: left * right, "bit.and": lambda: left & right,
                         "bit.or": lambda: left | right}[operation]() & MASK
            need(type(value) is (bool if kind == "bool" else int), "model exact result type")
            local[name] = value
        term = block["terminator"]
        if term[0] == "ret":
            need(len(term[1]) == 1, "pure model single result")
            return local[term[1][0]]
        if term[0] == "jump":
            block_name, values = term[1], [local[arg] for arg in term[2]]
        elif local[term[1]]:
            block_name, values = term[2], [local[arg] for arg in term[3]]
        else:
            block_name, values = term[4], [local[arg] for arg in term[5]]
    raise ValueError("pure model bounded step limit")


def source_controls(builder, parsed, I, repository, custody):
    need(list(I["targets"]) == list(TARGETS), "exact current three-function scope")
    definitions, signatures = parsed["definitions"], parsed["signatures"]
    structures = {}
    for route in I["whole_function_routes"]:
        name = route["name"]
        raw = custody.read(repository / route["after"]["path"], route["after"], 1 << 20)
        need(definitions[name] == raw, "current composed whole function bytes")
        structures[name] = parse_function(raw, signatures)
    for record in I["unchanged_function_guards"]:
        need(identity(definitions[record["name"]]) == record["identity"],
             "whole original geometry/Owner/call boundary unchanged")
    pure = structures["rankn_i64_binary_combine"]
    cpin = I["programs"]["cases"]
    c = load(custody.read(repository / cpin["path"], cpin, 1 << 20), repository / cpin["path"],
             "fixed_i64_divrem_source_cases")
    rows = c.cases()
    need(len(rows) == 50 and sum(len(row["actions"]) for row in rows) == 183, "fixed50/183 recipes")
    values = sorted(set(range(-33, 34)) | {MIN, MIN + 1, MIN + 2, MAX, MAX - 1, MAX - 2,
                                         -(1 << 62), 1 << 62, -(1 << 53), 1 << 53,
                                         -(1 << 32), 1 << 32, -(1 << 31), 1 << 31})
    tested = 0
    transcript = hashlib.sha256()
    for left in values:
        for right in values:
            for action in c.ACTIONS:
                if action >= 4 and right == 0:
                    need(execute_pure(pure, [action, left & MASK, 0]) == 0, "internal total guard")
                    continue
                actual = execute_pure(pure, [action, left & MASK, right & MASK])
                expected = c.scalar_expected(action, left, right) & MASK
                need(actual == expected, "complete pure HIA result differs from independent Python integer model")
                transcript.update(("%d:%d:%d:%016x\n" % (action, left, right, actual)).encode())
                tested += 1
    # Concrete mutants execute through this same interpreter instead of a pin precheck.
    mutations = [
        ("floor-no-adjustment", b"floor_result:u64 = int.sub.wrap(trunc_quotient,floor_adjustment)",
         b"floor_result:u64 = int.add.wrap(trunc_quotient,floor_adjustment)", (4, -7, 3)),
        ("remainder-no-shift", b"modulo_result:u64 = select(adjust_floor,shifted_remainder,trunc_remainder)",
         b"modulo_result:u64 = select(adjust_floor,trunc_remainder,trunc_remainder)", (5, -7, 3)),
        ("fmod-wrong-sign", b"trunc_remainder:u64 = select(left_negative,negative_remainder,remainder_magnitude)",
         b"trunc_remainder:u64 = select(left_negative,remainder_magnitude,remainder_magnitude)", (6, -7, 3)),
    ]
    original = definitions["rankn_i64_binary_combine"]
    mutant_results = []
    for label, before, after, values3 in mutations:
        need(original.count(before) == 1, "one mutant location")
        mutated = parse_function(original.replace(before, after), signatures)
        action, left, right = values3
        actual = execute_pure(mutated, [action, left & MASK, right & MASK])
        expected = c.scalar_expected(action, left, right) & MASK
        need(actual != expected, "independent integer control must detect mutant")
        mutant_results.append(dict(name=label, action=action, left=left, right=right,
                                   mutated_word_hex="%016x" % actual, original_word_hex="%016x" % expected))
    custody.stable()
    return dict(schema=SCHEMA, status="PASS_THREE_WHOLE_FUNCTION_SOURCE_CONTROLS_ONLY",
                authority=dict(native_compilation=False, native_execution=False, Torch=False,
                               Owner_lifetime=False, full_pytorch_rewrite=False),
                complete_current_functions={name: identity(definitions[name]) for name in TARGETS},
                all_block_edges_and_local_SSA_checked=True,
                function_blocks={name: value["order"] for name, value in structures.items()},
                original_function_guard_count=len(I["unchanged_function_guards"]),
                operand_values=values, pure_comparisons=tested, pure_transcript_sha256=transcript.hexdigest(),
                zero_divisor_pure_guards=len(values) * 3, rejected_semantic_mutants=mutant_results,
                actual_reference_required=True, recipes=50, action_observations=183,
                complete_recipe_sha256=c.digest(rows),
                model_is_SOURCE_only=True, full_input_custody_stable=True)
