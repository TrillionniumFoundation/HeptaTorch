#!/usr/bin/env python3
"""Replay all original cases0..15 and every physical byte while reading the full3104 reference through EOF."""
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
    "main_typed2877_case12_complete_pure_admission","fe1822f7ddc25f0104a222a016866c05ce9534d5df79da24150cdeff5ee0a96b")
activation = admission.load(ROOT / "tests/typed_view_coexistence_v1/cases.py",
    "typed3104_pure_actual_explicit225_activation","56b8627446d6dc07badac602a3220dd14eacca1bbf0d256570aa769acccc33fb")
canonical, identity = program.canonical, admission.reference.identity

import ast
import stat

plan = admission.load(HERE / "plan.py", "main_typed2877_case12_complete_pure_session_plan",
    "56ef4312815030e44e6a0e369deb2fc76ca7939f2f750e792d88757b8755aa2f")
binding = admission.load(HERE / "binding.py", "typed3104_complete_pure_physical_content_binding",
    "103fd4bcb3b9986a846af2c4450fd16608aa628ce9b7e43fc89c4d8c8d19cb0c")
SUCCESS = "PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_PHYSICAL_READBACK"


def inventory(root):
    files = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "complete original evidence contains no redirected path")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = identity(path)
    need(files, "nonempty complete original evidence census")
    return files


def expected_entry(path):
    raw = path.read_bytes()
    tree = ast.parse(raw)
    code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    functions = {value.co_name:value for value in code.co_consts
                 if type(value) is program.predicates.types.CodeType}
    declared = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    need(declared == set(functions) and not any(isinstance(node, ast.ClassDef) for node in tree.body),
         "complete original native entry consists of exactly its retained full functions")
    return dict(path=path.relative_to(ROOT).as_posix(), source_sha256=admission.sha(raw),
        code_identity_schema="heptatorch.complete-code-type-value-identity.v1",
        callables={name:program.predicates.code_identity(functions[name]) for name in declared})

def bind_process(directory, session, build, binary, transport):
    path = directory / "actual-process.json"
    need(identity(path) == session["actual_process"], "entire original actual-process receipt")
    receipt = json.loads(path.read_bytes())
    before, after = receipt["before"], receipt["after"]
    need(receipt["complete_native_cases"] == 16
         and before["pid"] == after["pid"] == transport["pid"]
         and before["frame"] == 1 and after["frame"] == session["frames"],
         "same actual native child covers every frame of all16 complete public graphs")
    fields = {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
    for label, value in (("before", before), ("after", after)):
        need(value["stdin_open"] is True and value["process_alive"] is True
             and value["selected_executable"] == str(binary)
             and value["actual_proc_exe"] == build["binary"]
             and value["original_transport_executable_sha256"] == build["native_sha256"]
             and set(value["actual_proc_file_stat"]) == fields
             and value["actual_proc_file_stat"]["st_size"] == build["binary"]["bytes"]
             and stat.S_ISREG(value["actual_proc_file_stat"]["st_mode"]),
             "complete original actual mapped ELF, process state and file identity")
        for name in ("maps", "limits"):
            need(identity(directory / (label + "." + name)) == value[name],
                 "every original actual process map and limit byte")
        need(str(binary).encode() in (directory / (label + ".maps")).read_bytes(),
             "complete original process maps contain the selected actual native image")
    need(before["actual_proc_file_stat"] == after["actual_proc_file_stat"],
         "same entire executed file identity before and after all native public graph lifetimes")
    return dict(receipt=identity(path), pid=transport["pid"], entire_actual_executable=build["binary"],
                all_original_maps_and_limits_read=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--session-index", type=int, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    root = args.native.resolve(strict=True)
    output = args.output.resolve()
    need(root != output and root not in output.parents, "pure readback output is outside its immutable input")
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    selection = plan.select(program.fixtures.cases(), args.session_index)
    selected = selection["selected"]
    need(report["status"] == "PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_NATIVE"
         and report["native_executed"] is True and report["actual_Torch_compared"] is True
         and report["session_index"] == args.session_index and report["complete_session_partition"] == selection
         and report["cases"] == report["planned_cases"] == selected["selected_cases"]
         and report["planned_sessions"] == selected["selected_sessions"]
         and report["explicit_activation_frames"] == selected["selected_sessions"]
         and report["activation_record"] == list(activation.ACTIVATE)
         and report["activation_frames_in_original_numerical_counters"] is False
         and report["all3104_reference_rows_read_in_original_order_through_EOF"] is True
         and report["complete_original_3104_execution_claimed_by_this_session"] is False,
         "complete successful exact session group, without claiming the whole3104 population")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    binding.require_local(report["build"], report["post_execution_build"])
    content = binding.require_same_content(report["build"], build)
    need(report["actual_predicates_before"] == report["actual_predicates_after"] == census,
         "same complete source, cold objects, native image and every actual producer predicate")
    entry = expected_entry(HERE / "native.py")
    need(report["actual_entry_predicates_before"] == report["actual_entry_predicates_after"] == entry,
         "all19 fields of every original actual native-entry predicate equal its complete frozen source")
    recipes = program.fixtures.cases()
    observations, reference = program.reader.read(args.reference, recipes)
    need(reference == report["reference"] and program.fixtures.digest(recipes) == report["population_sha256"]
         and report["coverage"] == program.fixtures.coverage(recipes),
         "entire exact fresh actual reference,3104 public recipes and complete lifetime coverage")
    need(report["sources"] == build["complete_producers"], "whole source input population is unchanged")
    for relative, fact in report["sources"].items():
        need(identity(root / "producer" / relative) == identity(ROOT / relative) == fact,
             "each complete original and current producer has identical retained bytes")
    names = selected["session_names"]
    need([value["directory"] for value in report["sessions"]] == names,
         "all selected original native sessions in their fixed original global order")
    iterator, cursor, total, replayed = iter(plan.selected_rows(observations, recipes, args.session_index)), 0, collections.Counter(), []
    with (root / "cases.jsonl").open("rb") as stream:
        for session in report["sessions"]:
            directory = root / session["directory"]
            run = program.Replay(directory, build)
            process = bind_process(directory, session, build, binary, run.transport)
            initialization = plan.initialized_owner(run,program,session["directory"] + ":original-initialization")
            active = activation.activate(run,program,session["directory"] + ":explicit225-activation")
            active["complete_original_initialization"] = initialization
            need(active == session["explicit_activation"] and session["explicit_activation_frames"] == 1,
                 "entire actual initialization/activation responses, before/after Owner bytes and pointers replay exactly")
            for _ in range(program.fixtures.CHUNK):
                line = stream.readline()
                need(line.endswith(b"\n") and line.strip(), "one complete retained native result per input")
                recorded = json.loads(line)
                need((canonical(recorded) + "\n").encode() == line, "entire canonical native result has no omitted suffix")
                result = program.execute(run, recipes[selected["indices"][cursor]], next(iterator))
                result["session"] = session["directory"]
                need(result == recorded,
                     "every original raw response, full Owner, numerical bit, layout, Version and lifetime phase replays exactly")
                total.update(result["counts"])
                cursor += 1
            proof = run.finish(session)
            proof["actual_process"] = process
            proof["explicit_activation"] = active
            proof["explicit_activation_frames"] = 1
            replayed.append(proof)
            print(canonical(dict(session_index=args.session_index, completed=cursor,
                planned=selected["selected_cases"], replayed_sessions=len(replayed),
                planned_sessions=selected["selected_sessions"])), flush=True)
        need(stream.read() == b"", "no extra or partial native result remains unread")
    sentinel = object()
    need(next(iterator, sentinel) is sentinel and cursor == selected["selected_cases"]
         and len(replayed) == selected["selected_sessions"],
         "whole3104 original reference EOF and every selected native result consumed exactly")
    plan.require_counts(total, args.session_index, cursor, len(replayed))
    need(dict(sorted(total.items())) == report["counts"],
         "all original numerical, owner, rollback and old-format refusal counts match in full")
    for name in ("frames", "owner_observations", "rollback_frames"):
        need(sum(session[name] for session in replayed) == report[name],
             "complete original retained " + name + " population")
    post_build = admission.bind(binary, candidate)
    binding.require_local(build, post_build)
    need(program.predicate_census(program) == census,
         "complete current source, cold products and all actual predicate CodeTypes unchanged after full replay")
    need(program.reader.read(args.reference, recipes)[1] == reference,
         "complete original actual reference unchanged after all physical replay predicates")
    need(inventory(root) == originals, "every original file, mode-safe path, full byte hash and census unchanged")
    result = dict(schema="heptatorch.scoped-main-typed-triangle.case12-session.replay.v1", status=SUCCESS,
        session_index=args.session_index, complete_session_partition=selection,
        cases=selected["selected_cases"], native_sessions=selected["selected_sessions"],
        explicit_activation_frames=sum(value["explicit_activation_frames"] for value in replayed),
        activation_record=list(activation.ACTIVATE),activation_frames_in_original_numerical_counters=False,
        counts=report["counts"], build=build, post_readback_build=post_build, reference=reference,
        complete_original_native_physical_build=report["build"],
        complete_original_native_post_physical_build=report["post_execution_build"],
        complete_build_content=content, build_content_projection_scope=binding.scope(),
        all3104_reference_rows_read_in_original_order_through_EOF=True,
        complete_original_3104_execution_claimed_by_this_session=False,
        original_failed_run=49957146730, original_failure_reclassified=False,
        current_original_failed_run=49995519702, current_original_failed_job=154109114802,
        complete3104_native_qualification=False, original_complete_session0_preserved=True,
        target_case_index=12, production_functions=2877,
        production_source_sha256=admission.SOURCE["sha256"],
        historical2492_prestate_identity_claimed=False,
        source_model_fresh_single_case_is_not_native_session_prestate=True,
        actual_predicates=census, original_native_entry_predicates=entry,
        population_sha256=report["population_sha256"], coverage=report["coverage"],
        complete_owner_bytes_read=sum(value["complete_owner_bytes_read"] for value in replayed),
        frames=report["frames"], owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"], sessions=replayed,
        complete_original_files=len(originals), complete_original_bytes=sum(value["bytes"] for value in originals.values()),
        original_inventory=originals, original_report=identity(root / "report.json"),
        all_complete_original_frames_and_Owners_consumed=True,
        all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed=True,
        actual_Torch_compared=True, actual_Torch_executed_by_reader=False,
        native_executed_by_reader=False, original_evidence_modified=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    output.mkdir(parents=True, exist_ok=False)
    with (output / "report.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(canonical({key:result[key] for key in
        ("status", "cases", "native_sessions", "counts", "frames", "owner_observations", "rollback_frames",
         "complete_owner_bytes_read", "complete_original_files", "complete_original_bytes")}))


if __name__ == "__main__":
    main()
