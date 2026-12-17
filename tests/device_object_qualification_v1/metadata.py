"""Actual-reference registration obligations plus separate raw ABI controls.

The ordered registered names are read from the complete actual C10 unknown-type
exception. Their enum values come from the complete actual descriptor stream.
No candidate source, model or native output supplies a semantic expectation.
"""
import hashlib
import json

U64 = (1 << 64) - 1


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def registration(actual):
    need(set(actual) == {"cpp_descriptors", "cpp_parser", "python_rows"}
         and len(actual["cpp_descriptors"]) == 5376
         and len(actual["cpp_parser"]) == 1784 and len(actual["python_rows"]) == 43688,
         "all complete independent actual reference streams")
    by_name = {}
    for index, row in enumerate(actual["cpp_descriptors"]):
        need(row["index"] == index and row["request"] == [index // 256, index % 256],
             "whole ordered actual C10 descriptor population")
        item = row["actual"]
        name = bytes.fromhex(item["lower_hex"]).decode("ascii")
        kind = item["type"]
        need(type(kind) is int and 0 <= kind < 21 and name
             and by_name.setdefault(name, kind) == kind,
             "one exact actual enum value per complete C10 spelling")
    need(len(by_name) == 21 and set(by_name.values()) == set(range(21)),
         "all actual DeviceType values and complete names")
    chosen = [row for row in actual["cpp_parser"] if row["input_hex"] == b"unknown".hex()]
    need(len(chosen) == 1, "one input-selected complete unknown-type observation")
    row = chosen[0]
    outcome = row["outcome"]
    need(outcome["kind"] == "raised" and outcome["exception"]["class"] == "c10::Error",
         "the actual unknown-type parser exception")
    message = bytes.fromhex(outcome["exception"]["message_hex"])
    first = b"Expected one of "
    last = b" device type at start of device string: unknown"
    need(message.startswith(first) and message.endswith(last),
         "complete actual registered-name exception envelope")
    names = message[len(first):-len(last)].decode("ascii").split(", ")
    need(names and len(names) == len(set(names)) and all(name in by_name for name in names),
         "entire actual declaration order bound to actual descriptor enum values")
    values = [by_name[name] for name in names]
    need(len(values) == len(set(values)) and len(values) < len(by_name),
         "parser registrations form their actual proper subset of DeviceType")
    return names, values, dict(input_selected_parser_row=identity(row),
        complete_exception_bytes=dict(bytes=len(message), sha256=hashlib.sha256(message).hexdigest()),
        actual_registration_names=names, actual_registration_values=values,
        actual_all_DeviceType_names=by_name,
        all_three_reference_streams_retained=True,
        candidate_source_or_results_used_as_expectations=False)


def fixtures(actual):
    names, values, source = registration(actual)
    rows = []
    def append(kind, operation, index, expected):
        rows.append(dict(label="device-object-registration-"+str(len(rows)),
            symbol=15, args=[operation, index], expected=expected,
            reference_index=None, kind="device-object-registration/"+kind,
            device_registration_reference=source["input_selected_parser_row"] if kind == "actual" else None,
            expected_opaque_state=False))
    append("actual", 0, 0, len(values))
    for index, value in enumerate(values):
        append("actual", 1, index, value)
    semantic = len(rows)
    operations = sorted(set(range(8)) | {255, 256, 2**32-1, 2**32, 2**63, U64})
    indices = sorted(set(range(len(values)+2)) | {63, 127, 255, 256, 2**32-1, 2**32, 2**63, U64})
    seen = set()
    for operation in operations:
        for index in indices:
            need((operation, index) not in seen, "unique raw registration ABI input")
            seen.add((operation, index))
            expected = (len(values) if operation == 0 else
                        values[index] if operation == 1 and index < len(values) else
                        12 << 32 if operation == 1 else 11 << 32)
            append("raw", operation, index, expected)
    need(semantic == 1 + len(names) and len(rows)-semantic == len(operations)*len(indices),
         "complete independent actual names and entire separate raw control product")
    return rows, dict(actual_registration=source,
        registration_actual_calls_per_load=semantic,
        registration_raw_controls_per_load=len(rows)-semantic,
        registration_calls_per_load=len(rows),
        registration_actual_foreign_calls=8*semantic,
        registration_raw_foreign_calls=8*(len(rows)-semantic),
        registration_foreign_calls=8*len(rows),
        raw_operation_domain=operations, raw_index_domain=indices,
        raw_ABI_controls_passed_to_Torch=0,
        semantic_expected_values_from_actual_reference=True,
        raw_status_values_from_explicit_new_ABI_contract=True,
        full_Python_device_frontend_qualified=False)
