"""Source-only whole-uint64 proof for two ordinary layout/memory-format scalar ABIs."""
import hashlib
import json

U64 = (1 << 64) - 1
FIELDS = ("primary", "alias", "enum_name", "repr")
FAMILIES = ("layout", "memory_format")
EXPORTS = ("heptatorch_layout_value", "heptatorch_memory_format_value")
ADDED = ("htlmv_layout_word", "htlmv_memory_format_word", "htlmv_word",
         "htlmv_registration", "htlmv_value", *EXPORTS)
OPERATIONS = tuple(range(14)) + (255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, U64)
INDICES = tuple(range(27)) + (31, 32, 63, 64, 255, 65535, 2**32-1, 2**32, 2**63-1, 2**63, U64)


def need(ok, reason):
    if not ok:
        raise ValueError("layout/memory-format source proof: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def expected(rows, family, operation, value, index):
    """Frozen-source specification only; not an actual Torch/native observation."""
    if operation >= 11:
        return 2 << 32
    values = rows[FAMILIES[family]]
    if value >= len(values):
        return 1 << 32
    if operation < 8:
        text = values[value][FIELDS[operation >> 1]]
        if operation & 1:
            return ord(text[index]) if index < len(text) else 3 << 32
        return len(text) if index == 0 else 3 << 32
    if index != 0:
        return 3 << 32
    if operation == 8:
        return family
    if operation == 9:
        return values[value]["registration_position"]
    return len(values)


def domain_guards(functions):
    """Check the actual unsigned guard chain before reducing its infinite-sized regions."""
    value = functions["htlmv_value"]
    def shape(instruction):
        return (instruction["result"], instruction["kind"], instruction["operation"],
                instruction["arguments"], instruction.get("literal"), instruction.get("target"))
    def block(name, instructions, terminator):
        actual = value["blocks"][name]
        need([shape(item) for item in actual["instructions"]] == instructions
             and actual["terminator"] == terminator,
             "complete original full-width guard block " + name)
        whole = value["body"]
        start = whole.index("\nblock " + name + "(") + 1
        end = whole.find("\nblock ", start)
        if end < 0:
            end = whole.rindex("\nend\n")
        return identity(whole[start:end+1].encode("ascii"))
    def branch(condition, left, left_args, right, right_args):
        return dict(operation="branch", condition=condition, arms=[
            dict(target=left, arguments=left_args), dict(target=right, arguments=right_args)])
    checks = {}
    checks["start"] = block("start", [
        ("operation_limit", "u64", "const", [], 11, None),
        ("valid_operation", "bool", "compare.lt", ["operation", "operation_limit"], None, None)],
        branch("valid_operation", "value_domain", ["family", "operation", "value", "index"],
               "invalid_operation", []))
    checks["value_domain"] = block("value_domain", [
        ("layout_family", "u64", "const", [], 0, None),
        ("is_layout", "bool", "compare.eq", ["domain_family", "layout_family"], None, None),
        ("layout_count", "u64", "const", [], 8, None),
        ("memory_count", "u64", "const", [], 4, None),
        ("value_limit", "u64", "select", ["is_layout", "layout_count", "memory_count"], None, None),
        ("valid_value", "bool", "compare.lt", ["domain_value", "value_limit"], None, None)],
        branch("valid_value", "route",
               ["domain_family", "domain_operation", "domain_value", "domain_index", "value_limit"],
               "invalid_value", []))
    checks["route"] = block("route", [
        ("text_operation_limit", "u64", "const", [], 8, None),
        ("route_is_text", "bool", "compare.lt", ["route_operation", "text_operation_limit"], None, None)],
        branch("route_is_text", "text", ["route_family", "route_operation", "route_value", "route_index"],
               "scalar_index", ["route_family", "route_operation", "route_value", "route_index", "route_count"]))
    checks["scalar_index"] = block("scalar_index", [
        ("scalar_zero", "u64", "const", [], 0, None),
        ("valid_scalar_index", "bool", "compare.eq", ["scalar_index_value", "scalar_zero"], None, None)],
        branch("valid_scalar_index", "scalar_route",
               ["scalar_family", "scalar_operation", "scalar_value", "scalar_count"], "invalid_index", []))
    checks["length_index"] = block("length_index", [
        ("length_zero", "u64", "const", [], 0, None),
        ("valid_length_index", "bool", "compare.eq", ["length_index_value", "length_zero"], None, None)],
        branch("valid_length_index", "complete_length", ["length_value"], "invalid_index", []))
    checks["byte_index"] = block("byte_index", [
        ("valid_byte_index", "bool", "compare.lt", ["byte_index_value", "byte_length"], None, None)],
        branch("valid_byte_index", "decode", ["byte_family", "byte_field", "byte_enum", "byte_index_value"],
               "invalid_index", []))
    for name, result, packed in (("invalid_operation", "operation_status", 2 << 32),
                                ("invalid_value", "value_status", 1 << 32),
                                ("invalid_index", "index_status", 3 << 32)):
        checks[name] = block(name, [(result, "u64", "const", [], packed, None)],
            dict(operation="ret", value=result, arms=[]))
    for family, name in enumerate(EXPORTS):
        function = functions[name]
        need(function["parameters"] == [("operation", "u64"), ("value", "u64"), ("index", "u64")]
             and list(function["blocks"]) == ["start"]
             and [shape(item) for item in function["blocks"]["start"]["instructions"]] == [
                ("family", "u64", "const", [], family, None),
                ("answer", "u64", "call", ["family", "operation", "value", "index"], None, "htlmv_value")]
             and function["blocks"]["start"]["terminator"] ==
                dict(operation="ret", value="answer", arms=[]),
             "the actual three full-width public words pass unchanged with one fixed family")
        checks[name] = identity(function["body"].encode("ascii"))
    return dict(complete_guard_blocks=checks,
        mathematical_domain="two entry points x all (operation,value,index) in uint64^3",
        operation_region=dict(reject="11..18446744073709551615", status=2, before="value and index"),
        value_regions=dict(layout_reject="8..18446744073709551615",
                           memory_format_reject="4..18446744073709551615",
                           status=1, before="index"),
        length_and_scalar_index_regions=dict(accept="0", reject="1..18446744073709551615", status=3),
        byte_index_regions=dict(accept="all0..length-1 enumerated individually",
                                reject="length..18446744073709551615", status=3),
        no_public_input_narrowing_before_guards=True,
        proof_method="exact guard chain plus every finite semantic leaf; not enumeration of2^192 tuples")


def prove(source, rows, original_model):
    prefix, functions, facts = original_model.parse(source)
    need(list(functions)[-7:] == list(ADDED) and len(functions) == 37,
         "all30 original functions and exactly seven added complete bodies")
    need(set(rows) == set(FAMILIES) and
         [len(rows[name]) for name in FAMILIES] == [8, 4] and
         all([row["id"] for row in rows[name]] == list(range(len(rows[name]))) for name in FAMILIES),
         "all8 layout and4 memory-format enum values")
    all_rows = [row for family in FAMILIES for row in rows[family]]
    need(all(type(row[field]) is str and row[field].isascii()
             for row in all_rows for field in FIELDS)
         and all(row["primary"] and row["enum_name"] and row["repr"] == "torch." + row["primary"]
                 for row in all_rows)
         and max(len(row["alias"]) for row in all_rows) == 24
         and max(len(row["repr"]) for row in all_rows) == 23
         and sum(bool(row["alias"]) for row in all_rows) == 1,
         "complete ASCII spellings including24-byte legacy alias and qualified repr")
    bindings = [name for row in all_rows for name in (row["primary"], row["alias"]) if name]
    need(len(bindings) == len(set(bindings)) == 13,
         "exactly13 namespace spellings map to12 canonical family/value pairs")
    domain = domain_guards(functions)
    model = original_model.Model(functions)
    length_calls = byte_calls = scalar_calls = partition_calls = 0
    def compare(family, operation, value, index):
        actual = model.call(EXPORTS[family], [operation, value, index])
        wanted = expected(rows, family, operation, value, index)
        need(actual == wanted, "source mismatch " + str((family, operation, value, index))
             + ": " + str(actual) + " != " + str(wanted))
    for family, key in enumerate(FAMILIES):
        for value, row in enumerate(rows[key]):
            for field in range(4):
                compare(family, field * 2, value, 0)
                length_calls += 1
                for index in range(len(row[FIELDS[field]])):
                    compare(family, field * 2 + 1, value, index)
                    byte_calls += 1
            for operation in (8, 9, 10):
                compare(family, operation, value, 0)
                scalar_calls += 1
        count = len(rows[key])
        values = tuple(range(count)) + (count, count+1, 15, 16, 255, 65535,
                                      2**32-1, 2**32, 2**63-1, 2**63, U64)
        for operation in OPERATIONS:
            for value in values:
                for index in INDICES:
                    compare(family, operation, value, index)
                    partition_calls += 1
    all_blocks = {name + "/" + label for name in ADDED for label in functions[name]["blocks"]}
    all_edges = {name + "/" + label + "->" + arm["target"] for name in ADDED
                 for label, block in functions[name]["blocks"].items()
                 for arm in block["terminator"]["arms"]}
    need(all_blocks <= model.blocks and all_edges <= model.edges,
         "every new whole block and branch/jump edge is exercised")
    return dict(static_hia=facts, source_model_length_requests=length_calls,
        source_model_byte_requests=byte_calls, source_model_scalar_requests=scalar_calls,
        source_model_partition_grid_requests=partition_calls, full_uint64_partition=domain,
        complete_new_block_count=len(all_blocks), complete_new_edge_count=len(all_edges),
        all_new_blocks_and_edges_reached=True,
        checked_shifts={key: sorted(values) for key, values in model.shifts.items()},
        source_model_only=True, HIA_compiled=False, HIA_executed=False, Torch_executed=False)


MUTATIONS = [
    {
        "label": "full-width invalid operation",
        "function": "htlmv_value",
        "before": "operation_limit:u64 = const() {\"value\":11}",
        "after": "operation_limit:u64 = const() {\"value\":12}",
        "witness": [
            0,
            11,
            0,
            0
        ]
    },
    {
        "label": "layout value upper boundary",
        "function": "htlmv_value",
        "before": "layout_count:u64 = const() {\"value\":8}",
        "after": "layout_count:u64 = const() {\"value\":9}",
        "witness": [
            0,
            0,
            8,
            0
        ]
    },
    {
        "label": "memory-format value upper boundary",
        "function": "htlmv_value",
        "before": "memory_count:u64 = const() {\"value\":4}",
        "after": "memory_count:u64 = const() {\"value\":5}",
        "witness": [
            1,
            0,
            4,
            0
        ]
    },
    {
        "label": "operation-first error priority",
        "function": "htlmv_value",
        "before": "operation_status:u64 = const() {\"value\":8589934592}",
        "after": "operation_status:u64 = const() {\"value\":4294967296}",
        "witness": [
            0,
            11,
            8,
            1
        ]
    },
    {
        "label": "value-before-index error priority",
        "function": "htlmv_value",
        "before": "value_status:u64 = const() {\"value\":4294967296}",
        "after": "value_status:u64 = const() {\"value\":8589934592}",
        "witness": [
            0,
            0,
            8,
            1
        ]
    },
    {
        "label": "index status",
        "function": "htlmv_value",
        "before": "index_status:u64 = const() {\"value\":12884901888}",
        "after": "index_status:u64 = const() {\"value\":8589934592}",
        "witness": [
            0,
            0,
            0,
            1
        ]
    },
    {
        "label": "strict end-of-string index",
        "function": "htlmv_value",
        "before": "valid_byte_index:bool = compare.lt(byte_index_value,byte_length)",
        "after": "valid_byte_index:bool = compare.le(byte_index_value,byte_length)",
        "witness": [
            0,
            1,
            0,
            7
        ]
    },
    {
        "label": "eight-bit byte shifts",
        "function": "htlmv_value",
        "before": "byte_width:u64 = const() {\"value\":8}",
        "after": "byte_width:u64 = const() {\"value\":7}",
        "witness": [
            0,
            1,
            0,
            1
        ]
    },
    {
        "label": "length word is distinct from data",
        "function": "htlmv_value",
        "before": "length_part:u64 = const() {\"value\":3}",
        "after": "length_part:u64 = const() {\"value\":2}",
        "witness": [
            0,
            0,
            0,
            0
        ]
    },
    {
        "label": "two distinct public families",
        "function": "heptatorch_memory_format_value",
        "before": "family:u64 = const() {\"value\":1}",
        "after": "family:u64 = const() {\"value\":0}",
        "witness": [
            1,
            10,
            0,
            0
        ]
    },
    {
        "label": "memory-format qualified-name reducer",
        "function": "htlmv_value",
        "before": "reducer_operation:u64 = const() {\"value\":8}",
        "after": "reducer_operation:u64 = const() {\"value\":9}",
        "witness": [
            1,
            8,
            0,
            0
        ]
    },
    {
        "label": "full24-byte legacy alias",
        "function": "htlmv_memory_format_word",
        "before": "raw3_4:u64 = const() {\"value\":24}",
        "after": "raw3_4:u64 = const() {\"value\":23}",
        "witness": [
            1,
            2,
            0,
            0
        ]
    },
    {
        "label": "third alias word",
        "function": "htlmv_memory_format_word",
        "before": "raw2_4:u64 = const() {\"value\":8386104319403253619}",
        "after": "raw2_4:u64 = const() {\"value\":8386104319403253620}",
        "witness": [
            1,
            3,
            0,
            16
        ]
    },
    {
        "label": "leading underscore in Mkldnn primary",
        "function": "htlmv_layout_word",
        "before": "raw0_3:u64 = const() {\"value\":31083625032936799}",
        "after": "raw0_3:u64 = const() {\"value\":31083625032936800}",
        "witness": [
            0,
            1,
            3,
            0
        ]
    },
    {
        "label": "empty alias preserved",
        "function": "htlmv_layout_word",
        "before": "raw3_8:u64 = const() {\"value\":0}",
        "after": "raw3_8:u64 = const() {\"value\":1}",
        "witness": [
            0,
            2,
            0,
            0
        ]
    },
    {
        "label": "Mkldnn registration differs from enum",
        "function": "htlmv_registration",
        "before": "position3:u64 = const() {\"value\":6}",
        "after": "position3:u64 = const() {\"value\":3}",
        "witness": [
            0,
            9,
            3,
            0
        ]
    },
    {
        "label": "Preserve registers before Contiguous",
        "function": "htlmv_registration",
        "before": "position8:u64 = const() {\"value\":1}",
        "after": "position8:u64 = const() {\"value\":0}",
        "witness": [
            1,
            9,
            0,
            0
        ]
    }
]


def controls(source, rows, original_model):
    """Each typed whole-source mutation must change its declared semantic witness."""
    functions = original_model.parse(source)[1]
    rejected = []
    for index, item in enumerate(MUTATIONS):
        name = item["function"]
        body = functions[name]["body"].encode("ascii")
        before, after = item["before"].encode("ascii"), item["after"].encode("ascii")
        need(source.count(body) == body.count(before) == 1 and before != after,
             "one complete source function and one controlled replacement")
        changed = source.replace(body, body.replace(before, after))
        parsed = original_model.parse(changed)[1]
        family, operation, value, position = item["witness"]
        actual = original_model.Model(parsed).call(EXPORTS[family], [operation, value, position])
        wanted = expected(rows, family, operation, value, position)
        need(actual != wanted, "source mutation must fail its complete semantic witness: " + item["label"])
        rejected.append(dict(index=index, label=item["label"], function=name,
            whole_mutated_source=identity(changed), witness=item["witness"],
            expected=str(wanted), rejected_actual=str(actual)))
    need(len(rejected) == 17, "all17 boundary/spelling/registration/reducer source controls reject")
    return rejected
