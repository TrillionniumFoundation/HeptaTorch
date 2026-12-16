#!/usr/bin/env python3
"""Run every typed104 graph in16 actual direct-layout2461 sessions with complete original transport and Owner evidence."""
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
_path = HERE / "program.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "f113e24fd72da34b3cf44f1d92ae3e291ae92e836391a22563fe9df4ec81087f":
    raise ValueError("complete unchanged typed104 numerical and physical program")
_spec = importlib.util.spec_from_file_location("typed104_complete_actual_program", _path)
program = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), program.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("typed104 complete program changed during import")
need, admission = program.need, program.admission
canonical, identity = program.canonical, admission.reference.identity

import os
import stat

SUCCESS = "PASS_NATIVE_DIRECT_IEEE2462_TRIANGLE104_COMPLETE_LIFETIMES"


def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2461 native file")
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

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use Python -I -S -B with every assertion enabled")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    entry_census = program.predicates.assert_actual_module(sys.modules[__name__])
    recipes = program.fixtures.cases()
    observations, reference = program.reader.read(args.reference, recipes)
    need(len(recipes) == len(observations) == 104 and program.fixtures.SESSIONS == 16,
         "entire fixed104 population and16 native sessions")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = source_copies(args.output, build)
    report = dict(schema="heptatorch.typed-triangle60011-v2.native.v1", status="RUNNING",
        build=build, reference=reference, sources=sources, actual_predicates_before=census,
        actual_entry_predicates_before=entry_census,
        population_sha256=program.fixtures.digest(recipes), coverage=program.fixtures.coverage(recipes),
        planned_cases=len(recipes), planned_sessions=16, cases=0, sessions=[],
        native_executed=False, actual_Torch_compared=False,
        torch_executed_by_this_process=False, old_image_qualification_transferred=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    run, total, iterator = None, collections.Counter(), iter(observations)
    try:
        with (args.output / "cases.jsonl").open("x") as stream:
            for batch_index, indices in enumerate(program.fixtures.session_plan()):
                label = "batch-" + format(batch_index, "04d")
                directory = args.output / label
                directory.mkdir(exist_ok=False)
                run = program.Runner(binary, directory, owner_cas=True)
                before_process = actual_process(run, binary, "before")
                report["native_executed"] = True
                for row in [recipes[index] for index in indices]:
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
                     "all declared complete batch cases use the same actual admitted live child and entire ELF")
                process = dict(before=before_process, after=after_process,
                               complete_native_cases=len(indices))
                dump(directory / "actual-process.json", process)
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks,
                    owner_storage=run.cas.report(), actual_process=identity(directory / "actual-process.json")))
                run = None
                print(canonical(dict(completed=report["cases"], planned=104,
                    completed_sessions=len(report["sessions"]), planned_sessions=16)), flush=True)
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
        need(report["cases"] == 104 and len(report["sessions"]) == 16
             and total["backwards"] == 832 and total["new_typed_backwards"] == 832
             and total["original221_backwards"] == 0 and total["lifetime_phases"] == 1664
             and total["clears"] == 104 and total["gradients_published"] == 208
             and total["old_domain_refusals"] == 208 and total["original217_format_refusals"] == 104
             and total["format_and_output_view_refusals"] == 15 * 16
             and total["noncontiguous_public_view_refusals"] == 480
             and total["actual_owner_byte_corruptions"] == 102 and total["observer_corruption_phases"] == 2,
             "all96 direct-only and eight migration graphs, every real call and complete physical control population")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(session[key] for session in report["sessions"])
        need(report["rollback_frames"] == total["late_rollbacks"] + total["released_permission_refusals"]
             + total["old_domain_refusals"] + total["original217_format_refusals"]
             + total["format_and_output_view_refusals"] + total["noncontiguous_public_view_refusals"],
             "every actual failed frame has its complete declared refusal or rollback obligation")
        report.update(status=SUCCESS, counts=dict(sorted(total.items())), actual_Torch_compared=True,
            all_complete_actual_reference_values_compared=True,
            complete_physical_replay_required=True, original_owner_bytes_losslessly_retained=True,
            all_unmigrated_request_domains_preserved=True,
            direct_only_cases=96, migration_companion_cases=8, direct_only_backwards=768,
            migration_companion_backwards=64, user_public_view_success_claimed=False,
            complete_old3104_regression_required_on_same_image=True,
            actual_child_ELF_bytes_bound_before_and_after_every_session=True)
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_DIRECT_IEEE2462_TRIANGLE104",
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
