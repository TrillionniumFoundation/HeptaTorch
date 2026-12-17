"""Pure full C10 observations, original Boolean prefix and complete InferenceMode framing.

Valid flags/keyset transition answers come only from the actual C10 byte stream.
Raw refusal sentinels and validation statuses belong to the explicit scalar ABI.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_ROWS = ROOT / "tests/autograd_boolean_state_v1/reference_rows.py"
ORIGINAL_ROWS_PIN = {"bytes":8205,"sha256":"9f41084ca350f818c40bb4200f0600ab8379257703859730e0b938d90042020b"}
ORIGINAL_CONTRACT = ROOT / "tests/autograd_boolean_state_v1/reference-contract.json"
ORIGINAL_CONTRACT_PIN = {"bytes":17685,"sha256":"2cb7d95adc4a07e3f0477bba6f487e55cfc9e232058db895a4a2e2842f79b399"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def original_module(inputs):
    raw = inputs.read(ORIGINAL_ROWS, ORIGINAL_ROWS_PIN)
    specification = importlib.util.spec_from_file_location("inference_whole_original_boolean_rows", ORIGINAL_ROWS)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(ORIGINAL_ROWS), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.read(ORIGINAL_ROWS, ORIGINAL_ROWS_PIN) == raw,
         "the complete original Boolean pure reader remains unchanged")
    return result


class PrefixInputs:
    """Read four explicitly named retained original-prefix files without changing caller identities."""
    def __init__(self, inputs, directory):
        self.inputs = inputs
        directory = Path(directory).resolve(strict=True)
        self.paths = {
            directory / "answers.bin": directory / "answers-original-boolean.bin",
            directory / "report.json": directory / "report-original-boolean.json",
            directory.parent / "requests/requests.bin": directory.parent / "requests/original-boolean-requests.bin",
            directory.parent / "requests/request-manifest.json": directory.parent / "requests/original-boolean-manifest.json"}
        self.reads = {}

    def read(self, path, expected=None):
        logical = Path(path).resolve(strict=True)
        physical = self.paths.get(logical, logical).resolve(strict=True)
        raw = self.inputs.read(physical, expected)
        self.reads[str(logical)] = dict(physical=str(physical), **identity(raw))
        return raw

    def json(self, path):
        return json.loads(self.read(path))


def counters(cases, original_rows, original_cases):
    original = original_rows.counters(original_cases)
    operations = original["operations"] + [0]*7
    actual = original["actual_C10_requests_by_operation"] + [0]*7
    refusals = original["raw_wrapper_refusals_by_operation"] + [0]*7
    wrapper_success = [0]*14
    groups = dict(original["groups"], **{key:0 for key in cases.NEW_GROUPS})
    calls = dict(inference_field_getters=0, inference_field_setters=0, InferenceMode_scopes=0,
        inference_keyset_reads=0, inference_keyset_forces=0,
        inference_inner_exception_unwinds=0, inference_outer_exception_unwinds=0)
    requests, words, native_calls = original["requests"], original["response_words"], original["planned_candidate_native_export_calls"]
    for group, row in cases.new_requests():
        need(type(row) is tuple and len(row) == 8
             and all(type(value) is int and 0 <= value <= cases.U64_MAX for value in row),
             "all eight complete unsigned64 scalar state inputs are retained")
        op,a,b,c,d,e,f,g = row
        need(7 <= op <= 13, "the complete new operation range follows the old suite")
        operations[op] += 1
        groups[group] += 1
        requests += 1
        extent, count = cases.framing(row)
        words += extent
        native_calls += count
        if not cases.admitted(row):
            refusals[op] += 1
            continue
        if op == 10:
            wrapper_success[op] += 1
            continue
        actual[op] += 1
        if op == 7:
            if a >= 2:
                calls["InferenceMode_scopes"] += 1
                calls["inference_field_getters"] += 6
        elif op == 8:
            calls["InferenceMode_scopes"] += 1
            calls["inference_field_getters"] += 6
            calls["inference_field_setters"] += 6
            calls["inference_keyset_reads"] += 1
            calls["inference_keyset_forces"] += 1
        elif op == 9:
            calls["InferenceMode_scopes"] += 1
            calls["inference_field_getters"] += 6
            calls["inference_field_setters"] += 12
            calls["inference_keyset_reads"] += 1
            calls["inference_keyset_forces"] += 2
        elif op == 11:
            calls["InferenceMode_scopes"] += 1
            calls["inference_field_getters"] += 12
            calls["inference_field_setters"] += 6
            calls["inference_keyset_reads"] += 2
            calls["inference_keyset_forces"] += 1
        else:
            calls["InferenceMode_scopes"] += 2
            calls["inference_field_getters"] += 36
            calls["inference_field_setters"] += 12
            calls["inference_keyset_reads"] += 6
            calls["inference_keyset_forces"] += 2
            if op == 13:
                calls["inference_inner_exception_unwinds"] += 1
                calls["inference_outer_exception_unwinds"] += 1
    need(requests == cases.REQUESTS == 477339
         and words == cases.RESPONSE_WORDS == 2055627
         and native_calls == cases.NATIVE_EXPORT_CALLS == 1531359
         and groups == dict(original_cases.GROUPS, **cases.NEW_GROUPS),
         "every old and new request, response, full input group and planned native call")
    need(sum(actual) + sum(refusals) + sum(wrapper_success) == requests
         and sum(actual) == 204564 and sum(refusals) == 272337 and sum(wrapper_success) == 438,
         "actual C10 requests, refused raw inputs and successful wrapper validations are disjoint")
    return dict(requests=requests, response_words=words,
        planned_candidate_native_export_calls=native_calls, groups=groups, operations=operations,
        complete_original_boolean_population=original,
        actual_C10_requests_by_operation=actual, raw_wrapper_refusals_by_operation=refusals,
        wrapper_only_successful_validations_by_operation=wrapper_success,
        actual_C10_requests=sum(actual), raw_wrapper_refusals=sum(refusals),
        wrapper_only_successful_validations=sum(wrapper_success),
        direct_inference_reference_helper_and_scope_counters=calls,
        raw_refusals_or_validation_statuses_are_C10_return_values=False,
        planned_candidate_calls_are_actual_reference_calls=False)


def read(directory, contract, inputs, cases):
    directory = Path(directory).resolve(strict=True)
    root = directory.parent
    parent_cases = cases.original()
    parent_rows = original_module(inputs)
    old_contract = json.loads(inputs.read(ORIGINAL_CONTRACT, ORIGINAL_CONTRACT_PIN))
    prefix = PrefixInputs(inputs, directory)
    original_answers, original_population = parent_rows.read(directory, old_contract, prefix, parent_cases)
    need(set(prefix.reads) == {str(path) for path in prefix.paths},
         "all four complete original-prefix files pass every unchanged original pure-reader predicate")
    old_report = inputs.json(directory / "report-original-boolean.json")
    request_raw, request_population = cases.encoded()
    need(inputs.read(root / "requests/requests.bin") == request_raw,
         "all actual complete eight-u64 requests equal the entire immutable result-free input generator")
    manifest = dict(schema="heptatorch.inference-mode-state.result-free-requests.v1",
        **request_population, input=identity(request_raw), expected_outputs_included=False)
    need(inputs.json(root / "requests/request-manifest.json") == manifest,
         "the complete manifest retains the exact original input inverse and contains no expected answers")
    census = counters(cases, parent_rows, parent_cases)
    need(census["complete_original_boolean_population"] ==
         {key:value for key,value in original_population.items()
          if key in census["complete_original_boolean_population"]},
         "the entire independent old Boolean coverage census agrees with the unchanged old reader")
    raw = inputs.read(directory / "answers.bin")
    need(len(raw) == census["response_words"] * 8
         and raw[:len(original_answers)] == original_answers
         and len(original_answers) == 364549 * 8,
         "all observed words include the entire exact original Boolean response prefix")
    words = iter(struct.iter_unpack("<Q", raw[len(original_answers):]))
    consumed = 364549
    constants = {}
    for group, row in cases.new_requests():
        op,a,b,c,d,e,f,g = row
        extent, _ = cases.framing(row)
        observed = [next(words)[0] for _ in range(extent)]
        consumed += extent
        valid = cases.admitted(row)
        if not valid:
            expected = [cases.U64_MAX,a,b,c,a,b,c] if op == 11 else [cases.U64_MAX]
            need(observed == expected,
                 "all raw wrapper refusals keep the exact sentinel and all original state words atomically")
        elif op == 7:
            constants[a] = observed[0]
            if a >= 2:
                need(observed[0] < 64, "the actual constructor's six Boolean getters form one bounded word")
        elif op == 8:
            if c == 0:
                need(observed[0] < 64, "the actual flags transition has all six Boolean bits")
        elif op == 9:
            need(observed == [a],
                 "a real C10 guard destructor restores the complete observed previous selected word")
        elif op == 10:
            need(observed == [0], "the separate valid-wrapper status is zero and is not a C10 observation")
        elif op == 11:
            need(observed[0] == 0 and observed[1] < 64 and observed[4:] == [a,b,c],
                 "the actual constructor plus destructor retains complete flags and both logical keysets")
        else:
            triples = [observed[index:index+3] for index in range(0,18,3)]
            need(len(triples) == 6 and all(value[0] < 64 for value in triples)
                 and triples[0] == [a,b,c] and triples[3] == [f,b^g,c^g^cases.U64_MAX]
                 and triples[4] == triples[1] and triples[5] == triples[0],
                 "all six actual normal/exception snapshots retain exact mutations and full nested restoration")
    need(consumed == census["response_words"] and next(words,None) is None and set(constants) == {0,1,2,3},
         "all actual response words and four independently observed constant selectors are consumed")
    report = inputs.json(directory / "report.json")
    required = {"schema","pid","ppid","requests","response_words","actual_Torch_native_executed",
        "complete_original_boolean","operations","keysets_are_logical_raw_repr",
        "arbitrary_RAW_keysets_installed_through_C10_API","valid_results_modeled",
        "Tensor_or_dispatch_consumers_qualified","production_TLS_integration_qualified",
        "SafePyObject_semantics_qualified"} | set(census["direct_inference_reference_helper_and_scope_counters"])
    need(set(report) == required
         and report["schema"] == "heptatorch.inference-mode-state.actual-c10.v1"
         and all(type(report[key]) is int and report[key] == old_report[key] and report[key] > 0
                 for key in ("pid","ppid"))
         and report["requests"] == census["requests"] and report["response_words"] == census["response_words"]
         and report["operations"] == census["operations"]
         and report["complete_original_boolean"] == old_report
         and report["actual_Torch_native_executed"] is True
         and report["keysets_are_logical_raw_repr"] is True
         and report["arbitrary_RAW_keysets_installed_through_C10_API"] is True
         and all(report[key] is False for key in ("valid_results_modeled","Tensor_or_dispatch_consumers_qualified",
                                                 "production_TLS_integration_qualified","SafePyObject_semantics_qualified"))
         and all(type(report[key]) is int and report[key] == value
                 for key,value in census["direct_inference_reference_helper_and_scope_counters"].items()),
         "the complete real C10 report binds every original and new call/scope/unwind counter")
    need(contract["population"]["requests"] == census["requests"]
         and contract["population"]["response_words"] == census["response_words"]
         and contract["population"]["native_export_calls"] == census["planned_candidate_native_export_calls"],
         "the complete declared population remains required")
    return raw, dict(**census, input=identity(request_raw), answers=identity(raw),
        complete_original_boolean_readback=original_population,
        complete_original_boolean_report=old_report,
        complete_original_prefix_read_paths=prefix.reads,
        actual_observed_constant_selectors={str(key):value for key,value in sorted(constants.items())},
        original_nested_normal=9216, original_nested_exception=9216,
        inference_nested_normal=33792, inference_nested_exception=33792,
        six_full_state_snapshots_per_nested_inference_case=True,
        valid_C10_transition_answers_modeled_by_reader=False,
        all_answers_retained_unchanged=True, native_or_Torch_executed_by_reader=False)
