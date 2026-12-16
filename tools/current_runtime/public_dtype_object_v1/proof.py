"""Complete HIA dtype-object metadata source model, never a native observation."""
U64 = (1 << 64) - 1
FIELDS = ("primary", "alias", "enum_name")
ADDED = ("htdtype_object_primary_word", "htdtype_object_alias_word",
         "htdtype_object_enum_name_word", "htdtype_object_word", "heptatorch_dtype_object")
INVALID_DTYPES = (47, 48, 63, 64, 255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, U64)
OPERATIONS = tuple(range(8)) + (255, 2**32, U64)
INDICES = tuple(range(18)) + (63, 64, 255, 2**32-1, 2**32, 2**63, U64)


def need(ok, reason):
    if not ok:
        raise ValueError("dtype object source proof: " + reason)


def expected(rows, operation, dtype, index):
    """Source specification only; actual-reference writers never import it."""
    if operation >= 6:
        return 2 << 32
    if dtype >= 47:
        return 1 << 32
    value = rows[dtype][FIELDS[operation >> 1]]
    if not operation & 1:
        return len(value) if index == 0 else 3 << 32
    return ord(value[index]) if index < len(value) else 3 << 32


def prove(source, rows, original_model):
    prefix, functions, facts = original_model.parse(source)
    need(len(rows) == 47 and [row["id"] for row in rows] == list(range(47))
         and list(functions)[-5:] == list(ADDED),
         "all47 ordered public dtype rows and exactly five added complete bodies")
    need(all(type(row[field]) is str and row[field].isascii()
             and all(character.isalnum() or character == "_" for character in row[field])
             for row in rows for field in FIELDS)
         and all(row["primary"] and row["enum_name"] for row in rows)
         and max(len(row[field]) for row in rows for field in FIELDS) == 16
         and sum(bool(row["alias"]) for row in rows) == 10,
         "complete primary, optional alias and enum spellings")
    bindings = [name for row in rows for name in (row["primary"], row["alias"]) if name]
    need(len(bindings) == len(set(bindings)) == 57,
         "every primary and alias has exactly one canonical dtype identity")
    model = original_model.Model(functions)
    length_calls = byte_calls = partition_calls = 0
    def compare(operation, dtype, index):
        actual = model.call("heptatorch_dtype_object", [operation, dtype, index])
        wanted = expected(rows, operation, dtype, index)
        need(actual == wanted, "source mismatch " + str((operation, dtype, index))
             + ": " + str(actual) + " != " + str(wanted))
    for dtype in range(47):
        for field in range(3):
            compare(field * 2, dtype, 0)
            length_calls += 1
            for index in range(len(rows[dtype][FIELDS[field]])):
                compare(field * 2 + 1, dtype, index)
                byte_calls += 1
    for operation in OPERATIONS:
        for dtype in tuple(range(47)) + INVALID_DTYPES:
            for index in INDICES:
                compare(operation, dtype, index)
                partition_calls += 1
    all_blocks = {name + "/" + label for name in ADDED for label in functions[name]["blocks"]}
    all_edges = {name + "/" + label + "->" + arm["target"] for name in ADDED
                 for label, block in functions[name]["blocks"].items()
                 for arm in block["terminator"]["arms"]}
    need(all_blocks <= model.blocks and all_edges <= model.edges,
         "every added block and complete branch/jump edge reached by source controls")
    return dict(static_hia=facts, source_model_length_requests=length_calls,
        source_model_byte_requests=byte_calls, source_model_partition_grid_requests=partition_calls,
        complete_new_block_count=len(all_blocks), complete_new_edge_count=len(all_edges),
        all_new_blocks_and_edges_reached=True,
        checked_shifts={key: sorted(values) for key, values in model.shifts.items()},
        source_model_only=True, HIA_compiled=False, HIA_executed=False, Torch_executed=False)


def controls(source, rows, original_model):
    mutations = (
        ("heptatorch_dtype_object",
         b'object_operation_limit:u64 = const() {"value":6}',
         b'object_operation_limit:u64 = const() {"value":7}'),
        ("heptatorch_dtype_object",
         b'object_dtype_limit:u64 = const() {"value":47}',
         b'object_dtype_limit:u64 = const() {"value":48}'),
        ("htdtype_object_primary_word",
         b'low_value0:u64 = const() {"value":242471561589}',
         b'low_value0:u64 = const() {"value":242471561590}'),
        ("htdtype_object_primary_word",
         b'length_value45:u64 = const() {"value":16}',
         b'length_value45:u64 = const() {"value":15}'),
        ("htdtype_object_alias_word",
         b'length_value6:u64 = const() {"value":5}',
         b'length_value6:u64 = const() {"value":0}'),
        ("heptatorch_dtype_object",
         b'object_byte_width:u64 = const() {"value":8}',
         b'object_byte_width:u64 = const() {"value":7}'),
    )
    functions = original_model.parse(source)[1]
    rejected = []
    for index, (name, before, after) in enumerate(mutations):
        body = functions[name]["body"].encode("ascii")
        need(source.count(body) == body.count(before) == 1 and before != after,
             "one complete function and one explicit source-control change")
        changed = source.replace(body, body.replace(before, after))
        try:
            prove(changed, rows, original_model)
        except ValueError as error:
            rejected.append(dict(index=index, function=name, expected_rejection=str(error)))
        else:
            raise ValueError("changed complete dtype-object source passed its source model")
    need(len(rejected) == 6, "all six dtype-object source controls reject")
    return rejected
