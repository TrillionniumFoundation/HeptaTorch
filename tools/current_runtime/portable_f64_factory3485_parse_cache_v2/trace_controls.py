"""Compare complete byte-domain original/derived parser rejection tracebacks."""
import argparse
import base64
import hashlib
import json
import sys
import traceback
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise AssertionError("parser full traceback controls: " + message)

def capture(module, role, raw, count):
    try:
        result = module.functions(raw, count) if role == "join3470" else module.funcs(raw)
        return dict(returned=True, items=[[name, base64.b64encode(body).decode()]
                                         for name, body in result.items()])
    except Exception as error:
        return dict(returned=False, exception_type=type(error).__name__, message=str(error),
                    complete_traceback=traceback.format_exc())

def variant(raw, path, filename, cache, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    module.__dict__["_explicit_full_bytes_parse_cache"] = cache
    sys.modules[name] = module
    exec(compile(raw, filename, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "exact isolated CPython 3.12.16")
    lock_raw = (HERE / "inputs.json").read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest() == args.expected_inputs_sha256, "whole caller-fixed v2 lock")
    lock = json.loads(lock_raw)
    raw = (HERE / "prepare.py").read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) ==
         {key: lock["files"]["prepare.py"][key] for key in ("bytes", "sha256")},
         "entire fixed source-preparation bootstrap")
    P = types.ModuleType("_parser_v2_trace_preparation")
    P.__file__ = str(HERE / "prepare.py")
    sys.modules[P.__name__] = P
    exec(compile(raw, P.__file__, "exec", dont_inherit=True, optimize=0), P.__dict__)
    payload, before = P.bootstrap(args.expected_inputs_sha256)
    controls_raw, controls_before = P.read(args.controls_report)
    need(P.pin(controls_raw)["sha256"] == args.expected_controls_sha256,
         "caller-fixed complete unchanged finite-controls report")
    controls = P.parse(controls_raw)
    need(controls["schema"] == "heptatorch.noalias3485.pure-parser-cache-finite-controls.v1"
         and controls["status"] == "PASS_FINITE_ORIGINAL_PARSER_VALUE_ORDER_AND_ACTIVE_GUARD_EQUIVALENCE_ONLY",
         "actual original finite-control report schema and status")
    cases = controls["differential_cases"]
    need(len(cases) == 702 and controls["accepted"] == 560 and controls["rejected"] == 142,
         "complete original 702-case denominator including all 142 rejecting byte cases")
    need(sum(bool(row["original"]["outcome"]["returned"]) for row in cases) == 560,
         "actual complete original accepted/rejected population")
    need(len(controls["additional_controls"]) == 22 and len(controls["source_and_api_rejections"]) == 17
         and len(controls["scanner_exceptions"]) == 2, "all original additional control populations")
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE), "fresh independent trace output")
    args.output.mkdir(mode=0o755)
    D = P.load(payload["core/derive.py"], HERE / "core/derive.py", "_parser_v2_trace_deriver")
    C = P.load(payload["core/cache.py"], HERE / "core/cache.py", "_parser_v2_trace_cache")
    V = P.load(payload["basis-v1/derive.py"], HERE / "basis-v1/derive.py", "_parser_v1_trace_counterexample")
    candidate_deriver, producer = P.derive_v2(payload["basis-v1/derive.py"])
    need(candidate_deriver == payload["core/derive.py"], "entire v2 producer matches explicit inverse")
    cache = C.MatchCache()
    original, derived, candidates, source_proofs, module_proofs = {}, {}, {}, {}, {}
    for role, basis in D.BASES.items():
        raw = payload["core/basis/" + basis["filename"]]
        logical = HERE / "core/basis" / basis["filename"]
        original[role] = P.load(raw, logical, "_parser_v2_original_" + role)
        derived[role], source_proofs[role] = D.load_derived(
            raw, logical, role, cache, "_parser_v2_derived_" + role)
        candidates[role] = D.derive(raw, role)[0]
        need(source_proofs[role] == controls["source_derivations"][role],
             "actual finite-control report binds the same entire derived source")
        module_proofs[role] = dict(
            lines=P.line_contract(raw, candidates[role]),
            callables=P.module_contract(original[role], derived[role], raw, logical),
            source_inverse=source_proofs[role])
    traces, positive, first_bad = [], [], {}
    for index, row in enumerate(cases):
        role, count = row["role"], row["count"]
        need(role in D.BASES, "fixed original parser role")
        raw = base64.b64decode(row["raw_base64"], validate=True)
        need(type(raw) is bytes, "all differential source fixtures are exact bytes")
        if row["original"]["outcome"]["returned"]:
            if role not in {item["role"] for item in positive}:
                old = capture(original[role], role, raw, count)
                new = capture(derived[role], role, raw, count)
                need(old == new and old["returned"], "positive same-callsite traceback harness sanity")
                positive.append(dict(index=index, case=row["case"], role=role, original=old, derived=new))
            continue
        cache.clear()
        start = cache.statistics()
        old = capture(original[role], role, raw, count)
        first = capture(derived[role], role, raw, count)
        second = capture(derived[role], role, bytes(bytearray(raw)), count)
        ending = cache.statistics()
        need(not old["returned"]
             and old["exception_type"] == row["original"]["outcome"]["exception_type"]
             and old["message"] == row["original"]["outcome"]["message"],
             "actual original rejection matches complete original finite controls")
        need(old == first == second, "complete original exception traceback unchanged: " + row["case"])
        tag = C.JOIN_TAG if role == "join3470" else C.GUARD_TAG
        need(ending["parsers"][tag]["scans"] == start["parsers"][tag]["scans"] + 1
             and ending["parsers"][tag]["hits"] == start["parsers"][tag]["hits"] + 1,
             "actual full scan followed by equal-bytes cache hit")
        record = dict(index=index, case=row["case"], role=role, count=count,
                      raw_base64=row["raw_base64"], original=old, derived_miss=first, derived_hit=second,
                      complete_traceback_bytes=len(old["complete_traceback"].encode()),
                      complete_traceback_sha256=hashlib.sha256(old["complete_traceback"].encode()).hexdigest(),
                      actual_one_scan_and_one_hit=True)
        traces.append(record)
        first_bad.setdefault(role, (raw, count))
    need(len(traces) == 142 and len(positive) == 2
         and set(first_bad) == set(D.BASES), "all original rejecting byte cases and both positive roles")
    rejected = []
    for role, basis in D.BASES.items():
        original_source = payload["core/basis/" + basis["filename"]]
        logical = HERE / "core/basis" / basis["filename"]
        raw, count = first_bad[role]
        old = capture(original[role], role, raw, count)
        multiline = V.derive(original_source, role)[0]
        wrong_lines = variant(multiline, logical, str(logical), C.MatchCache(),
                              "_parser_v1_multiline_" + role)
        changed_lines = capture(wrong_lines, role, raw, count)
        need(changed_lines["exception_type"] == old["exception_type"]
             and changed_lines["message"] == old["message"]
             and changed_lines["complete_traceback"] != old["complete_traceback"],
             "retaining only filename leaves the actual v1 multiline traceback counterexample")
        try:
            P.line_contract(original_source, multiline)
        except AssertionError as error:
            rejected.append(dict(case="v1-multiline-with-original-filename-" + role,
                                 exception_type=type(error).__name__, message=str(error),
                                 variant_source=P.pin(multiline), original=old, rejected_variant=changed_lines))
        else:
            raise AssertionError("multiline counterexample accepted")
        wrong_filename = variant(candidates[role], logical, str(logical) + ":explicit-pure-match-cache-v1",
                                 C.MatchCache(), "_parser_v1_filename_" + role)
        changed_filename = capture(wrong_filename, role, raw, count)
        need(changed_filename["exception_type"] == old["exception_type"]
             and changed_filename["message"] == old["message"]
             and changed_filename["complete_traceback"] != old["complete_traceback"],
             "single-line candidate with old marker still changes the actual complete traceback")
        try:
            P.module_contract(original[role], wrong_filename, original_source, logical)
        except AssertionError as error:
            rejected.append(dict(case="v1-filename-with-single-line-body-" + role,
                                 exception_type=type(error).__name__, message=str(error),
                                 variant_source=P.pin(candidates[role]), original=old,
                                 rejected_variant=changed_filename))
        else:
            raise AssertionError("filename counterexample accepted")
    attempts = [
        ("changed-entire-v1-producer",
         lambda: P.derive_v2(payload["basis-v1/derive.py"] + b"\n")),
        ("changed-entire-v2-producer",
         lambda: P.inverse_v2(payload["core/derive.py"] + b"\n", payload["basis-v1/derive.py"])),
        ("restored-old-filename-producer",
         lambda: P.inverse_v2(payload["core/derive.py"].replace(
             b"    filename = str(logical_path)\n",
             b"    filename = str(logical_path) + \":explicit-pure-match-cache-v1\"\n"),
             payload["basis-v1/derive.py"])),
        ("relative-logical-path",
         lambda: D.load_derived(payload["core/basis/join3470.py"], Path("join3470.py"),
                                "join3470", C.MatchCache(), "_rejected_relative_parser")),
    ]
    for name, attempt in attempts:
        try:
            attempt()
        except AssertionError as error:
            rejected.append(dict(case=name, exception_type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("source/filename mutation accepted: " + name)
    need(len(rejected) == 8, "all eight new filename/line/source rejection controls")
    _, after = P.bootstrap(args.expected_inputs_sha256)
    controls_again, controls_after = P.read(args.controls_report, P.pin(controls_raw))
    need(before == after and controls_before == controls_after and controls_again == controls_raw,
         "whole package and complete original finite report unchanged")
    report = dict(
        schema="heptatorch.noalias3485.pure-parser-cache-complete-tracebacks.v2",
        status="PASS_ALL_142_ORIGINAL_BYTE_REJECTIONS_KEEP_COMPLETE_TRACEBACK_ON_MISS_AND_HIT",
        inputs_before=before, inputs_after=after,
        original_finite_controls_before=controls_before, original_finite_controls_after=controls_after,
        producer_inverse=producer, original_finite_denominator=702,
        original_accepted=560, original_rejected=142, full_trace_cases=traces,
        additional_positive_sanity=positive, additional_rejection_controls=rejected,
        module_filename_and_line_proofs=module_proofs, cache_statistics=cache.statistics(),
        original_complete_parser_functions_executed=True,
        derived_complete_parser_functions_executed=True,
        original_module_disk_source_unchanged=True,
        actual_derived_source_pins_reported_explicitly=True,
        full_traceback_claim="all 142 exact-bytes rejecting cases from the unchanged 702-case control population",
        excluded_traceback_contexts=[
            "non-buffer inputs that fail inside the scanner rather than original retained guards",
            "resource exceptions inside helper allocation or hashing",
            "arbitrary globals monkeypatching, reflection, concurrent invocation, or bytes object identity"],
        caller_two_whole_reads_implemented_here=False,
        integration_caller_must_keep_original_two_reads=True,
        full_reader_executed=False, full_current_source_parsed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        performance_qualified=False, runtime_qualified=False)
    P.save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], original_finite_cases=702,
                          full_trace_cases=len(traces), additional_positive=len(positive),
                          additional_rejections=len(rejected)), sort_keys=True))
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256", required=True)
    parser.add_argument("--controls-report", type=Path, required=True)
    parser.add_argument("--expected-controls-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    return run(parser.parse_args())

if __name__ == "__main__":
    raise SystemExit(main())
