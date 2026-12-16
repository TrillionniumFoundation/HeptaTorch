"""Pure readback and ABI encoding of complete actual public dtype observations."""
import re
import struct

MEMBERS = ("is_floating_point", "is_complex", "is_signed", "itemsize",
           "to_real", "to_complex", "abbr")


def need(ok, reason):
    if not ok:
        raise ValueError("dtype property actual-row readback: " + reason)


def type_name(module, name):
    return dict(module=module, name=name, qualname=name)


def text_record(value):
    return dict(python_type=type_name("builtins", "str"), repr=repr(value),
                value_kind="text", value=value,
                utf8_hex=value.encode("utf-8", errors="surrogatepass").hex())


def error_status(member, enum_name, exception):
    need(set(exception) == {"python_type", "message", "message_utf8_hex", "repr",
                            "args_repr", "args", "attributes_repr", "traceback"}
         and exception["python_type"] == type_name("builtins", "RuntimeError")
         and all(type(exception[key]) is str for key in
                 ("message", "message_utf8_hex", "repr", "args_repr", "attributes_repr", "traceback")),
         "full unmodified actual RuntimeError fields")
    message = exception["message"]
    need(exception["message_utf8_hex"] == message.encode("utf-8", errors="surrogatepass").hex()
         and exception["args"] == [text_record(message)]
         and exception["args_repr"] == repr((message,))
         and exception["repr"] == "RuntimeError(" + repr(message) + ")"
         and exception["traceback"].startswith("Traceback (most recent call last):\n")
         and exception["traceback"].endswith("RuntimeError: " + message + "\n"),
         "complete actual exception message, arguments, representation and unfiltered traceback")
    if member == "is_signed":
        if message == "isSignedType not supported for quantized types":
            return 2
        if message == "Bits types are undefined":
            return 3
    if member == "to_complex" and message == "Unknown Complex ScalarType for " + enum_name:
        return 4
    raise ValueError("unrecognized complete actual public dtype exception: " + repr(message))


def returned_value(member, result, bindings):
    need(type(result) is dict and type(result.get("repr")) is str,
         "complete actual returned-object record")
    if member in ("is_floating_point", "is_complex", "is_signed"):
        need(set(result) == {"python_type", "repr", "value_kind", "value"}
             and result["python_type"] == type_name("builtins", "bool")
             and result["value_kind"] == "bool" and type(result["value"]) is bool
             and result["repr"] == repr(result["value"]), "actual bool object, not truthiness conversion")
        return int(result["value"])
    if member == "itemsize":
        need(set(result) == {"python_type", "repr", "value_kind", "decimal"}
             and result["python_type"] == type_name("builtins", "int")
             and result["value_kind"] == "integer" and type(result["decimal"]) is str
             and re.fullmatch(r"(?:0|[1-9][0-9]*)", result["decimal"]) is not None
             and result["repr"] == result["decimal"], "complete actual integer itemsize")
        value = int(result["decimal"])
        need(0 < value < 2**32, "actual itemsize fits the declared unsigned ABI value")
        return value
    if member in ("to_real", "to_complex"):
        need(set(result) == {"python_type", "repr", "value_kind", "dtype", "str"}
             and result["python_type"] == type_name("torch", "dtype")
             and result["value_kind"] == "dtype"
             and type(result["dtype"]) is int and 0 <= result["dtype"] < 47,
             "actual returned public dtype singleton resolved by identity")
        selected = bindings[result["dtype"]]
        need(result["repr"] == selected["repr"] and result["str"] == selected["str"],
             "whole returned singleton representation agrees with its actual binding")
        return result["dtype"]
    need(member == "abbr" and type(result.get("value")) is str
         and result == text_record(result["value"]), "complete actual abbreviation string")
    encoded = result["value"].encode("ascii")
    need(1 <= len(encoded) <= 10 and all(0x20 <= value <= 0x7e for value in encoded),
         "actual complete abbreviation fits the declared ASCII ABI")
    return encoded


def read(directory, contract, inputs, common, cases):
    """No Torch import, child process, HIA call or native/source result table."""
    requests = cases.requests()
    need(len(requests) == 329 and cases.MEMBERS == MEMBERS == tuple(contract["members"]),
         "all47-by7 independent requested public observations")
    bindings = inputs.json(directory / "dtype-bindings.json")
    need(type(bindings) is list and len(bindings) == 47, "complete actual singleton binding list")
    for index, (binding, fixed) in enumerate(zip(bindings, contract["public_types"])):
        wanted = dict(**fixed, python_type=type_name("torch", "dtype"),
                      str="torch." + fixed["python_name"], repr="torch." + fixed["python_name"])
        need(common.canonical(binding) == common.canonical(wanted) and fixed["id"] == index,
             "every actual public name/enum binding, with no Undefined singleton")
    raw = inputs.read(directory / "rows.jsonl")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == 329 and all(line.endswith(b"\n") and line.strip() for line in lines),
         "all329 complete actual observations through EOF")
    counts = {member: dict(returned=0, raised=0, warnings=0) for member in MEMBERS}
    packed, expansion = bytearray(), []
    for index, (line, request) in enumerate(zip(lines, requests)):
        row = common.json.loads(line)
        need(set(row) == {"index", "request", "actual_dtype", "outcome", "warnings"}
             and type(row["index"]) is int and row["index"] == index
             and common.canonical(row["request"]) == common.canonical(request)
             and common.canonical(row["actual_dtype"]) == common.canonical(bindings[request["dtype"]]),
             "every original public input, actual binding and source order")
        actual_warnings = row["warnings"]
        need(type(actual_warnings) is list, "complete actual warning list")
        for warning in actual_warnings:
            need(set(warning) == {"category", "message", "message_repr", "filename",
                                  "lineno", "line", "source_repr"}
                 and type(warning["category"]) is dict
                 and set(warning["category"]) == {"module", "name", "qualname"}
                 and all(type(value) is str for value in warning["category"].values())
                 and all(type(warning[key]) is str for key in
                         ("message", "message_repr", "filename", "source_repr"))
                 and type(warning["lineno"]) is int and warning["lineno"] > 0
                 and (warning["line"] is None or type(warning["line"]) is str),
                 "every complete unnormalized warning record")
        outcome = row["outcome"]
        need(type(outcome) is dict and outcome.get("kind") in ("returned", "raised"),
             "actual return or actual exception")
        member, dtype = request["member"], request["dtype"]
        counts[member][outcome["kind"]] += 1
        counts[member]["warnings"] += len(actual_warnings)
        if outcome["kind"] == "raised":
            need(set(outcome) == {"kind", "exception"}, "entire actual raised outcome")
            word = error_status(member, request["enum_name"], outcome["exception"]) << 32
            values = [(request["operation"], 0, word)]
        else:
            need(set(outcome) == {"kind", "result"}, "entire actual returned outcome")
            value = returned_value(member, outcome["result"], bindings)
            values = ([(6, 0, len(value))] + [(7, offset, byte) for offset, byte in enumerate(value)]
                      if member == "abbr" else [(request["operation"], 0, value)])
        for operation, byte_index, word in values:
            native_index = len(expansion)
            packed.extend(struct.pack("<5Q", native_index, operation, dtype, byte_index, word))
            expansion.append(dict(index=native_index, request=[operation, dtype, byte_index],
                actual_public_observation=index, actual_public_member=member,
                original_row_sha256=common.identity(line)["sha256"], actual_packed=word))
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.dtype-properties.actual-reference.v1"
         and report["status"] == "OBSERVED_COMPLETE329_ACTUAL_PUBLIC_DTYPE_MEMBERS"
         and report["observations_written"] == report["actual_public_members_attempted"] == 329
         and report["public_dtype_objects"] == 47 and report["public_members"] == 7
         and report["member_counts"] == counts
         and report["requests_sha256"] ==
             common.hashlib.sha256(common.canonical(requests).encode("ascii")).hexdigest()
         and report["rows"] == common.identity(raw)
         and report["dtype_bindings"] == common.identity(inputs.read(directory / "dtype-bindings.json"))
         and report["actual_Torch_imported"] is True and report["actual_Torch_reference_executed"] is True
         and report["HIA_executed"] is False and report["HIA_or_source_model_results_read"] is False
         and report["property_ABI_runtime_qualified"] is False
         and report["public_acceptance_promoted"] is False and report["public_qualification"] == "HOLD",
         "complete actual observation receipt and recomputed counts, without forced expected outcomes")
    need(sum(row["returned"] + row["raised"] for row in counts.values()) == 329
         and len({row["actual_public_observation"] for row in expansion}) == 329,
         "all public observations retained in the exact ABI expansion")
    return bytes(packed), dict(public_observations=329, public_dtype_objects=47,
        public_members=7, member_counts=counts, actual_ABI_requests=len(expansion),
        actual_abbreviation_bytes=sum(row["request"][0] == 7 for row in expansion),
        complete_public_to_ABI_expansion=expansion,
        all_ABI_values_derived_only_from_actual_public_records=True,
        original_exception_outcomes_preserved_without_normalization=True,
        invalid_raw_ABI_controls_in_public_reference=0,
        HIA_executed_by_reader=False, Torch_executed_by_reader=False,
        process_and_full_private_custody_require_calling_collector=True,
        property_ABI_runtime_qualified=False, public_qualification="HOLD")
