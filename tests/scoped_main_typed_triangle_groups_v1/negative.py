#!/usr/bin/env python3
"""All eight unchanged original auxiliary lifetimes on the actual typed2877 production image."""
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
if hashlib.sha256(_raw).hexdigest() != "d39999b9082974f1f940419ed44bf2aef8f23f5a38648f627f011ea18b608807":
    raise ValueError("whole current typed3104 native producer")
_spec = importlib.util.spec_from_file_location("typed3104_complete_auxiliary_native", _path)
core_native = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), core_native.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("complete typed3104 native producer changed during import")
program = core_native.program
admission, need = core_native.admission, program.need
binding = admission.load(HERE / "binding.py","typed3104_auxiliary_physical_content_binding",
    "49af2dea28bed88d41f0843a10642b976a9edccf2c395d75716f0a493e926184")
identity, canonical = core_native.identity, core_native.canonical
s, native, storage = program.s, program.original, program.original_replay.cas
domain_program = admission.load(ROOT / "tests/typed_triangle_scoped_complete2487_v1/domain_program.py", "typed_current_domain_complete_program",
    "8fcfbf5fb088636655f8206e5bec9b4477c2ca699a7df5d1b6117d8dc1a6ee6a")
domain_reader = admission.load(ROOT / "tests/typed_triangle_scoped_complete2487_v1/domain_reference_rows.py", "typed_current_domain_complete_reference_reader",
    "d1f29fdff79325904c3222c7a0891c2b040f1a9205f98fcd32bd12f8c7b8c359")
domain_model = admission.load(ROOT / "tests/typed_triangle_scoped_complete2487_v1/domain_model.py", "typed_current_domain_complete_reference_model",
    "70ba3c7aa76c1a9bcd67bf2d909718353d02e04c932314452b0c965b5b630bca")
domain_fixtures = domain_program.fixtures

NATIVE_SUCCESS = "PASS_NATIVE_TYPED2877_NONCONTIGUOUS8_VALUES_AND_REFUSALS"
REPLAY_SUCCESS = "PASS_COMPLETE_TYPED2877_NONCONTIGUOUS8_PHYSICAL_READBACK"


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
    path = ROOT / "tests/typed_triangle_scoped_complete2487_v1/observer.py"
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


def domain_memory():
    observer = domain_program.observer
    need(domain_fixtures.population() == population(),
         "all four complete original raw16 input recipes remain byte-for-byte equivalent")
    proof = dict(source=identity(ROOT / "tests/typed_triangle_scoped_complete2487_v1/domain_observer.py"),
        complete_original_source=identity(ROOT / "tests/typed_triangle_scoped_complete2487_v1/observer.py"),
        actual_CodeType=program.predicates.code_identity(observer.Memory.validate_descriptor.__code__),
        complete_actual_module=program.predicates.assert_actual_module(observer),
        exact_declared_input_or_actual_gradient_geometry=True,
        complete_dense_bijection_and_all84_words_checked=True,
        all_original_Owner_predicates_outside_explicit_layout_boundary_retained=True,
        original_contiguous_numeric_decoder_modified=False)
    return observer.Memory, proof


def execute(run, row, memory_type, observed):
    need(observed["id"] == row["id"] and observed["recipe"] == row
         and observed["outcome"]["status"] == "success",
         "one complete independent actual original/companion trajectory is required")
    state, counts = domain_program.new_state(), collections.Counter()
    commands = [s.create(row["root"]), (202, 1, 1, s.wire.reference(1), 0, 0, 0, 0),
                s.create(row["seed"])]
    domain_program.late(run, state, commands, row["id"] + ":input-allocation", counts)
    replies = run.call(commands, row["id"] + ":create-valid-noncontiguous-leaf")
    root, seed = replies[0]["value"], replies[2]["value"]
    need(root and seed and root != seed and replies[1]["value"] == root
         and all(not value["payload"] for value in replies),
         "the exact original create/202/seed inputs make a real noncontiguous requires-grad leaf")
    geometry = {key:observed["input_before"][key] for key in domain_fixtures.GEOMETRY_FIELDS}
    need(all(geometry[key] == row["root"][key] for key in ("dtype","shape","strides","offset","width"))
         and geometry["numel"] == 6 and geometry["storage_bytes"] == 12,
         "the entire declared original/companion layout is independently observed")
    state["records"] = dict(root=dict(kind="leaf",token=root,domain_geometry=geometry),
                            seed0=dict(kind="seed",token=seed))
    state["public"] = dict(root=root,seed0=seed)
    state["expected_gradients"] = {}
    initial = capture(run,state,memory_type,row["id"]+":initial-complete-owner")
    for name,recipe in (("root",row["root"]),("seed0",row["seed"])):
        need(all(initial["seen"][name][key] == recipe[key]
                 for key in ("dtype","shape","strides","offset","width","physical_hex"))
             and initial["seen"][name]["version"] == 0,
             "all real initial raw16 bits, strides and Version match the entire input recipe")
    phases, controls = [], []

    def observe(label):
        phases.append(domain_program.phase(run,row,state,observed,label,counts))

    requests = domain_fixtures.commands(root,seed)
    need(requests == [
        (60011,2,1,root,0,0,0,0),(60011,2,2,root,0,0,0,0),
        (217,3,1,root,seed,1,0,0),(221,3,1,root,seed,1,0,0),
        (221,1,1,root,seed,1,0,0),(60011,1,1,root,0,0,0,0)],
        "all six complete original command inputs are retained in their original order")
    observe("inputs")
    for index,name in enumerate(("tril","triu")):
        need(requests[index] == (60011,2,index+1,root,0,0,0,0),
             "the supported actual call is precisely the retained original command")
        domain_program.create_triangle(run,row,state,dict(name=name,action=index+1,diagonal=0),"root",counts)
        observe("tril-forward" if index == 0 else "constructed")
    for index,command in enumerate(requests[2:],start=2):
        controls.append(refuse(run,state,memory_type,[command],row["id"]+":unsupported-"+str(index)))
        counts["unsupported_domain_refusals"] += 1
    for index in (0,1):
        domain_program.backward(run,row,state,observed,index,counts)
        observe("backward-"+str(index))
    domain_program.clear(run,row,state,counts)
    observe("cleared-root")
    for index in (4,5):
        domain_program.backward(run,row,state,observed,index,counts)
        observe("backward-"+str(index))
    domain_program.release(run,row,state,"old_gradient",counts)
    observe("old-gradient-release")
    domain_program.release(run,row,state,"root",counts)
    observe("root-public-release")
    domain_program.backward(run,row,state,observed,6,counts)
    observe("backward-6")
    domain_program.release(run,row,state,"tril",counts)
    observe("tril-public-release")
    domain_program.backward(run,row,state,observed,7,counts)
    observe("backward-7")
    order = ("new","graph") if row["lifetime"] == "gradient_first" else ("graph","new")
    for action in order:
        if action == "new":
            domain_program.release(run,row,state,"new_gradient",counts)
            observe("new-gradient-release")
        else:
            domain_program.release(run,row,state,"triu",counts)
            observe("triu-public-release")
    domain_program.release(run,row,state,"seed0",counts)
    observe("seed-release")
    final = capture(run,state,memory_type,row["id"]+":complete-reclamation")
    need(not state["public"] and not final["seen"] and not domain_program.observer.owned_roles(state)
         and [value["label"] for value in phases] == domain_fixtures.phase_names(row),
         "every complete public/private graph, gradient, seed and backing owner is reclaimed")
    expected = dict(lifetime_phases=16,backwards=6,new_typed_backwards=6,original221_backwards=0,
        private_leaf_backwards=2,private_intermediate_backwards=1,clears=1,gradients_published=2,
        triangles_created=2,private_identity_bridges_created=2,public_releases=6,
        released_permission_refusals=6,tensors_retired=8,late_rollbacks=16,
        unsupported_domain_refusals=4,
        actual_owner_byte_corruptions=102 if row["index"] == 0 else 0,
        observer_corruption_phases=2 if row["index"] == 0 else 0)
    need(all(counts[key] == value for key,value in expected.items()),
         ("complete original/companion numerical, lifetime and atomic refusal census",dict(counts),expected))
    return dict(id=row["id"],index=row["index"],category=row["category"],recipe=row,status="PASS",
        complete_original_command_inputs=[list(command) for command in requests],
        controls=controls,phases=phases,counts={key:counts[key] for key in sorted(set(counts)|set(expected))},
        final_physical_audit=final["audit"],supported_forward_requests=2,unsupported_domain_refusals=4,
        actual_reference_row_sha256=domain_program.digest(observed),
        all_raw16_forward_VJP_physical_bytes_strides_and_Versions_compared=True,
        all84_words_and_eight_tables_checked=True,all_public_and_private_owners_reclaimed=True,
        original_input_allocation_and_release_late_controls_preserved=True,
        original_root202_and_seed147_stale_permissions_preserved=True,
        original24_refusal_expectation_reserved_for_the_unchanged_historical2440_route=True,
        complete_physical_replay_required=True)


def entry_census(current_module=None):
    current_module = sys.modules[__name__] if current_module is None else current_module
    need(current_module.execute is execute and current_module.__file__ == __file__,
         "actual complete auxiliary entry module and its own source globals")
    return dict(program=program.predicate_census(program),
                domain_program=domain_program.predicate_census(domain_program),
                domain_reference_reader=program.predicates.assert_actual_module(domain_reader),
                domain_reference_model=program.predicates.assert_actual_module(domain_model),
                domain_reference_IEEE=program.predicates.assert_actual_module(domain_model.IEEE),
                core_native=program.predicates.assert_actual_module(core_native),
                negative=program.predicates.assert_actual_module(current_module),
                typed2877_native_admission=program.predicates.assert_actual_module(admission),
                typed2877_full_physical_binding=program.predicates.assert_actual_module(binding),
                typed2877_complete_current_binding=admission.binding_census(program.predicates))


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
    for name in ("binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build, census = admission.bind(binary, candidate), entry_census()
    memory_type, derivation = domain_memory()
    rows, output = domain_fixtures.cases(), args.output.resolve()
    observations, reference = domain_reader.read(args.reference, rows)
    need(len(rows) == len(observations) == 8 and domain_fixtures.population() == population(),
         "all four unchanged original inputs and all four separately counted nonuniform companions")
    coverage = domain_fixtures.coverage(rows)
    root, originals, expected = None, None, None
    if args.mode == "replay":
        need(args.native is not None, "complete original current-domain evidence required")
        root = args.native.resolve(strict=True)
        need(root != output and root not in output.parents, "pure current-domain output outside immutable original")
        originals = inventory(root)
        expected = json.loads((root / "report.json").read_bytes())
        binding.require_local(expected["build"],expected["post_execution_build"])
        binding.require_same_content(expected["build"],build)
        need(expected["status"] == NATIVE_SUCCESS and expected["cases"] == 8
             and expected["native_executed"] is True and expected["population"] == rows
             and binding.content_build(expected["build"]) == binding.content_build(build)
             and expected["reference"] == reference
             and expected["coverage"] == coverage and expected["actual_Torch_compared"] is True
             and expected["actual_predicates_before"] == expected["actual_predicates_after"] == census
             and expected["complete_current_domain_observer"] == derivation,
             "entire actual current-domain run, source, observed reference and actual predicates")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.groups-auxiliary-domain.v1", status="RUNNING",
        mode=args.mode, build=build, population=rows, coverage=coverage, reference=reference,
        complete_build_content=binding.content_build(build),build_content_projection_scope=binding.scope(),
        complete_original_native_physical_build=None if expected is None else expected["build"],
        complete_original_native_post_physical_build=None if expected is None else expected["post_execution_build"],
        explicit_activation_frames=0,unchanged_v2_domain_sessions_unactivated=True,
        actual_image_functions=2877, actual_image_source=admission.SOURCE,
        original2492_failed_run=50058940042, original2492_failed_job=154406548570,
        original2492_failure_reclassified=False, original_late_invalid_status=7,
        verified_original_empty_initialize_completed=False,
        public_qualification="HOLD", complete_3104_qualified=False,
        actual_predicates_before=census, complete_current_domain_observer=derivation,
        cases=0, sessions=[], outcomes=[],
        native_executed=False, native_executed_by_reader=False, torch_executed=False, actual_Torch_compared=False,
        current_supported_domain_is_explicit=True, historical24_refusal_qualification_transferred=False,
        old_image_qualification_transferred=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    run, total, iterator = None, collections.Counter(), iter(observations)
    try:
        if args.mode == "native":
            report["sources"] = core_native.source_copies(output, build)
        else:
            need(expected["sources"] == build["complete_producers"], "entire original current-domain producer census")
            report["sources"] = expected["sources"]
            need([row["directory"] for row in expected["sessions"]] == [row["id"] for row in rows],
                 "all eight complete current-domain sessions in fixed original/companion order")
        for index, row in enumerate(rows):
            directory = (output if args.mode == "native" else root) / row["id"]
            if args.mode == "native":
                directory.mkdir(exist_ok=False)
                run = core_native.start_runner(binary, directory, report)
                before_process = core_native.actual_process(run, binary, "before")
            else:
                run = program.Replay(directory, build)
                process_proof(directory, expected["sessions"][index], build, binary, run.transport)
            actual = next(iterator)
            outcome = execute(run, row, memory_type, actual)
            report["outcomes"].append(outcome)
            total.update(outcome["counts"])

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
                     "every complete actual supported value, lifetime, original refusal and physical control is reproduced")
                run.finish(expected["sessions"][index])
                session = expected["sessions"][index]
            need(session["rollback_frames"] == 26, "all four domain, sixteen late and six stale failures retained")
            report["sessions"].append(session)
            report["cases"] += 1
            run = None
        sentinel = object()
        need(next(iterator,sentinel) is sentinel,
             "complete actual reference stream consumed through exact EOF without skipped or surplus rows")
        need(report["cases"] == len(report["outcomes"]) == len(report["sessions"]) == 8,
             "both raw16 dtypes at rank5 and rank64 for all original and nonuniform inputs")
        report["post_execution_build"] = admission.bind(binary, candidate)
        report["actual_predicates_after"] = entry_census()
        need(report["post_execution_build"] == build and report["actual_predicates_after"] == census
             and domain_memory()[1] == derivation
             and program.predicates.code_identity(memory_type.validate_descriptor.__code__) == derivation["actual_CodeType"]
             and all(memory_type.validate_descriptor.__globals__[name] is value
                     for name,value in domain_program.observer.__dict__.items()
                     if name in memory_type.validate_descriptor.__code__.co_names),
             "complete sources, actual current decoder CodeType, globals and all original predicates stay unchanged")
        again, rebound = domain_reader.read(args.reference,rows)
        need(rebound == reference and len(again) == len(observations)
             and all(left == right for left,right in zip(observations,again,strict=True)),
             "every whole independent actual reference row and custody predicate stays unchanged after all sessions")
        for relative, fact in report["sources"].items():
            need(identity(ROOT / relative) == fact
                 and identity((output if args.mode == "native" else root) / "producer" / relative) == fact,
                 "every original and current producer byte retained unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(session[key] for session in report["sessions"])
        need(report["rollback_frames"] == 208 == total["late_rollbacks"] + total["released_permission_refusals"]
             + total["unsupported_domain_refusals"]
             and total["late_rollbacks"] == 128 and total["released_permission_refusals"] == 48
             and total["unsupported_domain_refusals"] == 32 and total["backwards"] == 48
             and total["lifetime_phases"] == 128 and total["triangles_created"] == 16
             and total["private_identity_bridges_created"] == 16 and total["tensors_retired"] == 64
             and total["actual_owner_byte_corruptions"] == 102 and total["observer_corruption_phases"] == 2,
             "all original and companion values, physical lifetimes and208 fully atomic failed frames")
        if args.mode == "replay":
            need(inventory(root) == originals, "every original current-domain evidence byte unchanged")
            report["original_files"] = originals
            need(all(report[key] == expected[key] for key in ("frames", "owner_observations", "rollback_frames")),
                 "all original actual frame and Owner populations reproduced")
        report.update(status=NATIVE_SUCCESS if args.mode == "native" else REPLAY_SUCCESS,
            counts=dict(sorted(total.items())),actual_Torch_compared=True,
            original_inputs=4,nonuniform_companion_inputs=4,
            original_supported_forward_requests=8,original_unsupported_domain_refusals=16,
            companion_supported_forward_requests=8,companion_unsupported_domain_refusals=16,
            supported_forward_requests=16,unsupported_domain_refusals=32,late_rollbacks=128,
            stale_permission_refusals=48,original_late_failures_preserved=12,
            original_stale_permissions_preserved=8,all_original_request_inputs_retained=True,
            all_owned_rows_and_complete_descriptors_reclaimed=True,
            all_actual_raw16_values_strides_and_gradient_Versions_compared=True,
            all_actual_response_bytes_retained_without_projection=True,
            complete_original_3104_main_population_unmodified=True)
    except BaseException as exc:
        report.update(status="FAIL_TYPED2877_NONCONTIGUOUS8_" + args.mode.upper(),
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
        ("status","cases","original_supported_forward_requests","original_unsupported_domain_refusals",
         "companion_supported_forward_requests","companion_unsupported_domain_refusals",
         "late_rollbacks","stale_permission_refusals","frames","owner_observations","rollback_frames")}))


if __name__ == "__main__":
    main()
