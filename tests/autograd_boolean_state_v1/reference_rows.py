"""Pure framing and input-only coverage of the complete actual C10 reference.

This module never computes a valid boolean-state answer. It distinguishes
actual C10 input requests from the uint64 wrapper's documented raw refusals.
The refusal sentinel is a wrapper contract, not an upstream C10 return code.
"""
import hashlib
import json
from pathlib import Path
import struct

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def admitted(row):
    operation, state, field, enabled = row
    if operation == 0:
        return row == (0, 0, 0, 0)
    if operation == 1:
        return state < 64 and field < 6
    if operation in (2, 3):
        return state < 64 and field < 6 and enabled < 2
    if operation == 4:
        record = field
        return state < 64 and 1024 <= record < 2048 and (record // 128) % 8 < 6
    if operation in (5, 6):
        return state < 64 and field < 6 and enabled < 24
    raise ValueError("no unrecognized operation in the complete result-free input domain")


def counters(cases):
    operations, actual, refusals = [0]*7, [0]*7, [0]*7
    calls = dict(getters=0, setters=0, AutoGradMode_scopes=0,
                 AutoFwGradMode_scopes=0, explicit_field_restore_scopes=0,
                 inner_exception_unwinds=0, outer_exception_unwinds=0)
    groups = {key: 0 for key in cases.GROUPS}
    words, requests, candidate_calls = 0, 0, 0
    def guard(field):
        if field == 0:
            calls["AutoGradMode_scopes"] += 1
        elif field == 2:
            calls["AutoFwGradMode_scopes"] += 1
        else:
            calls["explicit_field_restore_scopes"] += 1
            calls["getters"] += 1
            calls["setters"] += 2
    for group, row in cases.requests():
        need(type(row) is tuple and len(row) == 4
             and all(type(value) is int and 0 <= value <= cases.U64_MAX for value in row),
             "all four original unsigned64 inputs are retained exactly")
        operation, state, field, enabled = row
        operations[operation] += 1
        groups[group] += 1
        requests += 1
        words += 6 if operation in (5, 6) else 1
        candidate_calls += 5 if operation in (5, 6) else 1
        if not admitted(row):
            refusals[operation] += 1
            continue
        actual[operation] += 1
        if operation == 0:
            calls["getters"] += 6
        elif operation == 1:
            calls["setters"] += 6
            calls["getters"] += 1
        elif operation == 2:
            calls["setters"] += 7
            calls["getters"] += 6
        elif operation == 3:
            calls["setters"] += 6
            calls["getters"] += 7
            guard(field)
        elif operation == 4:
            calls["setters"] += 13
            calls["getters"] += 7
            guard((field // 128) % 8)
        else:
            calls["setters"] += 7
            calls["getters"] += 36
            guard(field)
            guard(enabled // 4)
            if operation == 6:
                calls["inner_exception_unwinds"] += 1
                calls["outer_exception_unwinds"] += 1
    need(requests == cases.REQUESTS == 272389
         and words == cases.RESPONSE_WORDS == 364549
         and candidate_calls == cases.NATIVE_EXPORT_CALLS == 346117
         and groups == cases.GROUPS,
         "every original request, framing word, planned candidate call and input group remains complete")
    return dict(requests=requests, response_words=words,
        planned_candidate_native_export_calls=candidate_calls, groups=groups,
        operations=operations, actual_C10_requests_by_operation=actual,
        raw_wrapper_refusals_by_operation=refusals,
        actual_C10_requests=sum(actual), raw_wrapper_refusals=sum(refusals),
        direct_reference_helper_and_scope_counters=calls,
        raw_refusals_are_C10_API_results=False,
        planned_candidate_calls_are_actual_reference_calls=False)


def read(directory, contract, inputs, cases):
    directory = Path(directory).resolve(strict=True)
    root = directory.parent
    request_raw, request_population = cases.encoded()
    need(inputs.read(root / "requests/requests.bin") == request_raw,
         "whole actual binary requests equal the complete immutable result-free generator")
    wanted_manifest = dict(schema="heptatorch.autograd-boolean-state.result-free-requests.v1",
        **request_population, input=identity(request_raw), expected_outputs_included=False)
    need(inputs.json(root / "requests/request-manifest.json") == wanted_manifest,
         "complete request manifest contains no observed or modeled answers")
    census = counters(cases)
    need(census["operations"] == [1, 1408, 33536, 33536, 185476, 9216, 9216]
         and census["actual_C10_requests"] == 118811
         and census["raw_wrapper_refusals"] == 153578,
         "complete independent actual-C10 and raw-wrapper populations are disjoint")
    raw = inputs.read(directory / "answers.bin")
    need(len(raw) == census["response_words"] * 8,
         "every complete observed unsigned64 response word is present")
    words = iter(struct.iter_unpack("<Q", raw))
    consumed = 0
    for group, row in cases.requests():
        operation, state, field, enabled = row
        extent = 6 if operation in (5, 6) else 1
        actual = [next(words)[0] for _ in range(extent)]
        consumed += extent
        if not admitted(row):
            need(actual == [cases.U64_MAX],
                 "raw uint64 wrapper refusal retains its documented sentinel, without claiming a C10 call")
        elif operation == 1:
            need(actual[0] in (0, 1), "an actual C10 boolean getter has a boolean representation")
        elif operation == 3:
            need(1024 <= actual[0] < 1792 and (actual[0] // 128) % 8 == field,
                 "the reference's complete guard record framing retains its requested field")
        else:
            need(all(0 <= value < 64 for value in actual),
                 "every actual six-boolean state snapshot has a complete bounded representation")
    need(consumed == census["response_words"] and next(words, None) is None,
         "all observed response words are consumed exactly once")
    report = inputs.json(directory / "report.json")
    required = {"schema", "pid", "ppid", "requests", "response_words",
        "actual_Torch_native_executed", "getters", "setters", "AutoGradMode_scopes",
        "AutoFwGradMode_scopes", "explicit_field_restore_scopes",
        "inner_exception_unwinds", "outer_exception_unwinds", "operations",
        "Tensor_consumers_qualified", "Python_context_managers_qualified"}
    need(set(report) == required
         and report["schema"] == "heptatorch.autograd-boolean-state.actual-c10.v1"
         and all(type(report[key]) is int and report[key] > 0 for key in ("pid", "ppid"))
         and report["requests"] == census["requests"]
         and report["response_words"] == census["response_words"]
         and report["operations"] == census["operations"]
         and report["actual_Torch_native_executed"] is True
         and report["Tensor_consumers_qualified"] is False
         and report["Python_context_managers_qualified"] is False
         and all(type(report[key]) is int and report[key] == value
                 for key, value in census["direct_reference_helper_and_scope_counters"].items()),
         "the entire actual C10 child report preserves every direct helper call, guard and exception unwind")
    need(contract["population"]["requests"] == census["requests"]
         and contract["population"]["response_words"] == census["response_words"]
         and contract["population"]["native_export_calls"] == census["planned_candidate_native_export_calls"],
         "complete original declared input and output framing remains required")
    return raw, dict(**census, input=identity(request_raw), answers=identity(raw),
        six_snapshots_per_nested_case=True, nested_normal=9216, nested_exception=9216,
        valid_C10_answers_modeled_by_reader=False, all_answers_retained_unchanged=True,
        native_or_Torch_executed_by_reader=False)
