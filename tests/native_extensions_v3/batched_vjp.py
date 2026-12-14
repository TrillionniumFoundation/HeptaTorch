#!/usr/bin/env python3
"""Execute every frozen VJP recipe in explicit bounded native sessions.

This does not replace qualify.py or prove single-session endurance. Each batch
uses the byte-pinned original one_case, controls, Run and physical Owner readers;
geometry's retained-base controls are also repeated. Run with python -I -S -B.
--resume reuses only verified completion markers. --retry-interrupted explicitly
allows a new attempt after an unfinished one; recorded failures are never retried.
--max-new-batches stops cleanly without claiming a complete PASS.
"""
import argparse
import collections
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import sys
import time
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
CUSTODY = ROOT / "validation/native-vjp1952/reference-custody.json"
CUSTODY_SHA = "edb7a2c568de41121f53e7c1db721dabd4dd489ec5e5601c3c57cf25c6c2474a"
SUITES = {
    "overlap": (2334, 1933, "d6042e9fda4c596d904cc17a72e27cfbc69c0a4a786fcc628b5d25670922e78d"),
    "geometry": (2860, 1931, "7c5d310340f25d23757dfb1621069864562dafe8dbd246bdc548a25c146a2afe"),
    "base_overlap": (2452, 1934, "acae15822906342a1b9f2bbfccebd4bc15222f1c100810c54ea469d642e0793a"),
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def read(path):
    need(path.is_file() and not path.is_symlink(), "ordinary immutable input: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda stat: (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
    need(fields(before) == fields(after), "input changed during read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def atomic_new(path, value):
    need(not path.exists(), "refuse to replace retained evidence: " + str(path))
    temporary = path.with_name(path.name + "." + str(os.getpid()) + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(encoded(value))
        stream.flush()
        os.fsync(stream.fileno())
    need(not path.exists(), "completion appeared during publication")
    os.replace(temporary, path)
    descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def load_gate(suite):
    path = ROOT / ("tests/rankn_as_strided_vjp_" + suite + "_v1/qualify.py")
    raw = read(path)
    need(sha(raw) == SUITES[suite][2], "whole frozen original qualifier required")
    gate = types.ModuleType("frozen_batched_" + suite)
    gate.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), gate.__dict__)
    return gate


def bind_source(gate, suite, build_path, build):
    raw = read(build_path.parent / "runtime.hepta")
    need(sha(raw) == build["source_sha256"], "entire actually compiled HIA runtime")
    production = ROOT / ("tools/current_runtime/rankn_as_strided_vjp_" + suite + "_v1")
    composer = gate.load(production / "compose.py", "bounded_" + suite + "_composer")
    functions = composer.functions(raw)
    additions = composer.functions(b"".join(read(production / name) for name in composer.MODULES))
    need(tuple(additions) == composer.NAMES, "all original extension functions")
    need(len(functions) == build["functions"], "whole compiled function inventory")
    for name, body in additions.items():
        need(functions.get(name) == body, (name, "exact original compiled HIA body"))
    routers = [name for name, body in functions.items()
               if body.replace(("fn " + name + "(").encode(), b"fn command(", 1) == composer.DISPATCH]
    need(len(routers) == 1, "one complete original dispatcher")
    seen, pending = set(), ["command"]
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in functions, "public command exists")
        seen.add(name)
        pending.extend(callee.decode() for callee in
                       re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', functions[name])
                       if callee.decode() in functions)
    need(routers[0] in seen, "original dispatcher reachable from public command")
    original = gate.source_binding(build_path, build) if hasattr(gate, "source_binding") else None
    return dict(runtime_sha256=sha(raw), runtime_bytes=len(raw), functions=len(functions),
                exact_new_functions=list(additions), reachable_dispatcher=routers[0],
                original_source_binding=original)


def counts(rows):
    result = dict(reference_cases=len(rows), supported_successes=0, declared_deferred_refusals=0,
                  original_rank5_geometry_successes=0, exhaustive_uint16_cases=0,
                  exhaustive_uint16_incoming_words=0)
    categories = collections.Counter()
    for row in rows:
        recipe = row["input"]
        result["supported_successes" if recipe["native_supported"] else "declared_deferred_refusals"] += 1
        result["original_rank5_geometry_successes"] += recipe["label"] == "original-hold-rank5-geometry"
        if recipe["pattern"] == "all16":
            result["exhaustive_uint16_cases"] += 1
            result["exhaustive_uint16_incoming_words"] += 65536
        if "category" in recipe:
            categories[recipe["category"]] += 1
    result["categories"] = dict(categories)
    return result


def inventory(directory, excluded=()):
    result = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "no symlink in retained evidence")
        if path.is_file() and str(path.relative_to(directory)) not in excluded:
            result[str(path.relative_to(directory))] = identity(path)
    return result


def case_record(row):
    return dict(index=row["index"], input_sha256=sha(encoded(row["input"])),
                native_supported=row["input"]["native_supported"],
                status="PASS_UNCHANGED_ORIGINAL_ONE_CASE")


def sync_artifacts(directory):
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            with path.open("rb") as stream:
                os.fsync(stream.fileno())
        elif path.is_dir():
            descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)


def verify_batch(directory, plan_sha, index, selected):
    need(not (directory / "failure.json").exists(), "recorded failure blocks reuse")
    receipt = json.loads(read(directory / "complete.json"))
    need(receipt["status"] == "PASS_BOUNDED_NATIVE_SESSION" and receipt["plan_sha256"] == plan_sha,
         "completed session belongs to exact plan")
    need(receipt["batch_index"] == index and receipt["indices"] == [row["index"] for row in selected],
         "exact unfiltered contiguous recipe range")
    need(receipt["artifacts"] == inventory(directory, ("complete.json",)), "all retained artifact bytes unchanged")
    actual = [json.loads(line) for line in read(directory / "cases.jsonl").splitlines()]
    need(actual == [case_record(row) for row in selected], "every original case returned successfully in order")
    need(receipt["counts"] == counts(selected), "exact session population")
    transport = json.loads(read(directory / "transport/transport.json"))
    plan_raw = read(directory.parents[1] / "plan.json")
    need(sha(plan_raw) == plan_sha, "complete plan remains byte-identical")
    plan = json.loads(plan_raw)
    need(transport["exit_code"] == 0 and transport["responses_before_stdin_eof"] is True
         and transport["frames"] == receipt["physical_checks"]["frames"]
         and len(transport["rows"]) == transport["frames"]
         and transport["executable_sha256"] == plan["binary"]["sha256"],
         "complete native child lifecycle and exact planned ELF")
    need(receipt["single_session_endurance_claimed"] is False, "bounded scope explicit")
    return receipt


def add_counts(destination, source):
    for key, value in source.items():
        if isinstance(value, dict):
            add_counts(destination.setdefault(key, {}), value)
        else:
            need(type(value) is int and value >= 0, "nonnegative exact check count")
            destination[key] = destination.get(key, 0) + value


def execute_batch(gate, args, directory, index, selected, all_rows, plan_sha, unchanged):
    directory.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    atomic_new(directory / "started.json", dict(plan_sha256=plan_sha, batch_index=index,
        indices=[row["index"] for row in selected], wrapper_pid=os.getpid(),
        status="STARTED_NOT_COMPLETE", single_session_endurance_claimed=False))
    run, completed = None, []
    try:
        unchanged()
        wire = gate.load(ROOT / "tests/differentiable_view_native_review/protocol.py", "bounded_wire")
        observer = gate.load(ROOT / "tests/rankn_views/observer.py", "bounded_observer")
        run = gate.Run(args.binary, directory, wire, observer)
        atomic_new(directory / "native-child.json", dict(pid=run.session.pid, plan_sha256=plan_sha))
        run.call([], "initialize")
        with (directory / "cases.jsonl").open("x") as stream:
            for row in selected:
                gate.one_case(run, row)
                completed.append(row["index"])
                stream.write(json.dumps(case_record(row), sort_keys=True) + "\n")
                stream.flush()
            os.fsync(stream.fileno())
        controls = gate.controls(run)
        if hasattr(gate, "retained_base_controls"):
            controls["retained_base"] = gate.retained_base_controls(run, all_rows)
        run.finish()
        unchanged()
        need("torch" not in sys.modules, "native wrapper and frozen gates do not import Torch")
        sync_artifacts(directory)
        receipt = dict(schema="heptatorch.native-vjp.bounded-session.v1",
            status="PASS_BOUNDED_NATIVE_SESSION", plan_sha256=plan_sha, batch_index=index,
            indices=completed, counts=counts(selected), controls=controls, physical_checks=run.counts,
            elapsed_seconds=time.monotonic() - started,
            wrapper_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            completed_children_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            original_case_and_controls_unchanged=True, complete_owner_bytes_checked_live=True,
            raw_owner_archive_replay_claimed=False, single_session_endurance_claimed=False,
            full_pytorch_rewrite_complete=False, artifacts=inventory(directory))
        atomic_new(directory / "complete.json", receipt)
        return verify_batch(directory, plan_sha, index, selected)
    except BaseException:
        atomic_new(directory / "failure.json", dict(status="FAIL_BOUNDED_SESSION_NO_AUTOMATIC_RETRY",
            plan_sha256=plan_sha, batch_index=index, completed_indices=completed,
            traceback=traceback.format_exc(), physical_checks=None if run is None else run.counts,
            single_session_endurance_claimed=False))
        if run is not None:
            try:
                run.finish()
            except BaseException:
                atomic_new(directory / "cleanup-failure.json", dict(traceback=traceback.format_exc()))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(SUITES), required=True)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--retry-interrupted", action="store_true")
    parser.add_argument("--max-new-batches", type=int)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use python -I -S -B, with assertions enabled")
    need(1 <= args.batch_size <= 256, "explicit bound from1 to256 recipes per native session")
    need(not args.retry_interrupted or args.resume, "interrupted retries require explicit resume")
    need(args.max_new_batches is None or args.max_new_batches > 0, "positive new-session budget")
    for name in ("binary", "build_report", "reference"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.resolve()
    gate = load_gate(args.suite)
    original_inventory = gate.source_inventory()
    reference, rows = gate.load_reference(args.reference)
    need(len(rows) == SUITES[args.suite][0], "entire original corpus admitted before partitioning")
    custody_raw = read(CUSTODY)
    need(sha(custody_raw) == CUSTODY_SHA, "exact committed historical custody receipt")
    custody = json.loads(custody_raw)
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
         and custody["complete_installation_verified_before_and_after"] is True,
         "historical private collection completed")
    need(reference == custody["references"][args.suite], "complete original private child report")
    observations = identity(args.reference / "observations.jsonl")
    need(observations["sha256"] == reference["observations_sha256"], "whole reference stream bound")
    build_bytes = read(args.build_report)
    build = json.loads(build_bytes)
    binary = identity(args.binary)
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["native_sha256"] == binary["sha256"]
         and build["functions"] >= SUITES[args.suite][1]
         and not build["objects_reused"] and build["all_inputs_unchanged"], "fresh exact native candidate")
    binding = bind_source(gate, args.suite, args.build_report, build)
    wrapper = identity(Path(__file__).resolve())
    reference_report = identity(args.reference / "report.json")
    recovery = args.reference / "reconstruction.json"
    recovery_identity = identity(recovery) if recovery.exists() else None
    ranges = [[start, min(start + args.batch_size, len(rows))]
              for start in range(0, len(rows), args.batch_size)]
    plan = dict(schema="heptatorch.native-vjp.batched-plan.v1", suite=args.suite,
        batch_size=args.batch_size, batch_ranges=ranges, corpus_cases=len(rows),
        expected_counts=counts(rows), binary=binary, build_report_sha256=sha(build_bytes),
        source_binding=binding, original_test_source_files=original_inventory, wrapper=wrapper,
        reference_report=reference_report, observations=observations,
        reference_recovery_record=recovery_identity, historical_custody_sha256=CUSTODY_SHA,
        predicates=["unchanged one_case", "unchanged controls every session",
                    "unchanged retained_base_controls every session when present"],
        session_boundaries_explicit=True, single_session_endurance_claimed=False,
        original_single_session_gate_required_separately=True,
        fresh_private_installation_or_collection_claimed=False, full_pytorch_rewrite_complete=False)
    plan_sha = sha(encoded(plan))

    def unchanged():
        need(gate.source_inventory() == original_inventory, "original predicates and HIA sources unchanged")
        need(identity(Path(__file__).resolve()) == wrapper, "batch wrapper unchanged")
        need(read(args.build_report) == build_bytes and identity(args.binary) == binary,
             "exact native image and cold-build report unchanged")
        need(bind_source(gate, args.suite, args.build_report, build) == binding, "compiled source unchanged")
        need(identity(args.reference / "report.json") == reference_report
             and identity(args.reference / "observations.jsonl") == observations,
             "all actual reference bytes unchanged")
        need(read(CUSTODY) == custody_raw, "historical custody evidence unchanged")
        if recovery_identity is not None:
            need(identity(recovery) == recovery_identity, "historical recovery provenance unchanged")

    if args.resume:
        need(args.output.is_dir(), "resume requires an existing evidence directory")
    else:
        args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "session.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        plan_path = args.output / "plan.json"
        if args.resume:
            need(read(plan_path) == encoded(plan), "resume requires every original plan identity unchanged")
        else:
            atomic_new(plan_path, plan)
        need(not list(args.output.rglob("failure.json")), "recorded failed attempt blocks job; no retry")
        sessions, interruptions, new_batches = [], [], 0
        for index, (start, end) in enumerate(ranges):
            selected = rows[start:end]
            batch = args.output / ("batch-%04d" % index)
            batch.mkdir(exist_ok=True)
            attempts = sorted(batch.glob("attempt-*"))
            complete = [p for p in attempts if (p / "complete.json").exists()]
            need(len(complete) <= 1, "at most one accepted completed attempt per batch")
            if complete:
                need(complete[0] == attempts[-1], "no attempt after a completed session")
                receipt = verify_batch(complete[0], plan_sha, index, selected)
                sessions.append((complete[0], receipt))
                interruptions += [str(p.relative_to(args.output)) for p in attempts[:-1]]
                continue
            if args.max_new_batches is not None and new_batches >= args.max_new_batches:
                break
            if attempts:
                need(args.retry_interrupted, "unfinished attempt retained; explicit --retry-interrupted required")
                for previous in attempts:
                    need(not (previous / "failure.json").exists(), "assertion failure cannot be retried")
                    marker = previous / "interruption.json"
                    if not marker.exists():
                        atomic_new(marker, dict(status="INCOMPLETE_ATTEMPT_RETAINED_NOT_PASSED",
                            plan_sha256=plan_sha, previous_artifacts=inventory(previous),
                            explicit_retry_requested=True))
                    interruptions.append(str(previous.relative_to(args.output)))
            attempt = batch / ("attempt-%04d" % len(attempts))
            receipt = execute_batch(gate, args, attempt, index, selected, rows, plan_sha, unchanged)
            sessions.append((attempt, receipt))
            new_batches += 1
            print(json.dumps(dict(status=receipt["status"], batch_index=index, first_case=start,
                                  case_stop_exclusive=end, total_cases=len(rows))), flush=True)
        unchanged()
        if len(sessions) != len(ranges):
            print(json.dumps(dict(status="INCOMPLETE_BOUNDED_JOB_NOT_PASS", completed_sessions=len(sessions),
                                  planned_sessions=len(ranges), plan_sha256=plan_sha)), flush=True)
            return
        controls, physical, indices, receipts = {}, {}, [], []
        for (path, receipt), (start, end) in zip(sessions, ranges):
            verify_batch(path, plan_sha, receipt["batch_index"], rows[start:end])
            indices.extend(receipt["indices"])
            add_counts(controls, receipt["controls"])
            add_counts(physical, receipt["physical_checks"])
            receipts.append(dict(path=str((path / "complete.json").relative_to(args.output)),
                                 **identity(path / "complete.json")))
        need(indices == list(range(len(rows))), "all original cases exactly once in accepted sessions")
        report = dict(schema="heptatorch.native-vjp.batched-result.v1",
            status="PASS_COMPLETE_CORPUS_ACROSS_BOUNDED_NATIVE_SESSIONS", suite=args.suite,
            plan_sha256=plan_sha, counts=counts(rows), controls_aggregated=controls, physical_checks=physical,
            sessions=len(sessions), controls_executed_per_session=True, session_receipts=receipts,
            retained_incomplete_attempts=interruptions, binary_sha256=binary["sha256"],
            source_sha256=build["source_sha256"], reference_observations_sha256=observations["sha256"],
            original_qualifier_sha256=SUITES[args.suite][2], wrapper_sha256=wrapper["sha256"],
            complete_owner_bytes_checked_live=True, original_predicates_unchanged=True,
            raw_owner_archive_replay_claimed=False, single_session_endurance_claimed=False,
            original_single_session_gate_required_separately=True, native_executed=True,
            torch_imported=False, fresh_private_installation_or_collection_claimed=False,
            original_ad_fill_cases_36_39_closed=False, full_pytorch_rewrite_complete=False)
        report_path = args.output / "report.json"
        if report_path.exists():
            need(read(report_path) == encoded(report), "existing complete result exactly reproduced")
        else:
            atomic_new(report_path, report)
        print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
