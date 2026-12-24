#!/usr/bin/env python3
"""Profile one complete original SOURCE verifier; never substitute a cached or partial result."""
import argparse
import cProfile
import copy
import hashlib
import json
import marshal
import math
import os
from pathlib import Path
import pstats
import signal
import sys
import time
import traceback
import types

PREFIX = "continuation/joint_verifier_profile_v1/"
SELF = PREFIX + "profile_source.py"
ORIGINAL = {"path":"continuation/current_core_joint_repairs_v1/apply_composition.py","blob_sha":"2abed1903a0b09a8a26fc2d48de468f98ddcaa59","bytes":35440,"sha256":"f145ba40d470692e01d306c72e657e31e8ecdc5750f276ce21fd03d985d521e0"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identical(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(identical(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(identical(x, y) for x, y in zip(a, b))
    return a == b


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bootstrap(args):
    root = Path(args.repository).absolute()
    need(root.resolve(strict=True) == root and Path.cwd() == root, "canonical repository and cwd")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1, "actual isolated CPython3.12 SOURCE process")
    original_path = root / ORIGINAL["path"]
    raw = original_path.read_bytes()
    need(identity(raw) == {k: ORIGINAL[k] for k in ("blob_sha", "bytes", "sha256")},
         "whole fixed original SOURCE module")
    A = types.ModuleType("joint_cost_original_utilities")
    A.__file__ = str(original_path)
    exec(compile(raw, str(original_path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    custody.read(original_path, ORIGINAL, 1 << 20)
    input_path = Path(args.input).absolute()
    need(input_path == root / (PREFIX + "input.json"), "exact independent input path")
    input_raw = custody.read(input_path, limit=2 << 20)
    need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "complete input SHA256")
    I = A.decode(input_raw)
    need(I["schema"] == "heptatorch.joint-verifier-profile.input.v1"
         and identical(I["programs"]["original_apply"], ORIGINAL), "fixed replay contract")
    files, compiled = {}, []
    for pin in I["files"]:
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and pin["path"] not in files,
             "one complete source identity per path")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = data
        if pin["path"].endswith(".py"):
            compile(data, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(list(files) == sorted(files) and len(files) == I["file_count"]
         and len(compiled) == I["python_count"]
         and sum(map(len, files.values())) == I["full_file_bytes"], "complete input population")
    need(Path(__file__).absolute() == root / SELF and I["programs"]["controls"]["path"] == SELF,
         "fixed actual control program")
    for pin in I["programs"].values():
        need(any(identical(pin, row) for row in I["files"]), "each program is a complete input")
    source_pin = I["source_input"]
    _, SI = A.bind_input(root, root / source_pin["path"], source_pin["sha256"],
                         "apply", custody, original_path)
    need(identical(SI, A.decode(files[source_pin["path"]]))
         and identical(SI["programs"]["apply"], ORIGINAL)
         and all(any(identical(pin, row) for row in I["files"]) for pin in SI["fixed_dependencies"]),
         "entire unchanged original SOURCE closure")
    return A, custody, root, I, SI, files, compiled



def function_key(value):
    need(type(value) is tuple and len(value) == 3 and type(value[0]) is str
         and type(value[1]) is int and value[1] >= 0 and type(value[2]) is str,
         "complete cProfile function key")
    return dict(filename=value[0], line=value[1], name=value[2])


def statistics_rows(stats):
    rows = []
    for key in sorted(stats):
        value = stats[key]
        need(type(value) is tuple and len(value) == 5, "all five cProfile function statistics")
        primitive, calls, self_time, cumulative, callers = value
        need(type(primitive) is int and type(calls) is int and 0 <= primitive <= calls
             and all(type(v) is float and math.isfinite(v) and v >= 0 for v in (self_time, cumulative))
             and type(callers) is dict, "complete counters and finite timing fields")
        edges = []
        for caller in sorted(callers):
            metrics = callers[caller]
            need(type(metrics) is tuple and len(metrics) == 4
                 and all(type(metrics[i]) is int and metrics[i] >= 0 for i in (0, 1))
                 and all(type(metrics[i]) is float and math.isfinite(metrics[i]) and metrics[i] >= 0
                         for i in (2, 3)), "all four cProfile caller-edge fields")
            edges.append(dict(function=function_key(caller), metrics=list(metrics)))
        rows.append(dict(function=function_key(key), primitive_calls=primitive, total_calls=calls,
                         self_seconds=self_time, cumulative_seconds=cumulative, callers=edges))
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "repair", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    A, custody, root, I, SI, files, compiled = bootstrap(args)
    repair, output = Path(args.repair).absolute(), Path(args.output).absolute()
    A.no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh complete profile output")
    for base in (root, repair):
        need(output != base and output not in base.parents and base not in output.parents,
             "profile output outside admitted source trees")
    output.mkdir(mode=0o700, parents=True)
    result = dict(schema="heptatorch.joint-verifier-profile.complete-source.v1", status="RUNNING",
                  actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                  native_compilation=False, native_qualification=False, full_PyTorch_qualification=False,
                  profiled_program=ORIGINAL, complete_original_verifier_calls=0,
                  complete_original_verifier_returned=False, full_original_SOURCE_report_equal=False,
                  physical_reads_omitted=False, family_controls_omitted=False,
                  timing_includes_profiler_and_read_observer_overhead=True,
                  measured_speedup_claim=False)
    profiler, observed_custody, original_read = None, None, None
    reads, output_names = [], []
    raw_original, saved = None, None
    elapsed = None
    code = 1
    previous_term = signal.getsignal(signal.SIGTERM)
    def interrupted(number, frame):
        raise RuntimeError("bounded complete verifier profile received signal " + str(number))
    signal.signal(signal.SIGTERM, interrupted)
    try:
        need(sys.getprofile() is None, "one isolated cProfile observer with no pre-existing profile callback")
        raw_original = custody.read(repair / "REPORT.json", limit=4 << 20)
        saved = A.decode(raw_original)
        need(saved["schema"] == A.SOURCE_SCHEMA and saved["status"] == A.SOURCE_STATUS,
             "complete successful original joint SOURCE report")
        parent, parent_client = Path(saved["parent_source"]), Path(saved["parent_client14"])
        candidate, client14 = repair / "candidate", repair / "client14"
        need(saved["candidate"] == str(candidate) and saved["client14"] == str(client14),
             "same actual complete candidate and original client roots")
        for path, fact in saved["complete_input_custody"].items():
            need(path == fact["path"], "complete original custody path")
            custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            need(identical(custody.files[path], fact), "whole original bytes and all nine physical fields")
        observed_custody = A.Custody()
        for path, fact in copy.deepcopy(custody.files).items():
            observed_custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            need(identical(observed_custody.files[path], fact), "whole same physical inputs before profiling")
        original_read = observed_custody.read
        def traced_read(path, expected=None, limit=32 << 20):
            data = original_read(path, expected, limit)
            reads.append(dict(path=str(Path(path)), expected=copy.deepcopy(expected), limit=limit,
                              identity=copy.deepcopy(observed_custody.files[str(Path(path))]["identity"])))
            return data
        observed_custody.read = traced_read
        profiler = cProfile.Profile()
        result["original_verifier_call_attempted"] = True
        started = time.monotonic()
        try:
            returned = profiler.runcall(A.verify_candidate, root, SI, parent, parent_client,
                                       candidate, client14, observed_custody)
            result["complete_original_verifier_returned"] = True
        finally:
            elapsed = time.monotonic() - started
            profiler.disable()
            observed_custody.read = original_read
        need(sys.getprofile() is None, "cProfile callback completely removed after the original call")
        encoded = A.encode(returned)
        need(len(encoded) <= 4 << 20, "unchanged complete original SOURCE report byte bound")
        need(set(saved) == set(returned) | {"complete_input_custody", "all_input_bytes_and_nine_fields_unchanged"}
             and saved["all_input_bytes_and_nine_fields_unchanged"] is True
             and all(identical(saved[key], value) for key, value in returned.items()),
             "every complete original verifier report field equals the actual SOURCE producer")
        need(set(returned["complete_original_SOURCE_controls"]) ==
             {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"},
             "all five original family control reports reran")
        result["complete_verifier_report"] = A.put(output / "original-verifier-report.json", encoded)
        output_names.append("original-verifier-report.json")
        result["complete_original_SOURCE_report"] = dict(path=str(repair / "REPORT.json"), **identity(raw_original))
        result["complete_five_family_control_reports"] = {
            name: identity(A.encode(value)) for name, value in returned["complete_original_SOURCE_controls"].items()}
        result["full_original_SOURCE_report_equal"] = True
        result["whole_original_verifier_report_identity"] = identity(encoded)
        code = 0
    except BaseException as error:
        result["primary"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.signal(signal.SIGTERM, previous_term)
        if profiler is not None:
            profiler.disable()
        if observed_custody is not None and original_read is not None:
            observed_custody.read = original_read
        try:
            if profiler is not None:
                stats = pstats.Stats(profiler)
                rows = statistics_rows(stats.stats)
                target = (A.verify_candidate.__code__.co_filename,
                          A.verify_candidate.__code__.co_firstlineno, A.verify_candidate.__code__.co_name)
                need(target in stats.stats and stats.stats[target][0:2] == (1, 1),
                     "exactly one actual complete original verifier entry in cProfile")
                result["complete_original_verifier_calls"] = 1
                profile_raw = marshal.dumps(stats.stats)
                need(len(profile_raw) <= 64 << 20, "complete binary profile within original retained-file cap")
                need(identical(statistics_rows(marshal.loads(profile_raw)), rows),
                     "complete binary cProfile counters and all caller edges equal the full JSON form")
                result["complete_binary_profile"] = A.put(output / "profile.pstats", profile_raw)
                output_names.append("profile.pstats")
                profile = dict(schema="heptatorch.joint-verifier-profile.complete-statistics.v1",
                               status=("RECORDED_COMPLETE_ORIGINAL_VERIFIER_CALL_PROFILE"
                                       if result["complete_original_verifier_returned"]
                                       else "RECORDED_PARTIAL_FAILED_ORIGINAL_VERIFIER_PROFILE"),
                               profiled_program=ORIGINAL, verifier=function_key(target),
                               total_calls=stats.total_calls, primitive_calls=stats.prim_calls,
                               total_self_seconds=stats.total_tt,
                               elapsed_profiled_seconds=elapsed,
                               timing_includes_profiler_and_read_observer_overhead=True,
                               complete_function_count=len(rows),
                               complete_caller_edge_count=sum(len(row["callers"]) for row in rows),
                               complete_functions=rows, complete_original_verifier_calls=1,
                               complete_original_verifier_returned=result["complete_original_verifier_returned"],
                               actual_HIA=False, actual_Torch=False, native_qualification=False)
                profile_raw = A.encode(profile)
                need(len(profile_raw) <= 64 << 20, "complete JSON profile within original retained-file cap")
                result["complete_statistics"] = A.put(output / "complete-statistics.json", profile_raw)
                output_names.append("complete-statistics.json")
                rank = lambda field: sorted(rows, key=lambda row: (
                    -row[field], row["function"]["filename"], row["function"]["line"], row["function"]["name"]))
                result["observed_profile_summary"] = dict(
                    complete_function_count=len(rows),
                    complete_caller_edge_count=profile["complete_caller_edge_count"],
                    total_calls=stats.total_calls, primitive_calls=stats.prim_calls,
                    total_self_seconds=stats.total_tt, elapsed_profiled_seconds=elapsed,
                    top_self_time=[{key: row[key] for key in
                        ("function", "primitive_calls", "total_calls", "self_seconds", "cumulative_seconds")}
                        for row in rank("self_seconds")[:30]],
                    top_cumulative_time=[{key: row[key] for key in
                        ("function", "primitive_calls", "total_calls", "self_seconds", "cumulative_seconds")}
                        for row in rank("cumulative_seconds")[:30]],
                    cumulative_times_overlap_and_must_not_be_summed=True,
                    timing_includes_profiler_and_read_observer_overhead=True)
            if observed_custody is not None:
                observed_custody.stable()
                for path, fact in observed_custody.files.items():
                    custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
                    need(identical(custody.files[path], fact), "complete final verifier physical custody")
                result["complete_profiled_input_custody"] = observed_custody.files
            trace = A.encode(reads)
            need(len(trace) <= 64 << 20, "complete read trace within original retained-file cap")
            result["complete_original_read_trace"] = A.put(output / "complete-read-trace.json", trace)
            output_names.append("complete-read-trace.json")
            result["complete_I_O_calls"] = len(reads)
            result["whole_physical_read_bytes"] = sum(row["identity"]["bytes"] for row in reads)
            custody.stable()
            result["complete_control_input_custody"] = custody.files
            result["all_original_input_bytes_and_nine_fields_unchanged"] = True
            need(sys.getprofile() is None, "no profiler callback survives the bounded observation")
        except BaseException as error:
            result["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            code = 1
        result["complete_compiled_source_population"] = compiled
        result["status"] = ("PASS_COMPLETE_ORIGINAL_VERIFIER_PROFILE_SOURCE_ONLY" if code == 0
                            else "FAIL_COMPLETE_ORIGINAL_VERIFIER_PROFILE_PRESERVED")
        result["complete_outputs_before_terminal_records"] = sorted(output_names)
        result["elapsed_profiled_seconds"] = elapsed
        pin = A.put(output / "REPORT.json", A.encode(result))
        summary = dict(schema="heptatorch.joint-verifier-profile.summary.v1", status=result["status"],
                       report=pin, primary=result.get("primary"), retention_error=result.get("retention_error"),
                       complete_original_verifier_calls=result["complete_original_verifier_calls"],
                       complete_original_verifier_returned=result["complete_original_verifier_returned"],
                       full_original_SOURCE_report_equal=result["full_original_SOURCE_report_equal"],
                       complete_I_O_calls=result.get("complete_I_O_calls"),
                       whole_physical_read_bytes=result.get("whole_physical_read_bytes"),
                       observed_profile_summary=result.get("observed_profile_summary"),
                       actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                       native_qualification=False, full_PyTorch_qualification=False,
                       measured_speedup_claim=False)
        A.put(output / "profile-summary.json", A.encode(summary))
        print(json.dumps(dict(status=result["status"], report=pin, actual_CPython_SOURCE=True,
                              actual_HIA=False, actual_Torch=False, native_qualification=False,
                              full_PyTorch_qualification=False), sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
