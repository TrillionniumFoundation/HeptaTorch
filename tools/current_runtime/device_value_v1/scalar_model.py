"""Closed pure-scalar HIA source model with checked device integer operations; never a native execution result."""
import re

U64 = (1 << 64) - 1
INVALID_DTYPES = (47, 48, 63, 64, 255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, U64)
OPERATIONS = tuple(range(10)) + (255, 2**32, U64)
INDICES = tuple(range(12)) + (63, 64, 255, 2**32-1, 2**32, 2**63, U64)


def need(ok, reason):
    if not ok:
        raise ValueError("dtype property source proof: " + reason)


def names(raw):
    return raw.split(",") if raw else []


def parameters(raw):
    result = []
    for item in names(raw):
        match = re.fullmatch(r"(\w+):(u64|bool)", item, flags=re.ASCII)
        need(match is not None, "every complete scalar parameter")
        result.append((match[1], match[2]))
    return result


def parse(source):
    need(type(source) is bytes, "complete source bytes")
    text = source.decode("ascii")
    matches = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", text, flags=re.M | re.ASCII))
    need(matches, "complete function population")
    prefix = text[:matches[0].start()]
    need(prefix + "".join(match[0] for match in matches) == text,
         "every function byte through EOF with no gaps or unparsed bytes")
    functions = {}
    for item in matches:
        raw = item[0]
        lines = raw.rstrip("\n").split("\n")
        declaration = re.fullmatch(
            r"fn (\w+)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\((\w+)\)",
            lines[0], flags=re.ASCII)
        need(declaration is not None and declaration[1] not in functions,
             "one complete pure scalar declaration per name")
        function = dict(name=declaration[1], parameters=parameters(declaration[2]),
                        entry=declaration[3], blocks={}, body=raw)
        functions[function["name"]] = function
        block = None
        for line in lines[1:-1]:
            found = re.fullmatch(r"block (\w+)\(([^)]*)\)", line, flags=re.ASCII)
            if found is not None:
                need(found[1] not in function["blocks"], "unique block name")
                block = dict(name=found[1], parameters=parameters(found[2]),
                             instructions=[], terminator=None)
                function["blocks"][found[1]] = block
                continue
            found = re.fullmatch(r"  (\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?",
                                line, flags=re.ASCII)
            if found is not None:
                need(block is not None and block["terminator"] is None,
                     "instruction inside an unterminated block")
                instruction = dict(result=found[1], kind=found[2], operation=found[3],
                                   arguments=names(found[4]), attributes=found[5])
                if found[3] == "const":
                    value = re.fullmatch(r'\{"value":([0-9]+)\}', found[5] or "")
                    need(value is not None, "entire nonnegative integer literal")
                    instruction["literal"] = int(value[1])
                elif found[3] == "call":
                    target = re.fullmatch(r'\{"function":"(\w+)"\}', found[5] or "", flags=re.ASCII)
                    need(target is not None, "entire ordinary direct-call attribute")
                    instruction["target"] = target[1]
                else:
                    need(found[5] is None, "no unexplained instruction attributes")
                block["instructions"].append(instruction)
                continue
            found = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",
                                line, flags=re.ASCII)
            if found is not None:
                need(block is not None and block["terminator"] is None, "one branch terminator")
                block["terminator"] = dict(operation="branch", condition=found[1],
                    arms=[dict(target=found[2], arguments=names(found[3])),
                          dict(target=found[4], arguments=names(found[5]))])
                continue
            found = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line, flags=re.ASCII)
            if found is not None:
                need(block is not None and block["terminator"] is None, "one jump terminator")
                block["terminator"] = dict(operation="jump",
                    arms=[dict(target=found[1], arguments=names(found[2]))])
                continue
            found = re.fullmatch(r"  ret\((\w+)\)", line, flags=re.ASCII)
            need(found is not None and block is not None and block["terminator"] is None,
                 "every remaining line is a complete scalar return")
            block["terminator"] = dict(operation="ret", value=found[1], arms=[])

    facts = dict(functions=len(functions), blocks=0, instructions=0, calls=0, edges=0,
                 max_parameters=0, max_ssa=0, max_blocks=0)

    def acyclic(graph, roots):
        active, done = set(), set()
        def visit(name):
            need(name in graph and name not in active, "complete acyclic source graph")
            if name in done:
                return
            active.add(name)
            for child in graph[name]:
                visit(child)
            active.remove(name)
            done.add(name)
        for root in roots:
            visit(root)
        return done

    for function in functions.values():
        blocks = function["blocks"]
        need(function["entry"] in blocks
             and blocks[function["entry"]]["parameters"] == function["parameters"],
             "exact function and entry-block signatures")
        assigned, calls, count = set(), set(), 0
        for block in blocks.values():
            scope = {}
            need(block["terminator"] is not None, "every block has its terminator")
            for name, kind in block["parameters"]:
                need(name not in assigned, "unique complete SSA block parameter")
                assigned.add(name)
                scope[name] = kind

            def kind(name):
                need(name in scope, "value defined earlier in its actual block: " +
                     function["name"] + "/" + block["name"] + "/" + name)
                return scope[name]

            for instruction in block["instructions"]:
                result, operation = instruction["result"], instruction["operation"]
                need(result not in assigned, "unique complete SSA instruction result")
                actual = [kind(name) for name in instruction["arguments"]]
                output = instruction["kind"]
                if operation == "const":
                    need(output == "u64" and not actual
                         and 0 <= instruction["literal"] <= U64, "exact u64 constant")
                elif operation == "call":
                    target = functions.get(instruction["target"])
                    need(target is not None and output == "u64"
                         and actual == [item[1] for item in target["parameters"]],
                         "all direct calls have exact target and argument/result types")
                    calls.add(instruction["target"])
                    facts["calls"] += 1
                elif operation == "select":
                    need(len(actual) == 3 and actual[0] == "bool"
                         and actual[1] == actual[2] == output, "exact select types")
                elif operation.startswith("compare."):
                    need(operation in ("compare.eq", "compare.ne", "compare.lt", "compare.le",
                                       "compare.gt", "compare.ge")
                         and output == "bool" and actual == ["u64", "u64"],
                         "two unsigned scalar comparison operands and boolean result")
                elif operation.startswith("bool."):
                    need(operation in ("bool.and", "bool.or") and output == "bool"
                         and actual == ["bool", "bool"], "complete boolean instruction types")
                else:
                    need(operation in ("bit.and", "bit.or", "int.add.wrap", "int.mul.wrap", "int.sub.wrap",
                                       "int.div.checked", "int.shr.checked", "int.shl.checked")
                         and output == "u64" and actual == ["u64", "u64"],
                         "only the declared pure unsigned integer operations")
                assigned.add(result)
                scope[result] = output
                count += 1
            terminator = block["terminator"]
            if terminator["operation"] == "ret":
                need(kind(terminator["value"]) == "u64", "exact scalar result")
            if terminator["operation"] == "branch":
                need(kind(terminator["condition"]) == "bool", "actual boolean condition")
            for arm in terminator["arms"]:
                need(arm["target"] in blocks
                     and [kind(name) for name in arm["arguments"]] ==
                         [item[1] for item in blocks[arm["target"]]["parameters"]],
                     "all complete control-flow edges preserve argument arity and types")
                facts["edges"] += 1
            facts["max_parameters"] = max(facts["max_parameters"], len(block["parameters"]))
        facts["blocks"] += len(blocks)
        facts["instructions"] += count
        facts["max_ssa"] = max(facts["max_ssa"], len(assigned)-1)
        facts["max_blocks"] = max(facts["max_blocks"], len(blocks))
        function["calls"] = sorted(calls)
        edges = {name: [arm["target"] for arm in block["terminator"]["arms"]]
                 for name, block in blocks.items()}
        need(acyclic(edges, [function["entry"]]) == set(blocks),
             "every complete source block is reachable and the block graph is acyclic")
    acyclic({name: function["calls"] for name, function in functions.items()}, functions)
    need(facts["max_parameters"] <= 16 and facts["max_ssa"] <= 2047
         and facts["max_blocks"] <= 256, "all original native compiler scalar limits")
    return prefix, functions, facts


class Model:
    """Interpret these finite pure integer source instructions, without native code."""
    def __init__(self, functions):
        self.functions = functions
        self.blocks, self.edges = set(), set()
        self.shifts = {}
        self.divisors = {}

    def call(self, name, arguments, depth=0):
        need(depth <= 30 and name in self.functions, "finite direct source call")
        function = self.functions[name]
        need(len(arguments) == len(function["parameters"]), "complete source call arguments")
        block_name, values = function["entry"], arguments
        for _ in range(256):
            block = function["blocks"][block_name]
            scope = dict(zip((item[0] for item in block["parameters"]), values))
            self.blocks.add(name + "/" + block_name)
            for instruction in block["instructions"]:
                args = [scope[item] for item in instruction["arguments"]]
                operation = instruction["operation"]
                if operation == "const":
                    value = instruction["literal"]
                elif operation == "call":
                    value = self.call(instruction["target"], args, depth+1)
                elif operation == "select":
                    value = args[1] if args[0] else args[2]
                elif operation.startswith("compare."):
                    left, right = args
                    value = {"compare.eq": left == right, "compare.ne": left != right,
                        "compare.lt": left < right, "compare.le": left <= right,
                        "compare.gt": left > right, "compare.ge": left >= right}[operation]
                elif operation == "bool.and":
                    value = args[0] and args[1]
                elif operation == "bool.or":
                    value = args[0] or args[1]
                elif operation == "bit.and":
                    value = args[0] & args[1]
                elif operation == "bit.or":
                    value = args[0] | args[1]
                elif operation == "int.add.wrap":
                    value = (args[0] + args[1]) & U64
                elif operation == "int.div.checked":
                    need(args[1] != 0, "actual checked divisor is nonzero")
                    key = name + "/" + block_name + "/" + instruction["result"]
                    self.divisors.setdefault(key, set()).add(args[1])
                    value = args[0] // args[1]
                elif operation == "int.mul.wrap":
                    value = (args[0] * args[1]) & U64
                elif operation == "int.sub.wrap":
                    value = (args[0] - args[1]) & U64
                else:
                    need(operation in ("int.shr.checked", "int.shl.checked")
                         and 0 <= args[1] < 64, "actual source checked shift stays within0..63")
                    key = name + "/" + block_name + "/" + instruction["result"]
                    self.shifts.setdefault(key, set()).add(args[1])
                    value = args[0] >> args[1] if operation == "int.shr.checked" else (args[0] << args[1]) & U64
                scope[instruction["result"]] = value
            terminator = block["terminator"]
            if terminator["operation"] == "ret":
                return scope[terminator["value"]]
            arm = terminator["arms"][
                0 if terminator["operation"] == "jump" or scope[terminator["condition"]] else 1]
            self.edges.add(name + "/" + block_name + "->" + arm["target"])
            values = [scope[item] for item in arm["arguments"]]
            block_name = arm["target"]
        raise ValueError("finite acyclic source exceeded its whole block bound")


def table_value(table, operation, dtype, index):
    """Source specification only; never used by the independent Torch producer."""
    if operation >= 8:
        return 5 << 32
    if dtype >= 47:
        return 1 << 32
    row = table[dtype]
    if operation == 7:
        return ord(row["abbr"][index]) if index < row["abbr_length"] else 6 << 32
    if index != 0:
        return 6 << 32
    if operation in (0, 1):
        return int(row["is_floating_point" if operation == 0 else "is_complex"])
    if operation == 2:
        return row["is_signed"]["status"] << 32 if row["is_signed"]["status"] else int(row["is_signed"]["value"])
    if operation == 3:
        return row["itemsize"]
    if operation in (4, 5):
        selected = row["to_real" if operation == 4 else "to_complex"]
        return selected["status"] << 32 if selected["status"] else selected["value"]
    return row["abbr_length"]


def prove(source, table, added):
    prefix, functions, facts = parse(source)
    need(len(table) == 47 and [row["id"] for row in table] == list(range(47)),
         "the complete fixed public dtype table")
    need(len(added) == 7 and list(functions)[-7:] == added
         and max(row["abbr_length"] for row in table) == 10
         and sum(row["abbr_length"] for row in table) == 221
         and all(row["abbr_length"] == len(row["abbr"].encode("ascii"))
                 and int(row["abbr_low64"]) == int.from_bytes(row["abbr"].encode("ascii")[:8], "little")
                 and int(row["abbr_high64"]) == int.from_bytes(row["abbr"].encode("ascii")[8:], "little")
                 for row in table), "every complete split abbreviation word and byte count")
    model = Model(functions)
    public_calls = byte_calls = partition_calls = 0
    def compare(operation, dtype, index):
        actual = model.call("heptatorch_dtype_property", [operation, dtype, index])
        need(actual == table_value(table, operation, dtype, index),
             "complete pure source result for " + str((operation, dtype, index)))
    for dtype in range(47):
        for operation in range(7):
            compare(operation, dtype, 0)
            public_calls += 1
        for index in range(table[dtype]["abbr_length"]):
            compare(7, dtype, index)
            byte_calls += 1
    for operation in OPERATIONS:
        for dtype in tuple(range(47)) + INVALID_DTYPES:
            for index in INDICES:
                compare(operation, dtype, index)
                partition_calls += 1
    all_blocks = {name + "/" + block for name in added for block in functions[name]["blocks"]}
    all_edges = {name + "/" + label + "->" + arm["target"] for name in added
                 for label, block in functions[name]["blocks"].items()
                 for arm in block["terminator"]["arms"]}
    need(all_blocks <= model.blocks and all_edges <= model.edges,
         "every added block and every branch/jump edge is exercised by the source model")
    return dict(static_hia=facts, source_model_public_scalar_requests=public_calls,
        source_model_abbreviation_byte_requests=byte_calls,
        source_model_partition_grid_requests=partition_calls,
        complete_new_block_count=len(all_blocks), complete_new_edge_count=len(all_edges),
        all_new_blocks_and_edges_reached=True,
        checked_shifts={key: sorted(values) for key, values in model.shifts.items()},
        source_model_only=True, HIA_compiled=False, HIA_executed=False, Torch_executed=False)


def controls(source, table, added):
    mutations = (
        (b'dtype_limit:u64 = const() {"value":47}', b'dtype_limit:u64 = const() {"value":48}'),
        (b'signed_mask:u64 = const() {"value":123007989221374}',
         b'signed_mask:u64 = const() {"value":140600175265790}'),
        (b'length_value45:u64 = const() {"value":10}', b'length_value45:u64 = const() {"value":9}'),
        (b'low_shift:u64 = int.mul.wrap(low_index,low_width)',
         b'low_shift:u64 = int.mul.wrap(low_index,low_index)'),
    )
    rejected = []
    for index, (before, after) in enumerate(mutations):
        need(source.count(before) == 1 and before != after, "one complete numerical source control edit")
        changed = source.replace(before, after)
        try:
            prove(changed, table, added)
        except ValueError as error:
            rejected.append(dict(index=index, expected_rejection=str(error)))
        else:
            raise ValueError("changed numerical source was admitted by the complete model")
    need(len(rejected) == 4, "all complete numerical/control-flow source controls reject")
    return rejected
