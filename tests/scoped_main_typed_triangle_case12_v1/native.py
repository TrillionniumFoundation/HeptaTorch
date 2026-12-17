#!/usr/bin/env python3
"""Execute original cases0..15 in one typed2877 native process with the complete3104 actual reference."""
import argparse
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = ROOT / "tests/typed_triangle_scoped_complete2487_v1/program.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "e3e193791540fba96bd92612e5dff66f48a1b3fedb21b5f512e363e616d92ae5":
    raise ValueError("complete unchanged typed3104 numerical and physical program")
_spec = importlib.util.spec_from_file_location("typed3104_complete_actual_program", _path)
program = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), program.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("typed3104 complete program changed during import")
need = program.need
admission = program.admission.load(HERE / "native_admission.py",
    "main_typed2877_case12_complete_admission","fe1822f7ddc25f0104a222a016866c05ce9534d5df79da24150cdeff5ee0a96b")
activation = admission.load(ROOT / "tests/typed_view_coexistence_v1/cases.py",
    "typed3104_actual_explicit225_activation","56b8627446d6dc07badac602a3220dd14eacca1bbf0d256570aa769acccc33fb")
canonical, identity = program.canonical, admission.reference.identity

import os
import stat

plan = admission.load(HERE / "plan.py", "main_typed2877_case12_complete_session_plan",
    "56ef4312815030e44e6a0e369deb2fc76ca7939f2f750e792d88757b8755aa2f")
SUCCESS = "PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_NATIVE"


def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2440 native file")
    state, count = hashlib.sha256(), 0
    with executable.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "actual process executable is an ordinary file")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and count == before.st_size,
         "entire actual process ELF identity stable throughout read")
    actual = dict(bytes=count, sha256=state.hexdigest())
    need(actual == identity(binary) and actual["sha256"] == session.binary_sha256,
         "every byte of the actual mapped executable equals the fully admitted cold image")
    maps = (Path("/proc") / str(session.pid) / "maps").read_bytes()
    limits = (Path("/proc") / str(session.pid) / "limits").read_bytes()
    need(str(binary).encode() in maps, "selected exact native file is mapped in this actual process")
    for name, raw in (("maps", maps), ("limits", limits)):
        (run.output / (label + "." + name)).write_bytes(raw)
    return dict(pid=session.pid, frame=run.calls, stdin_open=True, process_alive=True,
        selected_executable=selected, actual_proc_exe=actual,
        original_transport_executable_sha256=session.binary_sha256,
        actual_proc_file_stat={key:getattr(before,key) for key in fields},
        maps=admission.reference.byte_identity(maps), limits=admission.reference.byte_identity(limits))


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


def source_copies(output, build):
    need(set(build["complete_producers"]) == {path.relative_to(ROOT).as_posix()
            for path in admission.producer_paths()}, "entire exact producer population")
    for relative, expected in build["complete_producers"].items():
        path = ROOT / relative
        raw = path.read_bytes()
        need(admission.reference.byte_identity(raw) == expected, "complete producer source retained unchanged")
        target = output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return build["complete_producers"]

def start_runner(binary, directory, execution_state):
    run = program.Runner.__new__(program.Runner)
    try:
        program.Runner.__init__(run, binary, directory, owner_cas=True)
    except BaseException:
        session = getattr(run, "session", None)
        responses = getattr(session, "frames", 0) if session is not None else 0
        if responses > 0:
            execution_state["native_executed"] = True
            execution_state["failed_initialization_complete_transport_responses"] = responses
            execution_state["failed_initialization_call_validation_completed"] = False
        try:
            if session is not None:
                run.finish()
        except BaseException as exc:
            execution_state.setdefault("constructor_cleanup_errors", []).append(repr(exc))
        raise
    execution_state["native_executed"] = True
    execution_state["verified_original_empty_initialize_completed"] = True
    return run

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--session-index", type=int, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use Python -I -S -B with every assertion enabled")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    entry_census = program.predicates.assert_actual_module(sys.modules[__name__])
    recipes = program.fixtures.cases()
    observations, reference = program.reader.read(args.reference, recipes)
    need(len(recipes) == len(observations) == 3104 and program.fixtures.SESSIONS == 194,
         "entire fixed3104 population and194 native sessions")
    selection = plan.select(recipes, args.session_index)
    selected = selection["selected"]
    args.output.mkdir(parents=True, exist_ok=False)
    sources = source_copies(args.output, build)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.case12-session.native.v1", status="RUNNING",
        session_index=args.session_index, complete_session_partition=selection,
        whole_population_cases=3104, whole_population_sessions=194,
        complete_original_3104_execution_claimed_by_this_session=False,
        build=build, reference=reference, sources=sources, actual_predicates_before=census,
        actual_entry_predicates_before=entry_census,
        population_sha256=program.fixtures.digest(recipes), coverage=program.fixtures.coverage(recipes),
        planned_cases=selected["selected_cases"], planned_sessions=selected["selected_sessions"], cases=0, sessions=[],
        native_executed=False, actual_Torch_compared=False,
        torch_executed_by_this_process=False, old_image_qualification_transferred=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    run, total, iterator = None, collections.Counter(), iter(plan.selected_rows(observations, recipes, args.session_index))
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for start in selected["starts"]:
                label = "batch-" + format(start // program.fixtures.CHUNK, "04d")
                directory = args.output / label
                directory.mkdir(exist_ok=False)
                run = start_runner(binary, directory, report)
                before_process = actual_process(run, binary, "before")
                initialization = plan.initialized_owner(run,program,label + ":original-initialization")
                active = activation.activate(run,program,label + ":explicit225-activation")
                active["complete_original_initialization"] = initialization
                need(run.calls == 2 and active["actual_response_value"] == 225,
                     "one separate actual activation frame follows the original initialization frame")
                report["native_executed"] = True
                for row in recipes[start:start + program.fixtures.CHUNK]:
                    report["current_case"] = row["id"]
                    actual = next(iterator)
                    item = program.execute(run, row, actual)
                    item["session"] = label
                    stream.write(canonical(item) + "\n")
                    stream.flush()
                    total.update(item["counts"])
                    report["cases"] += 1
                after_process = actual_process(run, binary, "after")
                need(before_process["pid"] == after_process["pid"]
                     and before_process["actual_proc_exe"] == after_process["actual_proc_exe"] == build["binary"],
                     "all16 complete native cases use the same actual admitted live child and entire ELF")
                process = dict(before=before_process, after=after_process,
                               complete_native_cases=program.fixtures.CHUNK)
                dump(directory / "actual-process.json", process)
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks,
                    owner_storage=run.cas.report(), actual_process=identity(directory / "actual-process.json"),
                    explicit_activation=active,explicit_activation_frames=1))
                run = None
                print(canonical(dict(session_index=args.session_index, completed=report["cases"],
                    planned=selected["selected_cases"], completed_sessions=len(report["sessions"]),
                    planned_sessions=selected["selected_sessions"], original_session=label)), flush=True)
        sentinel = object()
        need(next(iterator, sentinel) is sentinel,
             "entire actual reference stream consumed with no missing row or unparsed suffix")
        report["post_execution_build"] = admission.bind(binary, candidate)
        report["actual_predicates_after"] = program.predicate_census(program)
        report["actual_entry_predicates_after"] = program.predicates.assert_actual_module(sys.modules[__name__])
        need(report["actual_entry_predicates_after"] == entry_census,
             "entire actual native entry and process-custody predicate CodeTypes unchanged")
        need(report["post_execution_build"] == build, "complete original cold/source/ELF/producer artifacts unchanged")
        need(report["actual_predicates_after"] == census,
             "all19 fields of every actual native/replay/observer/binder predicate CodeType unchanged")
        need(program.reader.read(args.reference, recipes)[1] == reference,
             "all complete original actual observations and reference predicates unchanged")
        for relative, expected in sources.items():
            need(identity(ROOT / relative) == expected
                 and identity(args.output / "producer" / relative) == expected,
                 "all complete current and retained producer bytes unchanged")
        plan.require_counts(total, args.session_index, report["cases"], len(report["sessions"]))
        need([value["directory"] for value in report["sessions"]] == selected["session_names"]
             and plan.select(recipes, args.session_index) == selection,
             "every selected original complete session retains its global name and exact input membership")
        need(sum(value["explicit_activation_frames"] for value in report["sessions"]) == selected["selected_sessions"]
             and all(value["explicit_activation"]["actual_response_value"] == 225 for value in report["sessions"]),
             "every selected original16-case session has exactly one additional actual activation")
        report["explicit_activation_frames"] = selected["selected_sessions"]
        report["activation_record"] = list(activation.ACTIVATE)
        report["activation_frames_in_original_numerical_counters"] = False
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(session[key] for session in report["sessions"])
        need(report["rollback_frames"] == total["late_rollbacks"] + total["released_permission_refusals"]
             + total["old_domain_refusals"] + total["original217_format_refusals"]
             + total["format_and_output_view_refusals"],
             "every actual failed frame has its complete declared refusal or rollback obligation")
        report.update(status=SUCCESS, counts=dict(sorted(total.items())), actual_Torch_compared=True,
            all_selected_actual_reference_values_compared=True,
            all3104_reference_rows_read_in_original_order_through_EOF=True,
            complete3104_native_qualification=False,
            original_complete_session0_preserved=True, target_case_index=12,
            production_functions=2877, production_source_sha256=admission.SOURCE["sha256"],
            historical2492_prestate_identity_claimed=False,
            source_model_fresh_single_case_is_not_native_session_prestate=True,
            original_failed_run=49957146730, original_failure_reclassified=False,
            complete_physical_replay_required=True, original_owner_bytes_losslessly_retained=True,
            original_request_versions_and_domains_preserved=True,
            actual_child_ELF_bytes_bound_before_and_after_every_session=True)
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_MAIN_TYPED2877_ORIGINAL_SESSION0_NATIVE",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        dump(args.output / "report.json", report)
    print(canonical({key: report[key] for key in
        ("status", "cases", "planned_sessions", "counts", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
