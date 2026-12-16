"""Pure complete C10 layout/memory-format observations; no expected-value model."""
import json
import re


def need(ok, reason):
    if not ok:
        raise ValueError("complete C10 layout-memory-format rows: " + reason)


def bytes_hex(value):
    need(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None,
         "entire original byte string in canonical hex")
    return bytes.fromhex(value)


def result(value, count_only):
    need(type(value) is dict and set(value) == {
        "enum_value", "underlying_bytes", "underlying_signed",
        "enum_hash_decimal", "stream", "stream_utf8_hex"},
        "complete actual enum value, underlying type, hash and stream metadata")
    need(type(value["enum_value"]) is int
         and type(value["underlying_bytes"]) is int and 0 < value["underlying_bytes"] <= 8
         and type(value["underlying_signed"]) is bool,
         "actual C++ enum underlying type without a source-model value")
    bits = value["underlying_bytes"] * 8
    low, high = (-(1 << (bits-1)), 1 << (bits-1)) if value["underlying_signed"] else (0, 1 << bits)
    need(low <= value["enum_value"] < high, "complete actual enum within its observed underlying type")
    if count_only:
        need(value["enum_hash_decimal"] is None and value["stream"] is None
             and value["stream_utf8_hex"] is None,
             "NumOptions sentinel is never passed to the enum stream or hash operation")
    else:
        need(type(value["enum_hash_decimal"]) is str
             and re.fullmatch(r"(?:0|[1-9][0-9]*)", value["enum_hash_decimal"]) is not None
             and 0 <= int(value["enum_hash_decimal"]) < 2**64
             and type(value["stream"]) is str
             and bytes_hex(value["stream_utf8_hex"]) == value["stream"].encode("utf-8"),
             "entire actual stream bytes and full uint64 hash without numeric rounding")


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
    raw = inputs.read(directory / "layout-memory-format-cpp-rows.jsonl")
    lines = raw.splitlines(keepends=True)
    requests = cases.cpp_requests()
    need(len(lines) == len(requests) == 24
         and all(line.endswith(b"\n") and line.strip() for line in lines)
         and contract["request_census"] == cases.census(),
         "all twelve enums, ten aliases and two count sentinels through complete EOF")
    records = []
    counts = dict(returned=0, raised=0)
    groups = {name: dict(requests=0, returned=0, raised=0) for name in ("enum", "alias", "count")}
    hash_calls = 0
    for index, (line, requested) in enumerate(zip(lines, requests)):
        row = json.loads(line)
        need(type(row) is dict and set(row) == {"index", "request", "outcome"}
             and type(row["index"]) is int and row["index"] == index
             and canonical(row["request"]) == canonical(requested),
             "every complete result-free native recipe in its original declared order")
        observed = row["outcome"]
        need(type(observed) is dict and observed.get("kind") in counts,
             "one complete actual C++ result or exception")
        if observed["kind"] == "returned":
            need(set(observed) == {"kind", "result"}, "entire actual returned enum metadata")
            result(observed["result"], requested["kind"] == "count")
            hash_calls += requested["kind"] != "count"
        else:
            need(set(observed) == {"kind", "exception"}, "entire actual native exception")
            exception(observed["exception"])
        counts[observed["kind"]] += 1
        groups[requested["kind"]]["requests"] += 1
        groups[requested["kind"]][observed["kind"]] += 1
        records.append(row)
    report = json.loads(inputs.read(directory / "layout-memory-format-cpp-report.json"))
    need(report["schema"] == "heptatorch.layout-memory-format.actual-cpp-reference.v1"
         and report["status"] == "OBSERVED_COMPLETE_LAYOUT_MEMORY_FORMAT_CPP_VALUES"
         and report["requests"] == len(records) == 24
         and report["returned"] == counts["returned"] and report["raised"] == counts["raised"]
         and report["stream_calls"] == groups["enum"]["requests"]+groups["alias"]["requests"] == 22
         and report["hash_calls"] == hash_calls and report["unexpected_exceptions"] == 0
         and report["release_NDEBUG"] is True
         and report["actual_Torch_native_executed"] is True
         and report["HIA_executed"] is False and report["Python_Torch_imported"] is False
         and report["candidate_values_read"] is False and report["native_schema_qualified"] is False,
         "complete release-reference report with no forced enum value, text or alias equality")
    actual = dict(cpp_rows=records)
    encoded = (canonical(actual)+"\n").encode("ascii")
    return encoded, dict(cpp_requests=len(records), cpp_enum_rows=groups["enum"]["requests"],
        cpp_alias_rows=groups["alias"]["requests"], cpp_count_rows=groups["count"]["requests"],
        cpp_outcomes=counts, cpp_group_outcomes=groups,
        actual_enum_stream_calls=22, actual_enum_hash_calls=hash_calls,
        complete_cpp_rows=identity(raw), complete_actual_data=identity(encoded),
        all_native_result_or_exception_rows_retained=True,
        no_source_model_or_HIA_status_mapping=True, native_schema_qualified=False)
