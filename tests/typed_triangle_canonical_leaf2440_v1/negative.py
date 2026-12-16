#!/usr/bin/env python3
"""Four noncontiguous direct-leaf atomic refusals, complete native ownership reclamation and physical replay."""
import argparse
import ast
import collections
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "native.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "3db3665c5c5437944ef6cb76758adae560cc187ce44af77e42fa29c1a6bedc1e":
    raise ValueError("whole current typed3104 native producer")
_spec = importlib.util.spec_from_file_location("typed3104_complete_auxiliary_native", _path)
core_native = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), core_native.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("complete typed3104 native producer changed during import")
program = core_native.program
admission, need = program.admission, program.need
identity, canonical = core_native.identity, core_native.canonical
s, native, storage = program.s, program.original, program.original_replay.cas

NATIVE_SUCCESS = "PASS_NATIVE_TYPED2440_NONCONTIGUOUS_DIRECT4_ATOMIC_REFUSALS"
REPLAY_SUCCESS = "PASS_COMPLETE_TYPED2440_NONCONTIGUOUS_DIRECT4_PHYSICAL_READBACK"


def population():
    rows = []
    for dtype in (5, 6):
        one = 0x3c00 if dtype == 5 else 0x3f80
        for rank in (5, 64):
            shape = [1] * (rank - 2) + [2, 3]
            contiguous = [6] * (rank - 2) + [3, 1]
            strides = [6] * (rank - 2) + [1, 2]
            values = struct.pack("<6H", *([one] * 6)).hex()
            root = dict(dtype=dtype, shape=shape, strides=strides, offset=0,
                        storage_elements=6, width=2, physical_hex=values)
            seed = dict(root, strides=contiguous)
            rows.append(dict(id=f"noncontiguous-dtype{dtype}-rank{rank}", root=root, seed=seed,
                             unsupported_direct_VJP=True, domain_expanded_by_this_test=False))
    return rows


def refusal_memory():
    observer = program.observer
    path = HERE / "observer.py"
    raw = path.read_bytes()
    tree = ast.parse(raw)
    definition = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Memory")
    method = next(node for node in definition.body
                  if isinstance(node, ast.FunctionDef) and node.name == "validate_descriptor")
    original = ast.get_source_segment(raw.decode(), method)
    before = 'if kind in ("leaf", "view", "bridge", "gradient"):'
    after = 'if kind in ("view", "bridge", "gradient"):'
    need(original.count(before) == 1, "one explicit noncontiguous-refusal observer domain boundary")
    current = original.replace(before, after)
    need(current.replace(after, before) == original,
         "entire original84-word numeric observer recovered with all ownership predicates unchanged")
    lines = current.splitlines()
    current = lines[0] + "\n" + "\n".join(line[4:] if line.startswith("    ") else line for line in lines[1:])
    filename = str(HERE / "negative.py") + ":whole-original-descriptor-with-noncontiguous-refusal-domain"
    namespace = dict(observer.__dict__)
    code = compile(current, filename, "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    function = namespace["validate_descriptor"]
    expected = next(value for value in code.co_consts if type(value) is program.predicates.types.CodeType)
    need(program.predicates.code_value(function.__code__) == program.predicates.code_value(expected),
         "entire actual dedicated refusal decoder CodeType")
    memory = type("NoncontiguousRefusalMemory", (observer.Memory,), {"validate_descriptor": function})
    proof = dict(source=identity(path), complete_original_function=admission.reference.byte_identity(original.encode()),
        explicit_domain_replacements=1, complete_original_inverse=True,
        complete_refusal_function=admission.reference.byte_identity(current.encode()),
        actual_CodeType=program.predicates.code_identity(function.__code__),
        all84_words_and_every_original_Owner_predicate_retained=True,
        numeric_decoder_modified=False)
    return memory, proof


def capture(run, state, memory_type, label):
    owner = run.owner(label)
    if owner["length"] == 0:
        need(owner["pointer"] == 0 and owner["live"] == 1 and owner["bytes"] == b""
             and not program.observer.owned_roles(state), "entire unmaterialized empty Owner")
        return dict(owner=owner, memory=None, seen={}, audit=dict(owned_roles=[]))
    memory = memory_type(owner["bytes"])
    seen, audit = memory.inspect_state(state)
    return dict(owner=owner, memory=memory, seen=seen, audit=audit)


def refuse(run, state, memory_type, commands, label, status=7):
    before = capture(run, state, memory_type, label + ":before")
    run.call(commands, label, status=status)
    after = capture(run, state, memory_type, label + ":after")
    need(before["owner"] == after["owner"] and before["seen"] == after["seen"]
         and before["audit"] == after["audit"],
         "failed transaction preserves actual pointer, every Owner byte, all84 words and complete reverse ownership")
    return dict(label=label, status=status, owner_bytes=before["owner"]["length"],
                owner_sha256=s.sha(before["owner"]["bytes"]),
                full_pointer_and_all_physical_bytes_unchanged=True)


def execute(run, row, memory_type):
    state = program.new_state()
    commands = [s.create(row["root"]), (202, 1, 1, s.wire.reference(1), 0, 0, 0, 0),
                s.create(row["seed"])]
    controls = [refuse(run, state, memory_type, [*commands, program.invalid()], row["id"] + ":late-create")]
    replies = run.call(commands, row["id"] + ":create-valid-noncontiguous-leaf")
    root, seed = replies[0]["value"], replies[2]["value"]
    need(root and seed and root != seed and replies[1]["value"] == root
         and all(not value["payload"] for value in replies), "real valid noncontiguous requires-grad leaf and guarded seed")
    state["records"] = dict(root=dict(kind="leaf", token=root), seed=dict(kind="seed", token=seed))
    state["public"] = dict(root=root, seed=seed)
    initial = capture(run, state, memory_type, row["id"] + ":constructed")
    for name in ("root", "seed"):
        need(all(initial["seen"][name][key] == row[name][key]
                 for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex"))
             and initial["seen"][name]["version"] == 0, "all actual source bytes, Version and declared geometry")
    unsupported = [
        (60011, 2, 1, root, 0, 0, 0, 0), (60011, 2, 2, root, 0, 0, 0, 0),
        (217, 3, 1, root, seed, 1, 0, 0), (221, 3, 1, root, seed, 1, 0, 0),
        (221, 1, 1, root, seed, 1, 0, 0), (60011, 1, 1, root, 0, 0, 0, 0)]
    for index, command in enumerate(unsupported):
        controls.append(refuse(run, state, memory_type, [command], row["id"] + ":unsupported-" + str(index)))
    release_proofs = []
    for name, opcode, action, query in (("root", 202, 4, 2), ("seed", 147, 5, 2)):
        token = state["public"][name]
        command = (opcode, 1, action, token, 0, 0, 0, 0)
        controls.append(refuse(run, state, memory_type, [command, program.invalid()], row["id"] + ":late-release-" + name))
        before = capture(run, state, memory_type, row["id"] + ":before-release-" + name)
        program.ack(run.call([command], row["id"] + ":release-" + name))
        del state["public"][name]
        after = capture(run, state, memory_type, row["id"] + ":after-release-" + name)
        need(set(before["seen"]) - set(after["seen"]) == {name}, "exactly the released independent Tensor retires")
        for other in after["seen"]:
            need(after["seen"][other] == before["seen"][other], "all surviving descriptor, geometry, data and Version bytes unchanged")
        value = before["seen"][name]
        memory = after["memory"]
        for kind, handle in ((1, token), (2, value["storage"]), (3, value["version_handle"]),
                             (6, value["geometry_hold"]), (2, value["witness"]["geometry_hold"][2])):
            need(program.observer.raw_slot(memory, kind, handle)[1] == 0, "all last physical Tensor/data/Version/geometry owners reclaimed")
        controls.append(refuse(run, state, memory_type, [(opcode, 1, query, token, 0, 0, 0, 0)],
                               row["id"] + ":released-" + name, status=1))
        release_proofs.append(dict(role=name, retired_descriptor=value["node"], all_last_owners_reclaimed=True))
    final = capture(run, state, memory_type, row["id"] + ":complete-reclamation")
    need(not final["seen"] and len(controls) == 11, "all six domain refusals, three late failures and two stale permissions")
    return dict(id=row["id"], recipe=row, controls=controls, releases=release_proofs,
                final_physical_audit=final["audit"], unsupported_domain_refusals=6,
                native_noncontiguous_VJP_implemented=False, all84_words_and_eight_tables_checked=True)


def entry_census():
    return dict(program=program.predicate_census(program),
                core_native=program.predicates.assert_actual_module(core_native),
                negative=program.predicates.assert_actual_module(sys.modules[__name__]))


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no redirected original refusal evidence")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result


def process_proof(directory, session, build, binary, transport):
    path = directory / "actual-process.json"
    need(identity(path) == session["actual_process"], "entire actual refusal-process receipt")
    value = json.loads(path.read_bytes())
    need(value["complete_native_cases"] == 1
         and value["before"]["pid"] == value["after"]["pid"] == transport["pid"]
         and value["before"]["frame"] == 1 and value["after"]["frame"] == session["frames"],
         "same real child for the complete unsupported-domain lifetime")
    fields = {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
    for label in ("before", "after"):
        receipt = value[label]
        need(receipt["actual_proc_exe"] == build["binary"]
             and receipt["selected_executable"] == str(binary)
             and receipt["original_transport_executable_sha256"] == build["native_sha256"]
             and receipt["process_alive"] is True and receipt["stdin_open"] is True
             and set(receipt["actual_proc_file_stat"]) == fields
             and receipt["actual_proc_file_stat"]["st_size"] == build["binary"]["bytes"]
             and core_native.stat.S_ISREG(receipt["actual_proc_file_stat"]["st_mode"]),
             "whole actual native ELF and complete immutable mapped-file stat")
        for name in ("maps", "limits"):
            need(identity(directory / (label + "." + name)) == receipt[name], "all original actual process observation bytes")
        need(str(binary).encode() in (directory / (label + ".maps")).read_bytes(),
             "actual selected mapped image retained before and after all refusal frames")
    need(value["before"]["actual_proc_file_stat"] == value["after"]["actual_proc_file_stat"],
         "same complete executed native file throughout the refusal lifetime")
    return identity(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("binary", "candidate", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build, census = admission.bind(binary, candidate), entry_census()
    memory_type, derivation = refusal_memory()
    rows, output = population(), args.output.resolve()
    root, originals, expected = None, None, None
    if args.mode == "replay":
        need(args.native is not None, "complete original refusal evidence required")
        root = args.native.resolve(strict=True)
        need(root != output and root not in output.parents, "pure refusal output outside immutable original")
        originals = inventory(root)
        expected = json.loads((root / "report.json").read_bytes())
        need(expected["status"] == NATIVE_SUCCESS and expected["cases"] == 4
             and expected["native_executed"] is True and expected["population"] == rows
             and expected["build"] == build
             and expected["actual_predicates_before"] == expected["actual_predicates_after"] == census
             and expected["complete_refusal_observer_derivation"] == derivation,
             "entire successful original refusal run, source and actual predicates")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.typed-triangle60011-v2.noncontiguous-refusal.v1", status="RUNNING",
        mode=args.mode, build=build, population=rows, actual_predicates_before=census,
        complete_refusal_observer_derivation=derivation, cases=0, sessions=[], outcomes=[],
        native_executed=False, native_executed_by_reader=False, torch_executed=False,
        noncontiguous_direct_VJP_supported=False, unsupported_domain_implementation_still_open=True,
        full_pytorch_rewrite_complete=False)
    run = None
    try:
        if args.mode == "native":
            report["sources"] = core_native.source_copies(output, build)
        else:
            need(expected["sources"] == build["complete_producers"], "entire original refusal producer census")
            report["sources"] = expected["sources"]
            need([row["directory"] for row in expected["sessions"]] == [row["id"] for row in rows],
                 "all original four complete sessions in fixed order")
        for index, row in enumerate(rows):
            directory = (output if args.mode == "native" else root) / row["id"]
            if args.mode == "native":
                directory.mkdir(exist_ok=False)
                run = program.Runner(binary, directory, owner_cas=True)
                before_process = core_native.actual_process(run, binary, "before")
                report["native_executed"] = True
            else:
                run = program.Replay(directory, build)
                process_proof(directory, expected["sessions"][index], build, binary, run.transport)
            outcome = execute(run, row, memory_type)
            report["outcomes"].append(outcome)

            if args.mode == "native":
                after_process = core_native.actual_process(run, binary, "after")
                need(before_process["pid"] == after_process["pid"]
                     and before_process["actual_proc_exe"] == after_process["actual_proc_exe"] == build["binary"],
                     "same actual selected native image throughout complete refusal lifetime")
                core_native.dump(directory / "actual-process.json", dict(
                    before=before_process, after=after_process, complete_native_cases=1))
                run.finish()
                session = dict(directory=row["id"], frames=run.calls, owner_observations=run.owners,
                    rollback_frames=run.rollbacks, owner_storage=run.cas.report(),
                    actual_process=identity(directory / "actual-process.json"))
            else:
                need(outcome == expected["outcomes"][index],
                     "every original unsupported-domain observation and all physical controls reproduced")
                run.finish(expected["sessions"][index])
                session = expected["sessions"][index]
            need(session["rollback_frames"] == 11, "all six domain, three late and two stale failures retained")
            report["sessions"].append(session)
            report["cases"] += 1
            run = None
        need(report["cases"] == len(report["outcomes"]) == len(report["sessions"]) == 4,
             "both raw16 dtypes at rank5 and rank64")
        report["post_execution_build"] = admission.bind(binary, candidate)
        report["actual_predicates_after"] = entry_census()
        need(report["post_execution_build"] == build and report["actual_predicates_after"] == census
             and refusal_memory()[1] == derivation
             and program.predicates.code_identity(memory_type.validate_descriptor.__code__) == derivation["actual_CodeType"]
             and all(memory_type.validate_descriptor.__globals__[name] is value
                     for name,value in program.observer.__dict__.items()
                     if name in memory_type.validate_descriptor.__code__.co_names),
             "complete source, real dedicated decoder CodeType, all globals and original predicates unchanged")
        for relative, fact in report["sources"].items():
            need(identity(ROOT / relative) == fact
                 and identity((output if args.mode == "native" else root) / "producer" / relative) == fact,
                 "every original and current producer byte retained unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(session[key] for session in report["sessions"])
        need(report["rollback_frames"] == 44, "all44 real failed atomic frames")
        if args.mode == "replay":
            need(inventory(root) == originals, "every original refusal evidence byte unchanged")
            report["original_files"] = originals
            need(all(report[key] == expected[key] for key in ("frames", "owner_observations", "rollback_frames")),
                 "all original actual frame and Owner populations reproduced")
        report.update(status=NATIVE_SUCCESS if args.mode == "native" else REPLAY_SUCCESS,
            unsupported_domain_refusals=24, late_rollbacks=12, stale_permission_refusals=8,
            all_original_request_domains_retained=True,
            all_owned_rows_and_complete_descriptors_reclaimed=True)
    except BaseException as exc:
        report.update(status="FAIL_TYPED2440_NONCONTIGUOUS_DIRECT4_" + args.mode.upper(),
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None and args.mode == "native":
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        core_native.dump(output / "report.json", report)
    print(canonical({key:report[key] for key in
        ("status", "cases", "unsupported_domain_refusals", "late_rollbacks",
         "stale_permission_refusals", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
