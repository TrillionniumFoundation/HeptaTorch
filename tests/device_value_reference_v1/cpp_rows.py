"""Read every actual release C10 device record without evaluating a device model."""
import json
import re


def need(ok, reason):
    if not ok:
        raise ValueError("complete C10 device rows: " + reason)


def bytes_hex(value):
    need(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None,
         "entire original byte string in canonical hex")
    return bytes.fromhex(value)


def snapshot(value):
    need(type(value) is dict and set(value) == {
        "type", "index", "has_index", "hash_decimal", "str_hex", "lower_hex",
        "upper_hex", "supports_as_strided"}, "all eight actual C10 observations")
    need(type(value["type"]) is int and 0 <= value["type"] < 21
         and type(value["index"]) is int and -128 <= value["index"] < 128
         and type(value["has_index"]) is bool
         and type(value["supports_as_strided"]) is bool
         and type(value["hash_decimal"]) is str
         and re.fullmatch(r"(?:0|[1-9][0-9]*)", value["hash_decimal"]) is not None
         and 0 <= int(value["hash_decimal"]) < 2**64,
         "actual declared C10 return types, including signed negative release indexes")
    for key in ("str_hex", "lower_hex", "upper_hex"):
        bytes_hex(value[key])


def exception(value):
    need(type(value) is dict and set(value) == {
        "class", "dynamic_type_hex", "message_hex", "what_hex",
        "what_without_backtrace_hex", "context_hex"}
         and value["class"] == "c10::Error" and type(value["context_hex"]) is list,
         "the entire original c10::Error record, without status mapping")
    for key in ("dynamic_type_hex", "message_hex", "what_hex", "what_without_backtrace_hex"):
        bytes_hex(value[key])
    need(value["dynamic_type_hex"] and value["message_hex"], "actual C++ class and complete message")
    for item in value["context_hex"]:
        bytes_hex(item)


def read(directory, contract, inputs, cases, canonical, identity):
    descriptor_raw = inputs.read(directory / "device-value-cpp-descriptors.jsonl")
    parser_raw = inputs.read(directory / "device-value-cpp-parser.jsonl")
    descriptor_lines = descriptor_raw.splitlines(keepends=True)
    parser_lines = parser_raw.splitlines(keepends=True)
    parser_requests = cases.cpp_parser_inputs()
    need(len(descriptor_lines) == 5376 and len(parser_lines) == len(parser_requests) == 1784
         and all(line.endswith(b"\n") and line.strip() for line in descriptor_lines+parser_lines)
         and contract["request_census"] == cases.census(),
         "all21-by256 descriptors and all1784 raw parser inputs retained through EOF")
    descriptors, parsers = [], []
    for index, line in enumerate(descriptor_lines):
        row = json.loads(line)
        device_type, index_byte = divmod(index, 256)
        need(type(row) is dict and set(row) == {"index", "request", "actual"}
             and type(row["index"]) is int and row["index"] == index
             and row["request"] == [device_type, index_byte]
             and all(type(value) is int for value in row["request"]),
             "every declared direct constructor input in complete source order")
        snapshot(row["actual"])
        descriptors.append(row)
    counts = dict(returned=0, raised=0)
    for index, (line, requested) in enumerate(zip(parser_lines, parser_requests)):
        row = json.loads(line)
        need(type(row) is dict and set(row) == {"index", "input_hex", "outcome"}
             and type(row["index"]) is int and row["index"] == index
             and bytes_hex(row["input_hex"]) == requested,
             "every original raw parser byte input without Unicode coercion")
        outcome = row["outcome"]
        need(type(outcome) is dict and outcome.get("kind") in counts,
             "one actual native parser return or exception")
        if outcome["kind"] == "returned":
            need(set(outcome) == {"kind", "actual"}, "complete actual returned device")
            snapshot(outcome["actual"])
        else:
            need(set(outcome) == {"kind", "exception"}, "complete actual parser error")
            exception(outcome["exception"])
        counts[outcome["kind"]] += 1
        parsers.append(row)
    report = inputs.json(directory / "device-value-cpp-report.json")
    need(report["schema"] == "heptatorch.device-value.actual-cpp-reference.v1"
         and report["status"] == "OBSERVED_COMPLETE_DEVICE_CPP_VALUES"
         and report["descriptor_constructions"] == len(descriptors) == 5376
         and report["descriptor_property_calls"] == len(descriptors)*8
         and report["parser_calls"] == len(parsers) == 1784
         and report["parser_returned"] == counts["returned"]
         and report["parser_raised"] == counts["raised"]
         and report["parser_property_calls"] == counts["returned"]*8
         and report["unexpected_exceptions"] == 0 and report["device_types"] == 21
         and report["index_bytes"] == 256 and report["release_NDEBUG"] is True
         and report["privateuse1_before_hex"] == report["privateuse1_after_hex"]
         == b"privateuseone".hex()
         and report["privateuse1_registered_before"] is False
         and report["privateuse1_registered_after"] is False
         and report["privateuse1_registry_reads"] == 4
         and report["actual_Torch_native_executed"] is True
         and report["HIA_executed"] is False and report["Python_Torch_imported"] is False
         and report["candidate_values_read"] is False and report["native_schema_qualified"] is False,
         "entire source-bound release reference completion and actual initial backend registry")
    actual = dict(cpp_descriptors=descriptors, cpp_parser=parsers)
    encoded = (canonical(actual)+"\n").encode("ascii")
    return encoded, dict(cpp_descriptors=len(descriptors), cpp_parser_calls=len(parsers),
        descriptor_property_calls=len(descriptors)*8, parser_property_calls=counts["returned"]*8,
        parser_outcomes=counts, primary_C10_constructor_calls=len(descriptors)+len(parsers),
        privateuse1_registry_reads=4,
        complete_descriptor_rows=identity(descriptor_raw), complete_parser_rows=identity(parser_raw),
        complete_actual_data=identity(encoded), all_raw_input_bytes_retained=True,
        no_source_model_or_HIA_status_mapping=True, native_schema_qualified=False)
