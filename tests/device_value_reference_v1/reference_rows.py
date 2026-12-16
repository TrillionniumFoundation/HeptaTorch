"""Pure complete device observation readback; no Torch, HIA or expected model."""
import json
import re

SNAPSHOTS = ("type", "index", "hash", "str", "repr")


def need(ok, reason):
    if not ok:
        raise ValueError("complete device-value rows: " + reason)


def type_record(value):
    need(type(value) is dict and set(value) == {"module", "name", "qualname"}
         and all(type(item) is str and item for item in value.values()),
         "complete actual Python type identity")


def hex_record(value):
    need(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None,
         "complete canonical unnormalized byte string")
    return bytes.fromhex(value)


def result(value, references):
    need(type(value) is dict and "python_type" in value and "value_kind" in value,
         "entire actual returned Python object record")
    type_record(value["python_type"])
    kind = value["value_kind"]
    base = {"python_type", "value_kind"}
    if kind == "device":
        need(set(value) == base | {"object_ref"} and type(value["object_ref"]) is int
             and value["object_ref"] >= 0
             and value["python_type"] == dict(module="torch", name="device", qualname="device"),
             "actual public device identity without an unrecorded repr/hash/property call")
        references.add(value["object_ref"])
        return
    need(type(value.get("repr")) is str, "whole actual representation of a non-device value")
    base.add("repr")
    if kind == "bool":
        need(set(value) == base | {"value"} and type(value["value"]) is bool,
             "complete actual boolean return")
    elif kind == "integer":
        need(set(value) == base | {"decimal"} and type(value["decimal"]) is str
             and re.fullmatch(r"(?:0|-?[1-9][0-9]*)", value["decimal"]) is not None,
             "exact decimal arbitrary-precision integer, without JSON floating conversion")
    elif kind == "text":
        need(set(value) == base | {"value", "utf8_hex"} and type(value["value"]) is str
             and hex_record(value["utf8_hex"]) ==
                 value["value"].encode("utf-8", errors="surrogatepass"),
             "whole Unicode string and its separately retained surrogatepass UTF8 bytes")
    elif kind == "float":
        need(set(value) == base | {"hex"} and type(value["hex"]) is str
             and float.fromhex(value["hex"]).hex() == value["hex"],
             "whole actual float serialization, including infinities and NaNs")
    elif kind == "bytes":
        need(set(value) == base | {"bytes_hex"}, "whole original byte-like value")
        hex_record(value["bytes_hex"])
    else:
        need(kind in ("none", "other") and set(value) == base,
             "complete None or non-device argument representation")


def exception(value, references):
    need(type(value) is dict and set(value) == {
        "python_type", "message", "message_utf8_hex", "repr", "args_repr",
        "args", "attributes_repr", "traceback"}, "all original exception fields")
    type_record(value["python_type"])
    need(all(type(value[key]) is str for key in
             ("message", "message_utf8_hex", "repr", "args_repr", "attributes_repr", "traceback"))
         and hex_record(value["message_utf8_hex"]) ==
             value["message"].encode("utf-8", errors="surrogatepass")
         and value["traceback"].startswith("Traceback (most recent call last):\n")
         and type(value["args"]) is list,
         "complete original exception text, UTF8 and unfiltered traceback")
    for argument in value["args"]:
        result(argument, references)


def warnings(values):
    need(type(values) is list, "all actual warning records including an empty sequence")
    for value in values:
        need(type(value) is dict and set(value) == {
            "category", "message", "message_utf8_hex", "message_repr", "filename",
            "lineno", "line", "source_repr"}, "complete original warning fields")
        type_record(value["category"])
        need(all(type(value[key]) is str for key in
                 ("message", "message_utf8_hex", "message_repr", "filename", "source_repr"))
             and hex_record(value["message_utf8_hex"]) ==
                 value["message"].encode("utf-8", errors="surrogatepass")
             and type(value["lineno"]) is int and value["lineno"] > 0
             and (value["line"] is None or type(value["line"]) is str),
             "actual original warning text and byte encoding without normalization")


def outcome(value, references):
    need(type(value) is dict and value.get("kind") in ("returned", "raised"),
         "one complete actual returned or raised outcome")
    if value["kind"] == "returned":
        need(set(value) == {"kind", "result"}, "entire actual return branch")
        result(value["result"], references)
    else:
        need(set(value) == {"kind", "exception"}, "entire actual exception branch")
        exception(value["exception"], references)


def argument(recipe, value, results, references):
    result(value, references)
    kind = recipe["kind"]
    if kind == "device_ref":
        need(recipe["value"] in results and value == results[recipe["value"]],
             "argument references the exact earlier observed device object")
    elif kind in ("str", "str_subclass"):
        need(value["value_kind"] == "text" and value["value"] == recipe["value"],
             "entire requested Unicode argument")
    elif kind in ("int", "int_subclass"):
        need(value["value_kind"] == "integer" and value["decimal"] == recipe["value"],
             "entire requested integer argument without narrowing")
    elif kind == "bool":
        need(value["value_kind"] == "bool" and value["value"] is recipe["value"],
             "actual boolean argument distinct from an integer")
    elif kind in ("bytes", "bytearray", "memoryview"):
        need(value["value_kind"] == "bytes" and value["bytes_hex"] == recipe["value"],
             "entire original byte-like argument distinct from Unicode")
    elif kind == "none":
        need(value["value_kind"] == "none", "actual None argument")
    elif kind in ("float", "float_subclass"):
        need(value["value_kind"] == "float"
             and value["hex"] == float(recipe["value"]).hex(), "entire requested float argument")
    else:
        need(kind in ("tuple", "list", "dict", "object", "index_only", "int_only", "str_only")
             and value["value_kind"] == "other", "complete declared non-scalar argument")
    names = {
        "str": ("builtins", "str"), "str_subclass": ("__main__", "StringSubclass"),
        "int": ("builtins", "int"), "int_subclass": ("__main__", "IntSubclass"),
        "float": ("builtins", "float"), "float_subclass": ("__main__", "FloatSubclass"),
        "bool": ("builtins", "bool"), "bytes": ("builtins", "bytes"),
        "bytearray": ("builtins", "bytearray"), "memoryview": ("builtins", "memoryview"),
        "none": ("builtins", "NoneType"), "tuple": ("builtins", "tuple"),
        "list": ("builtins", "list"), "dict": ("builtins", "dict"),
        "object": ("__main__", "OrdinaryObject"), "index_only": ("__main__", "IndexOnly"),
        "int_only": ("__main__", "IntOnly"), "str_only": ("__main__", "StrOnly"),
        "device_ref": ("torch", "device"),
    }
    module, name = names[kind]
    need(value["python_type"] == dict(module=module, name=name, qualname=name),
         "actual argument type is the declared distinct input type")


def read(directory, contract, inputs, common, cases):
    requests = cases.requests()
    need(len(requests) == 43688 and cases.census() == contract["request_census"],
         "whole frozen result-free Python request population")
    raw = inputs.read(directory / "device-value-python-rows.jsonl")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == len(requests) and all(line.endswith(b"\n") and line.strip() for line in lines),
         "all complete actual Python observation rows through EOF")
    counts = {operation: dict(returned=0, raised=0, warnings=0)
              for operation in ("construct",) + cases.COMPARISONS}
    snapshot_counts = {name: dict(returned=0, raised=0, warnings=0) for name in SNAPSHOTS}
    results, references, bindings = {}, set(), []
    for index, (line, request) in enumerate(zip(lines, requests)):
        row = json.loads(line)
        need(type(row) is dict and set(row) == {
            "index", "request", "arguments", "outcome", "warnings", "snapshots"}
             and type(row["index"]) is int and row["index"] == index
             and common.canonical(row["request"]) == common.canonical(request),
             "every complete actual recipe in its unfiltered original order")
        arguments = row["arguments"]
        need(type(arguments) is dict and set(arguments) == {"args", "kwargs"}
             and type(arguments["args"]) is list and type(arguments["kwargs"]) is list
             and len(arguments["args"]) == len(request["args"])
             and len(arguments["kwargs"]) == len(request["kwargs"]),
             "entire actual positional and ordered keyword arguments")
        for recipe, value in zip(request["args"], arguments["args"]):
            argument(recipe, value, results, references)
        for recipes, values in zip(request["kwargs"], arguments["kwargs"]):
            need(type(values) is list and len(values) == 2, "whole actual keyword key/value pair")
            for recipe, value in zip(recipes, values):
                argument(recipe, value, results, references)
        outcome(row["outcome"], references)
        warnings(row["warnings"])
        counts[request["operation"]][row["outcome"]["kind"]] += 1
        counts[request["operation"]]["warnings"] += len(row["warnings"])
        returned_device = (row["outcome"]["kind"] == "returned"
                           and row["outcome"]["result"]["value_kind"] == "device")
        need(type(row["snapshots"]) is list
             and [item["operation"] for item in row["snapshots"]] ==
                 (list(SNAPSHOTS) if returned_device else []),
             "all five actual device observations are retained only for actual device results")
        if returned_device:
            results[index] = row["outcome"]["result"]
            bindings.append(dict(request_index=index, object_ref=results[index]["object_ref"]))
        for item in row["snapshots"]:
            need(type(item) is dict and set(item) == {"operation", "outcome", "warnings"},
                 "complete single actual getter/hash/str/repr invocation")
            outcome(item["outcome"], references)
            warnings(item["warnings"])
            snapshot_counts[item["operation"]][item["outcome"]["kind"]] += 1
            snapshot_counts[item["operation"]]["warnings"] += len(item["warnings"])
    report = inputs.json(directory / "device-value-python-report.json")
    binding_raw = inputs.read(directory / "device-value-python-bindings.json")
    snapshot_calls = sum(row["returned"]+row["raised"] for row in snapshot_counts.values())
    need(json.loads(binding_raw) == bindings and references == set(range(len(references))),
         "all actual device identity bindings and their complete contiguous recorded census")
    need(report["schema"] == "heptatorch.device-value.actual-reference.v1"
         and report["status"] == "OBSERVED_COMPLETE_DEVICE_PYTHON_VALUES"
         and report["observations_written"] == report["actual_primary_attempted"] == len(requests)
         and report["primary_requests"] == len(requests)
         and report["operation_counts"] == counts and report["snapshot_counts"] == snapshot_counts
         and report["actual_snapshot_calls"] == snapshot_calls == len(results)*5
         and report["actual_total_python_device_calls"] == len(requests)+snapshot_calls
         and report["successful_device_results"] == len(results)
         and report["actual_device_objects"] == len(references)
         and report["request_census"] == cases.census()
         and report["requests_sha256"] ==
             common.hashlib.sha256(common.canonical(requests).encode("ascii")).hexdigest()
         and report["rows"] == common.identity(raw) and report["device_bindings"] == common.identity(binding_raw)
         and report["actual_Torch_imported"] is True and report["actual_Torch_reference_executed"] is True
         and report["HIA_executed"] is False and report["HIA_or_source_model_results_read"] is False
         and report["device_value_ABI_runtime_qualified"] is False
         and report["public_acceptance_promoted"] is False and report["public_qualification"] == "HOLD",
         "complete source-bound actual observation report and recomputed counts without forced outcomes")
    return raw, dict(python_requests=len(requests), operation_counts=counts,
        successful_device_results=len(results), actual_device_objects=len(references),
        actual_snapshot_calls=snapshot_calls, snapshot_counts=snapshot_counts,
        actual_total_python_device_calls=len(requests)+snapshot_calls,
        language_level_argument_rejections_are_recorded_call_attempts=True,
        Torch_constructor_dispatch_count_not_inferred=True,
        original_exception_outcomes_preserved_without_normalization=True,
        Unicode_and_raw_byte_inputs_not_conflated=True,
        HIA_executed_by_reader=False, Torch_executed_by_reader=False,
        process_and_full_private_custody_require_calling_collector=True,
        value_core_subset_not_selected_here=True, public_qualification="HOLD")
