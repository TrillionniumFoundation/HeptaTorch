#!/usr/bin/env python3
"""Read every complete typed104 transport/Owner byte through the unchanged original Replay; execute no native or Torch."""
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

import ast
import stat

SUCCESS = "PASS_COMPLETE_DIRECT_IEEE2462_TRIANGLE104_PHYSICAL_READBACK"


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
    index = int(session["directory"].removeprefix("batch-"))
    need(session["directory"] == "batch-" + format(index, "04d")
         and 0 <= index < len(program.fixtures.session_plan())
         and receipt["complete_native_cases"] == len(program.fixtures.session_plan()[index])
         and before["pid"] == after["pid"] == transport["pid"]
         and before["frame"] == 1 and after["frame"] == session["frames"],
         "same actual native child covers every frame of the exact declared eight-case or two-case complete graph batch")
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
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    root = args.native.resolve(strict=True)
    output = args.output.resolve()
    need(root != output and root not in output.parents, "pure readback output is outside its immutable input")
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    need(report["status"] == "PASS_NATIVE_DIRECT_IEEE2462_TRIANGLE104_COMPLETE_LIFETIMES"
         and report["native_executed"] is True and report["actual_Torch_compared"] is True
         and report["cases"] == report["planned_cases"] == 104 and report["planned_sessions"] == 16,
         "complete successful native104/16 producer required, without transferring any earlier image result")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    need(report["build"] == report["post_execution_build"] == build
         and report["actual_predicates_before"] == report["actual_predicates_after"] == census,
         "same complete source, cold pair, native image and every actual producer predicate")
    entry = expected_entry(HERE / "native.py")
    need(report["actual_entry_predicates_before"] == report["actual_entry_predicates_after"] == entry,
         "all19 fields of every original actual native-entry predicate equal its complete frozen source")
    recipes = program.fixtures.cases()
    observations, reference = program.reader.read(args.reference, recipes)
    need(reference == report["reference"] and program.fixtures.digest(recipes) == report["population_sha256"]
         and report["coverage"] == program.fixtures.coverage(recipes),
         "entire exact fresh actual reference,104 public recipes and complete lifetime coverage")
    need(report["sources"] == build["complete_producers"], "whole source input population is unchanged")
    for relative, fact in report["sources"].items():
        need(identity(root / "producer" / relative) == identity(ROOT / relative) == fact,
             "each complete original and current producer has identical retained bytes")
    names = ["batch-" + format(index, "04d") for index in range(16)]
    need([value["directory"] for value in report["sessions"]] == names,
         "all16 original native sessions in the fixed original order")
    iterator, cursor, total, replayed = iter(observations), 0, collections.Counter(), []
    with (root / "cases.jsonl").open("rb") as stream:
        for session, indices in zip(report["sessions"], program.fixtures.session_plan(), strict=True):
            directory = root / session["directory"]
            run = program.Replay(directory, build)
            process = bind_process(directory, session, build, binary, run.transport)
            need(indices == list(range(cursor, cursor + len(indices))), "all original native rows follow the exact16-child plan")
            for _ in indices:
                line = stream.readline()
                need(line.endswith(b"\n") and line.strip(), "one complete retained native result per input")
                recorded = json.loads(line)
                need((canonical(recorded) + "\n").encode() == line, "entire canonical native result has no omitted suffix")
                result = program.execute(run, recipes[cursor], next(iterator))
                result["session"] = session["directory"]
                need(result == recorded,
                     "every original raw response, full Owner, numerical bit, layout, Version and lifetime phase replays exactly")
                total.update(result["counts"])
                cursor += 1
            proof = run.finish(session)
            proof["actual_process"] = process
            replayed.append(proof)
            print(canonical(dict(completed=cursor, planned=104,
                replayed_sessions=len(replayed), planned_sessions=16)), flush=True)
        need(stream.read() == b"", "no extra or partial native result remains unread")
    sentinel = object()
    need(next(iterator, sentinel) is sentinel and cursor == 104 and len(replayed) == 16,
         "every original numerical result and fresh actual observation has been consumed exactly")
    need(dict(sorted(total.items())) == report["counts"],
         "all original numerical, owner, rollback and old-format refusal counts match in full")
    for name in ("frames", "owner_observations", "rollback_frames"):
        need(sum(session[name] for session in replayed) == report[name],
             "complete original retained " + name + " population")
    need(admission.bind(binary, candidate) == build
         and program.predicate_census(program) == census,
         "complete current source, cold products and all actual predicate CodeTypes unchanged after full replay")
    need(program.reader.read(args.reference, recipes)[1] == reference,
         "complete original actual reference unchanged after all physical replay predicates")
    need(inventory(root) == originals, "every original file, mode-safe path, full byte hash and census unchanged")
    result = dict(schema="heptatorch.typed-triangle60011-v2.replay.v1", status=SUCCESS,
        cases=104, native_sessions=16, counts=report["counts"], build=build, reference=reference,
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
