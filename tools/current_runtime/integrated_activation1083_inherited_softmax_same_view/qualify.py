#!/usr/bin/env python3
"""Source-bound actual same-view diagnostics on separately admitted native candidates."""
import argparse
import gc
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMPARATOR = "2ab928a2d86725875e046728fb0c6b9313854cae3c8c74d147ce1733dffab892"
COMPARATOR_CONTRACT = "fa9b743b4eaafdc8e42cec4d67008644c3b305c5819132c99913820f62f7ca67"

def need(value, message):
    if not value:
        raise AssertionError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete predeclared input: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module
def new_counters():
    return dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                max_absolute_error=0.0, max_relative_error=0.0)

def admit(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and Path.cwd().resolve() == ROOT and "torch" not in sys.modules,
         "fresh isolated unoptimized actual CPython3.12")
    raw = (HERE / "source-contract.json").read_bytes()
    need(sha(raw) == args.expected_source_contract_sha256, "external same-view source contract pin")
    own = json.loads(raw)
    for name, digest in own["inputs"].items():
        need(sha((HERE / name).read_bytes()) == digest, "every complete premeasurement same-view input")
    registry = json.loads((HERE / "registry.json").read_bytes())
    need(args.operator in registry["candidates"], "one explicitly declared candidate and operator")
    entry = registry["candidates"][args.operator]
    candidate = ROOT / entry["directory"]
    need(sha((candidate / "source-contract.json").read_bytes()) == entry["contract_sha256"]
         and sha((candidate / "project.py").read_bytes()) == entry["project_sha256"],
         "exact predeclared independent component contract and source projector")
    admission = ROOT / entry["admission_directory"]
    need(admission.parent == HERE.parent and admission.name == "integrated_activation1052_mixed_ownership1083",
         "the exact unchanged full1092 admission on final1083; no qualification transfer")
    need(sha((admission / "source-contract.json").read_bytes()) == entry["admission_contract_sha256"],
         "the original complete mixed source contract")
    main_gate = load(admission / "qualify.py", "same_view_actual_component_admission", entry["qualifier_sha256"])
    gate = load(HERE / "gate.py", "same_view_frozen_observer_and_native_predicates", own["inputs"]["gate.py"])
    comparator_root = ROOT / "tools/current_runtime/tanhshrink_f32"
    need(sha((comparator_root / "source-contract.json").read_bytes()) == COMPARATOR_CONTRACT,
         "unmodified original complete comparator source contract")
    comparator = load(comparator_root / "qualify_main.py", "same_view_original_numeric_comparator", COMPARATOR)
    args.build = Path(entry["build"])
    args.second_build = Path(entry["second_build"])
    args.expected_first_build_sha256 = entry["first_build_sha256"]
    args.expected_second_build_sha256 = entry["second_build_sha256"]
    args.expected_qualifier_sha256 = entry["qualifier_sha256"]
    admission_args = argparse.Namespace(**vars(args))
    admission_args.expected_source_contract_sha256 = entry["admission_contract_sha256"]
    state = main_gate.admit(admission_args)
    need(state["profile"]["source_sha256"] == entry["source_sha256"]
         and state["profile"]["native_sha256"] == entry["native_sha256"]
         and state["profile"]["functions"] == entry["functions"],
         "actual complete two-cold pair belongs to the declared independent native candidate")
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = state["strict"].read(path, expected)
        digest = sha(raw)
        row = dict(bytes=len(raw), sha256=digest, mode=path.stat().st_mode & 0o777,
                   snapshot="source-inputs/" + digest + ".bin")
        need(str(path) not in state["sources"] or state["sources"][str(path)] == row,
             "no replacement of an already admitted source identity")
        target = args.output / row["snapshot"]
        if target.exists():
            need(target.read_bytes() == raw, "complete duplicate source snapshot")
        else:
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(0o400)
        state["sources"][str(path)] = row
        return raw
    bind(HERE / "source-contract.json", args.expected_source_contract_sha256)
    for name, digest in own["inputs"].items():
        bind(HERE / name, digest)
    identity = json.loads(bind(HERE / "kernel-inputs/manifest.json", own["inputs"]["kernel-inputs/manifest.json"]))
    for source in identity["sources"]:
        bind(Path(source["path"]), source["sha256"])
    bind(comparator_root / "source-contract.json", COMPARATOR_CONTRACT)
    bind(comparator_root / "qualify_main.py", COMPARATOR)
    rows = gate.cases(args.operator)
    cases_raw = gate.data(rows)
    need(sha(cases_raw) == own["generated_cases_sha256"][args.operator] and len(rows) == 12,
         "all fixed same-view layouts and immediate/refusal-first orders")
    (args.output / "same-view-cases.json").write_bytes(cases_raw)
    dump(args.output / "source-input-manifest.json", state["sources"])
    state.update(own=own, candidate_entry=entry, component_main=main_gate, gate=gate,
                 probe_cases=rows, compare=comparator.compare, check_result=comparator.check_result,
                 own_contract_sha256=args.expected_source_contract_sha256)
    state["strict"].progress(args.output, "same-view-source-and-two-cold-admission-complete", operator=args.operator, cases=12)
    return state

def finish_diagnostic(native, output, processes, family, first_case, gate_passed):
    """Keep a failed owner audit as a native failure while collecting real EOF."""
    native.phase = "terminal-owner-audit"
    audit_error = audit_traceback = None
    audit_frame = native.frames + 1
    try:
        need(native.run([(53,)])[0]["value"] == 1, "actual terminal owner audit")
    except BaseException as exc:
        audit_error = type(exc).__name__ + ": " + str(exc)
        audit_traceback = traceback.format_exc()
    # Closing transport is separate from passing the owner audit.
    # The unchanged frozen finish still checks real process exit and both EOFs.
    native.finish()
    directory = native.directory
    receipt = json.loads((directory / "native-terminal.json").read_bytes())
    row = dict(path=str(directory.relative_to(output)), family=family, first_case=first_case,
               cases=int(gate_passed and audit_error is None), pid=native.pid, frames=native.frames,
               exit_code=native.exit_code,
               stdout_EOF=receipt["stdout_EOF_observed_by_frozen_finish"],
               stderr_EOF=receipt["stderr_EOF_observed_by_frozen_finish"],
               terminal_owner_audit_passed=audit_error is None,
               terminal_owner_audit_frame=audit_frame,
               terminal_owner_audit_error=audit_error,
               terminal_owner_audit_traceback=audit_traceback)
    for name, filename in (("requests", "requests.frames.bin"), ("responses", "responses.frames.bin"),
                           ("owner_events", "owner-events.jsonl"), ("transport", "transport.json"),
                           ("terminal", "native-terminal.json")):
        row[name + "_sha256"] = sha((directory / filename).read_bytes())
    processes.append(row)
    dump(output / "native-processes.json", processes)
    native.events.clear()
    native.rows.clear()
    gc.collect()
    return row

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operator", required=True)
    parser.add_argument("--output", type=lambda x: Path(x).resolve(), required=True)
    parser.add_argument("--oracle-lock", type=lambda x: Path(x).resolve(), required=True)
    parser.add_argument("--expected-source-contract-sha256", required=True)
    args = parser.parse_args()
    state = native = None
    processes = []
    completed = []
    oracle_finished = False
    index = None
    try:
        state = admit(args)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        counters = new_counters()
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            final_root = ROOT.parent / "integrated-activation1083/attempt-v1"
            need(not (final_root / "failure.json").exists(), "unique final1083 cold has no failure")
            final_chain = json.loads((final_root / "chain.json").read_bytes())
            need(final_chain["status"] == "PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY"
                 and final_chain["source_sha256"] == state["candidate_entry"]["source_sha256"]
                 and final_chain["native_sha256"] == state["candidate_entry"]["native_sha256"],
                 "the actual final1083 cold chain matches this admitted candidate")
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            with (args.output / "reference.jsonl").open("x") as reference_stream, \
                 (args.output / "outcomes.jsonl").open("x") as actual_stream:
                for index, spec in enumerate(state["probe_cases"]):
                    expected = state["gate"].observe(torch, state, spec)
                    reference_stream.write(json.dumps(dict(spec=spec, expected=expected), sort_keys=True, allow_nan=False) + "\n")
                    reference_stream.flush()
                    native = Capture(args.build / "heptatorch", args.output / ("native-%02d" % index), owners)
                    ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
                    result = None
                    error = error_trace = None
                    try:
                        result = state["gate"].execute(state, native, spec, expected, counters)
                    except BaseException as exc:
                        error = type(exc).__name__ + ": " + str(exc)
                        error_trace = traceback.format_exc()
                    failure_phase = native.phase
                    # Persist the first gate failure before any terminal audit can fail.
                    dump(args.output / ("preterminal-result-%02d.json" % index),
                         dict(index=index, operator=spec["operator"], spec=spec,
                              gate_passed=error is None, error=error, traceback=error_trace,
                              phase_at_result=failure_phase, result=result,
                              frames_before_terminal_audit=native.frames, pid=native.pid))
                    process = finish_diagnostic(native, args.output, processes,
                        "same-view-" + args.operator, index, error is None)
                    native = None
                    passed = error is None and process["terminal_owner_audit_passed"]
                    row = dict(index=index, operator=spec["operator"], geometry=spec["geometry"], order=spec["order"],
                        passed=passed, gate_passed=error is None,
                        terminal_owner_audit_passed=process["terminal_owner_audit_passed"],
                        error=error, traceback=error_trace, phase_at_result=failure_phase,
                        result=result, process=processes[-1],
                        reference_backward_refusals=[dict(role=x["role"], refused=x["refused"]) for x in expected["attempts"]])
                    actual_stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
                    actual_stream.flush()
                    completed.append(row)
                    strict.progress(args.output, "actual-same-view-diagnostic-case-complete", operator=spec["operator"],
                        completed=index + 1, passed=passed, gate_passed=error is None,
                        terminal_owner_audit_passed=process["terminal_owner_audit_passed"],
                        geometry=spec["geometry"], order=spec["order"], error=error)
            custody = strict.finish_oracle(state, args.output)
            oracle_finished = True
            need(len(completed) == len(processes) == 12, "all 12 source-bound inherited activation diagnostics")
            entry = state["candidate_entry"]
            passed = sum(row["passed"] for row in completed)
            report = dict(schema="heptatorch.inherited-same-view-mutation-reforward.actual-diagnostic.v1",
                status="DIAGNOSTIC_COMPLETED" if passed == 12 else "DIAGNOSTIC_COMPLETED_WITH_NATIVE_GATE_FAILURES",
                operator=args.operator, source_sha256=entry["source_sha256"], native_sha256=entry["native_sha256"],
                functions=entry["functions"], cases=12, passed=passed, failed=12-passed,
                first_gate_failures_saved_before_terminal_audit=True,
                terminal_owner_audit_failures=sum(not row["terminal_owner_audit_passed"] for row in completed),
                numerical_checks=counters, native_processes=processes, reference_custody=custody,
                owner_files=owners.records, source_contract_sha256=state["own_contract_sha256"],
                source_input_manifest_sha256=sha((args.output / "source-input-manifest.json").read_bytes()),
                cases_sha256=sha((args.output / "same-view-cases.json").read_bytes()),
                reference_rows_sha256=sha((args.output / "reference.jsonl").read_bytes()),
                outcomes_sha256=sha((args.output / "outcomes.jsonl").read_bytes()),
                native_processes_sha256=sha((args.output / "native-processes.json").read_bytes()),
                native_executed=True, Torch_executed=True, both_complete_cold_builds_and_source_inverse_checked=True,
                full_native_qualification_claimed=False, independent_readback_completed=False,
                prior_qualification_extended=False, full_pytorch_rewrite_complete=False)
            dump(args.output / "report.json", report)
            print(json.dumps({key:report[key] for key in ("status", "operator", "source_sha256", "native_sha256",
                "cases", "passed", "failed")}, sort_keys=True), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = []
        if state is not None and native is not None:
            try:
                finish_diagnostic(native, args.output, processes,
                    "failed-same-view-" + args.operator, index or 0, False)
            except BaseException:
                cleanup.append(traceback.format_exc())
        if state is not None and "wheel" in state and not oracle_finished:
            try:
                state["strict"].finish_oracle(state, args.output)
            except BaseException:
                cleanup.append(traceback.format_exc())
        if args.output.is_dir():
            dump(args.output / "failure.json", dict(status="FAIL", traceback=original, cleanup_errors=cleanup,
                completed_cases=len(completed), native_processes=processes, qualification_transferred=False))
        raise

if __name__ == "__main__":
    main()
