"""Expand complete actual C10/Python observations into bounded device ABI calls.

Successful expected values are actual retained observations. Error words classify
exact observed exception messages from the frozen public source. No candidate
program, parser model, predicted result or native output supplies an expectation.
"""
import hashlib
import json

U64 = (1 << 64) - 1
CHAIN = 1 << 63
OPAQUE = 1 << 62
UNKNOWN_PREFIX = (b"Expected one of cpu, cuda, ipu, xpu, mkldnn, opengl, opencl, ideep, "
                  b"hip, ve, fpga, maia, xla, lazy, vulkan, mps, meta, hpu, mtia, "
                  b"privateuseone device type at start of device string: ")
INDEX_IN_TYPE = b"type (string) must not include an index because index was passed explicitly: "
OPERATIONS = {"eq": 0, "ne": 1, "lt": 2, "le": 3, "gt": 4, "ge": 5}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def identity(value):
    raw = canonical(value).encode("utf-8")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def raw_hex(value):
    need(type(value) is str and len(value) % 2 == 0
         and all(character in "0123456789abcdef" for character in value),
         "complete lowercase even-length actual hexadecimal bytes")
    return bytes.fromhex(value)


def integer(value, lower, upper, reason):
    need(type(value) is int and lower <= value <= upper, reason)
    return value


def decimal(value):
    need(type(value) is str and value and
         (value == "0" or value[0] != "0") and value != "-0",
         "exact canonical decimal text")
    parsed = int(value)
    need(str(parsed) == value, "entire exact signed decimal representation")
    return parsed


def descriptor(kind, index):
    integer(kind, 0, 20, "actual C10 DeviceType domain")
    integer(index, -128, 127, "actual C10 signed DeviceIndex domain")
    return (kind << 16) | (index & 255)


def parser_error(raw, message):
    """Classify an actually raised exact message without predicting its branch."""
    if message == b"Device string must not be empty":
        need(raw == b"", "empty error belongs to the complete empty input")
        return 2 << 32
    if message == b"Invalid device string: '" + raw + b"'":
        return 3 << 32
    name, separator, suffix = raw.partition(b":")
    if separator and message == (b"Could not parse device index '" + suffix +
                                  b"' in device string '" + raw + b"'"):
        return 4 << 32
    if message == UNKNOWN_PREFIX + name:
        return 5 << 32
    raise ValueError("unrecognized complete actual parser exception: " + message.hex())


def selection(requests):
    """Declare the complete value-core partition from recipes, before outcomes."""
    eligible, result = set(), []
    for index, request in enumerate(requests):
        need(request["index"] == index, "complete ordered result-free recipes")
        args, kwargs, operation = request["args"], request["kwargs"], request["operation"]
        route = "frontend-observation-only"
        if operation == "construct" and not kwargs and len(args) in (1, 2):
            first = args[0]
            text = first.get("value")
            plain_text = (first.get("kind") == "str" and type(text) is str
                          and all(0 < ord(character) < 128 for character in text))
            if plain_text and len(args) == 1:
                route = "string-parser"
            elif plain_text and len(args) == 2:
                second = args[1]
                if second.get("kind") == "none":
                    route = "string-explicit-index"
                elif second.get("kind") == "int":
                    number = decimal(second["value"])
                    if -(1 << 63) <= number < (1 << 63):
                        route = "string-explicit-index"
            if route != "frontend-observation-only":
                eligible.add(index)
        elif operation in OPERATIONS and not kwargs and len(args) == 2:
            if all(argument.get("kind") == "device_ref"
                   and type(argument.get("value")) is int
                   and argument["value"] in eligible for argument in args):
                route = "device-comparison"
        result.append(dict(index=index, group=request["group"], route=route))
    counts = {}
    for row in result:
        key = row["route"]
        counts[key] = counts.get(key, 0) + 1
    return dict(complete_recipe_count=len(requests), by_route=counts,
                complete_partition=result, selection_uses_actual_outcomes=False,
                unselected_candidate_completion_credit=0)


def python_result(outcome, kind):
    need(outcome["kind"] == "returned" and outcome["result"]["value_kind"] == kind,
         "complete actual Python result kind: " + kind)
    return outcome["result"]


def python_text(outcome):
    result = python_result(outcome, "text")
    value = result["value"]
    need(type(value) is str
         and value.encode("utf-8", errors="surrogatepass") == raw_hex(result["utf8_hex"]),
         "entire actual Python text and original bytes")
    return value.encode("utf-8", errors="surrogatepass")


def python_exception(outcome, expected_type):
    need(outcome["kind"] == "raised", "actual Python exception outcome")
    error = outcome["exception"]
    need(error["python_type"] == dict(module="builtins", name=expected_type,
                                      qualname=expected_type),
         "whole original actual exception type")
    message = raw_hex(error["message_utf8_hex"])
    need(message == error["message"].encode("utf-8", errors="surrogatepass"),
         "whole original actual exception text")
    return message


def expand(actual):
    """Every selected observation contributes its full declared ABI expansion."""
    need(set(actual) == {"cpp_descriptors", "cpp_parser", "python_rows"},
         "only the complete independent actual reference streams")
    descriptors, parsers, python_rows = (actual["cpp_descriptors"], actual["cpp_parser"],
                                         actual["python_rows"])
    need(len(descriptors) == 5376 and len(parsers) == 1784 and len(python_rows) == 43688,
         "entire fixed C10 and Python populations")
    requests = [row["request"] for row in python_rows]
    partition = selection(requests)
    rows, groups, type_by_name, parser_by_input, returned_python = [], {}, {}, {}, {}
    binding = []
    def append(symbol, args, expected, source, kind, flags=0):
        need(type(symbol) is int and 8 <= symbol <= 14
             and all(type(value) is int and 0 <= value <= U64 for value in args)
             and type(expected) is int and 0 <= expected <= U64,
             "ordinary uint64 arguments and actual expectation")
        position = len(rows)
        rows.append(dict(label="device-actual-" + str(position), symbol=symbol | flags,
            args=list(args), expected=expected, reference_index=None,
            device_reference=source, kind="device/actual-" + kind,
            expected_opaque_state=bool(flags & OPAQUE)))
        groups[kind] = groups.get(kind, 0) + 1
        return position

    def parser_calls(raw, expected, source, kind):
        first = len(rows)
        for offset, byte in enumerate(raw):
            flags = OPAQUE | (CHAIN if offset else 0)
            append(8, [0, byte], 0, dict(source, input_byte=offset), kind+"-step", flags)
        append(9, [0], expected, source, kind+"-finish", CHAIN if raw else 0)
        return dict(first=first, count=len(rows)-first, expected_final=expected)

    def cpp_snapshot(snapshot, source):
        value = descriptor(snapshot["type"], snapshot["index"])
        need(type(snapshot["has_index"]) is bool
             and type(snapshot["supports_as_strided"]) is bool,
             "actual C10 boolean observations remain typed")
        strings = {0:raw_hex(snapshot["str_hex"]), 2:raw_hex(snapshot["lower_hex"]),
                   3:raw_hex(snapshot["upper_hex"])}
        name = strings[2]
        if name in type_by_name:
            need(type_by_name[name] == snapshot["type"], "stable actual C10 spelling")
        else:
            type_by_name[name] = snapshot["type"]
        observed_hash = decimal(snapshot["hash_decimal"])
        integer(observed_hash, 0, U64, "complete unsigned C10 hash")
        values = {0:snapshot["type"], 1:snapshot["index"] & U64,
                  2:int(snapshot["has_index"]), 3:observed_hash,
                  4:int(snapshot["supports_as_strided"]), 5:len(strings[0]), 7:len(name)}
        for operation, expected in values.items():
            append(12, [value, operation], expected, dict(source, field="property:"+str(operation)),
                   "cpp-property")
        for style, raw in strings.items():
            for offset, byte in enumerate(raw):
                append(13, [value, style, offset], byte,
                       dict(source, field="format:"+str(style), offset=offset), "cpp-format")
        return value

    for index, row in enumerate(descriptors):
        requested = [index // 256, index % 256]
        need(row["index"] == index and row["request"] == requested,
             "all5376 original descriptor requests in exact order")
        source = dict(stream="cpp-descriptors", index=index, original_row=identity(row))
        value = descriptor(row["actual"]["type"], row["actual"]["index"])
        append(10, requested + [0], value, source, "cpp-from-parts")
        cpp_snapshot(row["actual"], source)
    need(len(type_by_name) == 21 and set(type_by_name.values()) == set(range(21)),
         "all actual C10 spellings are complete")

    for index, row in enumerate(parsers):
        need(row["index"] == index, "all1784 complete parser rows in exact order")
        raw = raw_hex(row["input_hex"])
        need(raw not in parser_by_input, "one retained row per declared raw-byte input")
        outcome = row["outcome"]
        if outcome["kind"] == "returned":
            expected = descriptor(outcome["actual"]["type"], outcome["actual"]["index"])
        else:
            need(outcome["kind"] == "raised" and outcome["exception"]["class"] == "c10::Error",
                 "whole actual C10 exception branch")
            expected = parser_error(raw, raw_hex(outcome["exception"]["message_hex"]))
        source = dict(stream="cpp-parser", index=index, original_row=identity(row))
        chain = parser_calls(raw, expected, source, "cpp-parser")
        parser_by_input[raw] = dict(row=row, expected=expected, native_chain=chain)
        if outcome["kind"] == "returned":
            cpp_snapshot(outcome["actual"], source)
        binding.append(dict(stream="cpp-parser", index=index, chain=chain))

    def py_snapshot(row, source):
        need([entry["operation"] for entry in row["snapshots"]] ==
             ["type", "index", "hash", "str", "repr"],
             "every returned Python device retains all five original observations")
        snapshots = {entry["operation"]:entry["outcome"] for entry in row["snapshots"]}
        name = python_text(snapshots["type"])
        need(name in type_by_name, "Python type bound to an actual C10 spelling")
        index_result = snapshots["index"]
        need(index_result["kind"] == "returned", "actual public index outcome")
        if index_result["result"]["value_kind"] == "none":
            index, has_index = -1, 0
        else:
            index = decimal(python_result(index_result, "integer")["decimal"])
            integer(index, -128, 127, "whole actual signed public index")
            has_index = 1
        value = descriptor(type_by_name[name], index)
        observed_hash = decimal(python_result(snapshots["hash"], "integer")["decimal"])
        integer(observed_hash, 0, U64, "whole actual Python hash")
        strings = {0:python_text(snapshots["str"]), 1:python_text(snapshots["repr"]), 2:name}
        properties = {0:type_by_name[name], 1:index & U64, 2:has_index, 3:observed_hash,
                      5:len(strings[0]), 6:len(strings[1]), 7:len(name)}
        for operation, expected in properties.items():
            append(12, [value, operation], expected,
                   dict(source, field="property:"+str(operation)), "python-property")
        for style, raw in strings.items():
            for offset, byte in enumerate(raw):
                append(13, [value, style, offset], byte,
                       dict(source, field="format:"+str(style), offset=offset), "python-format")
        return value

    def py_construct_expected(row, raw, explicit):
        outcome = row["outcome"]
        if outcome["kind"] == "returned":
            python_result(outcome, "device")
            return None
        message = python_exception(outcome, "RuntimeError")
        if explicit and message == INDEX_IN_TYPE + raw:
            return 6 << 32
        if explicit and message == b"Device index must not be negative":
            return 7 << 32
        return parser_error(raw, message)

    for index, (row, declared) in enumerate(zip(python_rows, partition["complete_partition"])):
        need(row["index"] == index and row["request"]["index"] == index,
             "every original Python row remains in complete order")
        route = declared["route"]
        if route == "frontend-observation-only":
            continue
        source = dict(stream="python", index=index, route=route, original_row=identity(row))
        start = len(rows)
        request = row["request"]
        if route in ("string-parser", "string-explicit-index"):
            raw = request["args"][0]["value"].encode("ascii")
            expected = py_construct_expected(row, raw, route == "string-explicit-index")
            successful = expected is None
            if successful:
                expected = py_snapshot(row, source)
                returned_python[index] = expected
            if route == "string-parser":
                parser_calls(raw, expected, source, "python-parser")
            else:
                base = parser_by_input.get(raw)
                if not successful and expected in (2 << 32, 3 << 32, 4 << 32, 5 << 32):
                    if base is not None:
                        need(base["row"]["outcome"]["kind"] == "raised"
                             and expected == base["expected"],
                             "complete actual Python/C10 parser errors agree when both were observed")
                    parser_calls(raw, expected, source, "python-explicit-parser-error")
                else:
                    need(base is not None and base["row"]["outcome"]["kind"] == "returned",
                         "successful parse/index application has an independent actual C10 base")
                    parser_calls(raw, base["expected"], source, "python-explicit-parser")
                    argument = request["args"][1]
                    present = int(argument["kind"] != "none")
                    number = decimal(argument["value"]) if present else 0
                    append(11, [base["expected"], number & U64, present], expected,
                           source, "python-explicit-index")
                    if base["row"]["outcome"]["actual"]["has_index"] is False:
                        actual_type = base["row"]["outcome"]["actual"]["type"]
                        append(10, [actual_type, number & U64, 1 if present else 2],
                               expected, source, "python-from-parts")
        elif route == "device-comparison":
            operation = OPERATIONS[request["operation"]]
            left, right = [argument["value"] for argument in request["args"]]
            need(left in returned_python and right in returned_python,
                 "both statically selected inputs returned complete actual devices")
            if row["outcome"]["kind"] == "returned":
                result = python_result(row["outcome"], "bool")
                need(type(result["value"]) is bool, "whole actual comparison Boolean")
                expected = int(result["value"])
            else:
                need(python_exception(row["outcome"], "TypeError") == b"comparison not implemented",
                     "complete original public ordering exception")
                expected = 14 << 32
            append(14, [returned_python[left], returned_python[right], operation],
                   expected, source, "python-comparison")
        else:
            raise ValueError("unknown statically selected device route")
        binding.append(dict(stream="python", index=index, route=route,
                            first=start, count=len(rows)-start))
        need(len(rows) > start, "every selected observation emits native obligations")

    selected = sum(value for key,value in partition["by_route"].items()
                   if key != "frontend-observation-only")
    need(len(binding) == 1784 + selected, "all selected observations have native bindings")
    return rows, dict(complete_actual_streams={key:identity(value) for key,value in actual.items()},
        cpp_descriptors=5376, cpp_parser_inputs=1784, python_observations=43688,
        python_selection=partition, python_selected_observations=selected,
        python_selected_successful_devices=len(returned_python),
        complete_actual_to_native_bindings=binding, native_calls_by_kind=groups,
        semantic_calls=len(rows), opaque_intermediate_calls=sum(row["expected_opaque_state"] for row in rows),
        parser_final_calls=sum(row["kind"].endswith("-finish") for row in rows),
        all_original_exception_and_warning_records_retained=True,
        unselected_observations_deleted=False, selected_failed_observations_skipped=False,
        expectations_from_actual_reference_only=True,
        HIA_parser_intermediate_states_used_as_expected_values=False,
        source_model_used_as_reference=False, Python_frontend_qualified=False,
        warning_once_and_context_state_qualified=False, public_qualification="HOLD")
