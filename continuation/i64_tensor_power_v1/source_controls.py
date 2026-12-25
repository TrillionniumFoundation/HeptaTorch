"""Ordinary SOURCE value/routing controls for signed I64 Tensor/Tensor pow.

The finite HIA interpreter is the original divrem parser/executor, with only
its new kernel-local block-transition cap changed from 16 to 256. These are
SOURCE observations, never observations from Torch or a native executable.
"""
import contextlib
import hashlib
import json
from pathlib import Path
import re
import sys
import types

MASK = (1 << 64) - 1
MIN = -(1 << 63)
MAX = (1 << 63) - 1
UPSTREAM_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def function_bytes(raw, name):
    text = raw.decode("utf-8")
    match = re.search(r"^def " + re.escape(name) + r"\(", text, re.M)
    need(match is not None, "complete original Python function")
    following = re.search(r"^def [A-Za-z_][A-Za-z_0-9]*\(", text[match.start() + 1:], re.M)
    end = len(text) if following is None else match.start() + 1 + following.start()
    return text[match.start():end].encode()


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
    for _ in range(256):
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


def source_power(base, exponent):
    need(type(base) is int and type(exponent) is int
         and MIN <= base <= MAX and MIN <= exponent <= MAX, "signed I64 values")
    if exponent < 0:
        if base == 1:
            return 1
        if base == -1:
            return -1 if exponent & 1 else 1
        return 0
    word = pow(base, exponent, 1 << 64)
    return word if word < (1 << 63) else word - (1 << 64)


def power_values(program):
    bases = [MIN, MIN + 1, -(1 << 62), -(1 << 32), -3037000500, -65537,
             -3, -2, -1, 0, 1, 2, 3, 65537, 3037000500, 1 << 32,
             1 << 62, MAX - 1, MAX]
    exponents = [MIN, MIN + 1, -127, -64, -63, -33, -3, -2, -1,
                 0, 1, 2, 3, 4, 7, 16, 31, 32, 63, 64, 127, MAX - 1, MAX]
    rows = []
    for base in bases:
        for exponent in exponents:
            actual = execute_pure(program, [8, base & MASK, exponent & MASK])
            expected = source_power(base, exponent) & MASK
            need(actual == expected, "complete signed I64 Tensor/Tensor power SOURCE result")
            rows.append(dict(base=str(base), exponent=str(exponent),
                             expected_word="%016x" % expected, actual_word="%016x" % actual))
    need(len(rows) == 437, "fixed normal scalar power population")
    return rows


def public_client_routes(A, loader, raw14, root):
    package_name = "_heptatorch_i64_tensor_power_source"
    records = []
    with loader.import_client(raw14, root, package_name) as api:
        module = sys.modules[package_name + "._tensor"]
        old_metadata = api.Tensor.metadata
        class Session:
            def __init__(self):
                self._gate = contextlib.nullcontext()
                self.calls = []
                self.native = self
            def _handle(self, tensor):
                need(isinstance(tensor, api.Tensor) and tensor._session is self
                     and not tensor._released, "ordinary same-session SOURCE Tensor")
                return tensor._handle
            def command(self, *arguments):
                self.calls.append(list(arguments))
                return types.SimpleNamespace(value=33, payload=b"")
            def _wrap(self, row, rankn=False):
                need(row.value == 33 and row.payload == b"" and rankn is True,
                     "original rank-N result wrapping")
                return make(self, 33)
        def make(session, handle):
            tensor = api.Tensor(session, handle, _key=module._TOKEN)
            tensor._rankn = True
            return tensor
        try:
            api.Tensor.metadata = lambda tensor: types.SimpleNamespace(
                dtype=api.int64, requires_grad=False)
            session = Session()
            left, right = make(session, 11), make(session, 22)
            operations = [
                ("Tensor.pow", 8, lambda: left.pow(right)),
                ("torch.pow-equivalent", 8, lambda: api.pow(left, right)),
                ("Tensor.__pow__", 8, lambda: left ** right),
                ("original-add", 1, lambda: left + right),
                ("original-sub", 2, lambda: left - right),
                ("original-mul", 3, lambda: left * right),
                ("original-floor-divide", 4, lambda: left.floor_divide(right)),
                ("original-remainder", 5, lambda: left.remainder(right)),
                ("original-fmod", 6, lambda: left.fmod(right)),
            ]
            for name, action, operation in operations:
                start = len(session.calls)
                result = operation()
                expected = [[150, 1, action, 11, 22]]
                need(session.calls[start:] == expected and result._session is session
                     and result._handle == 33 and result._rankn is True,
                     "complete public SOURCE route " + name)
                records.append(dict(name=name, commands=expected, result_handle=33,
                                    result_rankn=True, actual_native=False))
            need("pow" in api.__all__ and len(records) == 9, "export and ordinary route population")
        finally:
            api.Tensor.metadata = old_metadata
    need(not any(name == package_name or name.startswith(package_name + ".")
                 for name in sys.modules), "original canonical loader cleanup")
    return records


def verify_source(A, I, bodies, source, client, builder, units, repository, custody):
    def module(role, name):
        pin = I["power_fixed"][role]
        raw = bodies[pin["path"]]
        result = types.ModuleType(name)
        result.__file__ = str(Path(repository) / pin["path"])
        exec(compile(raw, result.__file__, "exec", dont_inherit=True, optimize=0), result.__dict__)
        return result
    D = module("divrem_source", "_power_original_divrem_source")
    H = module("heaviside_source", "_power_original_heaviside_source")
    C = module("divrem_cases", "_power_original_divrem_cases")
    S = module("command_interpreter", "_power_original_command_interpreter")
    L = module("client_import", "_power_original_client_import")
    raw_own = bodies[I["programs"]["source_controls"]["path"]]
    raw_original = bodies[I["power_fixed"]["divrem_source"]["path"]]
    for name in ("tokens", "parameters", "parse_function"):
        need(function_bytes(raw_own, name) == function_bytes(raw_original, name),
             "original complete scalar parser helper unchanged")
    original_execute = function_bytes(raw_original, "execute_pure")
    need(original_execute.count(b"for _ in range(16):") == 1
         and function_bytes(raw_own, "execute_pure") ==
             original_execute.replace(b"for _ in range(16):", b"for _ in range(256):"),
         "only explicit ordinary pow loop bound differs in the SOURCE evaluator")
    parsed = dict(definitions={}, signatures={})
    for row, raw_unit, unit in units:
        if row["name"] in builder.SUPPORT:
            continue
        for name, signature in unit["signatures"].items():
            need(name not in parsed["signatures"] or parsed["signatures"][name] == signature,
                 "same complete validated HIA signature across physical units")
            parsed["signatures"][name] = signature
        for name, body in unit["definitions"].items():
            need(name not in parsed["definitions"], "single complete definition across physical units")
            parsed["definitions"][name] = body
    delta = A.decode(bodies[I["power_fixed"]["derivation"]["path"]])
    old, new = {}, {}
    for route in delta["hia_routes"]:
        before = bodies[route["before"]["path"]]
        after = bodies[route["after"]["path"]]
        need(parsed["definitions"][route["name"]] == after, "complete final power HIA function")
        old[route["name"]] = parse_function(before, parsed["signatures"])
        new[route["name"]] = parse_function(after, parsed["signatures"])
    pure_name = "rankn_i64_binary_combine"
    pure_model = types.SimpleNamespace(execute_pure=execute_pure)
    old_actions = H.scalar_controls(pure_model, old[pure_name], new[pure_name], C)
    original_recipes = C.cases()
    need(len(original_recipes) == 50 and sum(len(row["actions"]) for row in original_recipes) == 183,
         "complete original50/183 normal recipe population remains fixed")
    observations = power_values(new[pure_name])
    command_name = "rankn_i64_default_command"
    command = S.parse(parsed["definitions"][command_name])
    command_rows = [dict(action=action,
        result=H.command_observation(S, command, 1, action)) for action in range(1, 9)]
    need(all(row["result"]["result"] == 512 and row["result"]["error"] == 0
             for row in command_rows), "all eight ordinary command actions dispatch")
    fill = S.parse(parsed["definitions"]["rankn_i64_default_fill"])
    fixtures = [([], []), ([0], [0]), ([-1], [MIN]), ([1], [MIN]),
                ([MIN, MAX], [1, 2]), ([3, -2], [63, 64]),
                ([0, 7], [-1, -2]), ([-1, -1], [MIN, MAX])]
    fill_rows = []
    for left, right in fixtures:
        row = H.fill_observation(pure_model, S, new[pure_name], fill, 8, left, right)
        expected = ["%016x" % (source_power(a, b) & MASK) for a, b in zip(left, right)]
        need(row["result"] == 1 and row["error"] == 0
             and [item["word_hex"] for item in row["complete_stores"]] == expected,
             "ordinary power fill including exponent zero and negative exponent")
        fill_rows.append(dict(base=[str(v) for v in left], exponent=[str(v) for v in right],
                              expected_words=expected, observation=row))
    client_rows = public_client_routes(A, L, client, Path(repository))
    custody.stable()
    return dict(schema="heptatorch.i64-tensor-power.source-controls.v1",
        status="PASS_COMPLETE_I64_TENSOR_POWER_SOURCE_ONLY",
        original_actions_1_through_7=old_actions,
        complete_original50_recipes=original_recipes, original_action_population=183,
        original_recipes_not_native_execution=True, complete_scalar_power_observations=observations,
        complete_ordinary_command_observations=command_rows,
        complete_ordinary_fill_observations=fill_rows, complete_public_client_routes=client_rows,
        source_semantics_commit=UPSTREAM_COMMIT, overload="pow.Tensor_Tensor",
        dtype="int64", requires_grad=False, pure_source_block_bound=256,
        original_scalar_parser_unchanged=True, source_executor_bound_changed=True,
        actual_Torch_executed=False, actual_HIA_compilation=False, actual_native_executed=False,
        all_previous_numerical_qualification_transferred=False)
