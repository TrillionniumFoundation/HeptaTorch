#!/usr/bin/env python3
"""Twelve real20/128MiB sessions: complete typed lifetimes,96 late allocation rollbacks and pure physical replay."""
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

LOW, HIGH = 20 << 20, 128 << 20
NATIVE_SUCCESS = "PASS_NATIVE_TYPED2877_RESOURCE12_COMPLETE_LIFETIMES"
REPLAY_SUCCESS = "PASS_COMPLETE_TYPED2877_RESOURCE12_PHYSICAL_READBACK"

def verify_limit(raw, limit):
    line = next(line for line in raw.decode().splitlines() if line.startswith("Max address space"))
    s.need(line.split()[-3:-1] == [str(limit)] * 2, "actual child soft and hard address-space limits")


class LimitedRunner(native.Runner):
    def __init__(self, binary, output, limit):
        self.output = output
        self.session = s.wire.Session(binary, directory=output / "transport", address_limit=limit)
        self.witnesses = (output / "owner-witnesses.jsonl").open("x")
        self.frames = (output / "frames.jsonl").open("x")
        self.calls = self.rollbacks = self.owners = 0
        self.cas = storage.Writer(output / "owner-cas")
        path = ROOT / "tests/rankn_views/owner_cas.py"
        self.cas_source = native.reader.identity(path)
        self.call([], "initialize")
        limits = Path(f"/proc/{self.session.pid}/limits").read_bytes()
        (output / "child-limits.txt").write_bytes(limits)
        verify_limit(limits, limit)
        (output / "child-status-start.txt").write_bytes(Path(f"/proc/{self.session.pid}/status").read_bytes())



def resource_population():
    all_rows = program.fixtures.cases()
    selected = [row for row in all_rows if row["category"] == "rank" and row["rank"] == 64
                and row["kind"] in ("leaf", "legacy218", "mixed")
                and row["triangles"][0]["action"] == 1 and row["triangles"][0]["diagonal"] == "0"]
    need(len(selected) == 6 and {row["dtype"] for row in selected} == {5, 6},
         "six complete original raw16 direct, original218 and nested217/221 recipes")
    return [dict(id="resource-" + str(limit >> 20) + "-" + row["id"],
                 address_limit=limit, recipe_index=row["index"], recipe_sha256=program.fixtures.digest(row))
            for limit in (LOW, HIGH) for row in selected]


def giant_operand():
    # The complete original4096-square F64 noAD resource geometry is a one-word broadcast.
    # Its128MiB output alone exceeds either actual process budget once the image is mapped.
    return dict(dtype=4, shape=[1] * 62 + [4096, 4096], strides=[0] * 64, offset=0,
                storage_elements=1, width=8, physical_hex="000000000000f03f")


def resource_backward(run, row, state, observed, index, counts):
    target = program.fixtures.target_name(row, index)
    backward = (row["backward_opcodes"][index], row["backward_versions"][index], 1,
                state["public"][target], state["public"]["seed" + str(row["seed_indices"][index])], 1, 0, 0)
    commands = [backward, s.create(giant_operand()),
                (60010, 1, 1, s.wire.reference(2), (1 << 63) - 1, 0, 0, 0)]
    label = row["id"] + ":resource-prefix-" + str(index)
    before = program.capture(run, state, label + ":before")
    run.call(commands, label, status=3)
    after = program.capture(run, state, label + ":after")
    program.unchanged(before, after, "whole actual resource failure preserves every pointer, Owner byte, gradient and Version")
    program.backward(run, row, state, observed, index, counts)
    run.resource_controls.append(dict(index=index, target=target,
        original_backward_opcode=row["backward_opcodes"][index],
        original_backward_version=row["backward_versions"][index],
        expected_allocation_status=3, failed_frame_published_no_response=True,
        complete_before_owner=dict(bytes=before["owner"]["length"], sha256=s.sha(before["owner"]["bytes"])),
        every_owned_byte_and_binding_unchanged=True,
        same_process_original_backward_recovered=True,
        actual_failure_mmap_program_counter_claimed=False))


def execution_derivation():
    path = Path(program.__file__).resolve(strict=True)
    raw = path.read_bytes()
    tree = ast.parse(raw)
    definition = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "execute")
    original = ast.get_source_segment(raw.decode(), definition)
    before = "backward(run, row, state, observed,"
    after = "resource_backward(run, row, state, observed,"
    need(original.count(before) == 4, "all four complete original backward call sites")
    current = original.replace("def execute(", "def execute_resource(", 1).replace(before, after)
    inverse = current.replace(after, before).replace("def execute_resource(", "def execute(", 1)
    need(inverse == original, "entire original numerical execute function recovered with no predicate change")
    namespace = dict(program.__dict__)
    namespace["resource_backward"] = resource_backward
    filename = str(HERE / "resources.py") + ":whole-original-execute-with-resource-prefix"
    code = compile(current, filename, "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    actual = namespace["execute_resource"]
    expected = next(value for value in code.co_consts
                    if type(value) is program.predicates.types.CodeType)
    need(program.predicates.code_value(actual.__code__) == program.predicates.code_value(expected)
         and all(actual.__globals__[name] is value for name,value in program.__dict__.items()
                 if name in actual.__code__.co_names)
         and actual.__globals__["resource_backward"] is resource_backward,
         "entire actual derived execute CodeType and every original global callable/object binding")
    proof = dict(original_program=identity(path), original_function=admission.reference.byte_identity(original.encode()),
                 resource_function=admission.reference.byte_identity(current.encode()),
                 explicit_call_replacements=4, complete_original_function_inverse=True,
                 entire_actual_CodeType=program.predicates.code_identity(actual.__code__),
                 all_original_math_Owner_lifecycle_refusal_predicates_unchanged=True,
                 added_resource_transactions_only=True)
    return actual, proof


def all_reference(reference, population):
    recipes = program.fixtures.cases()
    rows, proof = program.reader.read(reference, recipes)
    selected = {row["recipe_index"] for row in population}
    observed = {index:value for index,value in enumerate(rows) if index in selected}
    need(set(observed) == selected and len(selected) == 6, "complete original fresh actual observations for all six recipes")
    return recipes, observed, proof


def entry_census():
    return dict(program=program.predicate_census(program),
                core_native=program.predicates.assert_actual_module(core_native),
                resources=program.predicates.assert_actual_module(sys.modules[__name__]))


def process_proof(directory, expected, build, binary, limit, transport):
    receipt_path = directory / "actual-process.json"
    need(identity(receipt_path) == expected["actual_process"], "entire original actual limited-child receipt")
    receipt = json.loads(receipt_path.read_bytes())
    need(receipt["before"]["pid"] == receipt["after"]["pid"] == transport["pid"]
         and receipt["before"]["frame"] == 1 and receipt["after"]["frame"] == expected["frames"]
         and receipt["complete_native_cases"] == 1 and receipt["address_limit"] == limit,
         "one actual limited child covers the entire original typed graph lifetime")
    for label in ("before", "after"):
        value = receipt[label]
        need(value["actual_proc_exe"] == build["binary"]
             and value["selected_executable"] == str(binary)
             and value["original_transport_executable_sha256"] == build["native_sha256"]
             and value["stdin_open"] is True and value["process_alive"] is True
             and set(value["actual_proc_file_stat"]) == {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
             and value["actual_proc_file_stat"]["st_size"] == build["binary"]["bytes"]
             and core_native.stat.S_ISREG(value["actual_proc_file_stat"]["st_mode"]),
             "entire actual limited-process executable and live transport identity")
        for name in ("maps", "limits"):
            need(identity(directory / (label + "." + name)) == value[name], "every original limited-process byte")
        verify_limit((directory / (label + ".limits")).read_bytes(), limit)
        need(str(binary).encode() in (directory / (label + ".maps")).read_bytes(),
             "the admitted actual image remains mapped in the limited child")
    need(receipt["before"]["actual_proc_file_stat"] == receipt["after"]["actual_proc_file_stat"],
         "entire actual mapped executable stat unchanged across the limited lifetime")
    limits = (directory / "child-limits.txt").read_bytes()
    verify_limit(limits, limit)
    need(s.sha(limits) == expected["limits_sha256"]
         and identity(directory / "child-status-start.txt") == expected["initial_status"],
         "complete original limit and initial status evidence")
    return dict(actual_process=identity(receipt_path), address_limit=limit, same_child_pid=transport["pid"],
                complete_original_limits_checked=True)


def inventory(root):
    values = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no redirected original resource evidence")
        if path.is_file():
            values[path.relative_to(root).as_posix()] = identity(path)
    return values


def start_limited(binary, directory, limit, execution_state):
    run = LimitedRunner.__new__(LimitedRunner)
    try:
        LimitedRunner.__init__(run, binary, directory, limit)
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
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("binary", "candidate", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use unoptimized host Python -I -S -B")
    binary, candidate = args.binary.resolve(strict=True), args.candidate.resolve(strict=True)
    build = admission.bind(binary, candidate)
    census = entry_census()
    execute, derivation = execution_derivation()
    population = resource_population()
    recipes, observed, reference = all_reference(args.reference, population)
    need(len(population) == 12 and sum(row["address_limit"] == LOW for row in population) == 6
         and sum(row["address_limit"] == HIGH for row in population) == 6,
         "all twelve real20/128MiB sessions and both original limits retained")
    output = args.output.resolve()
    root, original_files, expected = None, None, None
    if args.mode == "replay":
        need(args.native is not None, "all original actual limited execution bytes required")
        root = args.native.resolve(strict=True)
        need(output != root and root not in output.parents, "pure resource output outside its immutable input")
        original_files = inventory(root)
        expected = json.loads((root / "report.json").read_bytes())
        binding.require_local(expected["build"],expected["post_execution_build"])
        binding.require_same_content(expected["build"],build)
        need(expected["status"] == NATIVE_SUCCESS and expected["cases"] == 12
             and expected["native_executed"] is True
             and binding.content_build(expected["build"]) == binding.content_build(build)
             and expected["explicit_activation_frames"] == 12
             and expected["activation_record"] == list(core_native.activation.ACTIVATE)
             and expected["activation_frames_in_original_resource_counters"] is False
             and expected["population"] == population and expected["reference"] == reference
             and expected["actual_predicates_before"] == expected["actual_predicates_after"] == census
             and expected["complete_execute_derivation"] == derivation,
             "entire successful original native resource population, exact image and predicates")

    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.groups-resource.v1", status="RUNNING",
        mode=args.mode, population=population, cases=0, build=build, reference=reference,
        complete_build_content=binding.content_build(build),build_content_projection_scope=binding.scope(),
        complete_original_native_physical_build=None if expected is None else expected["build"],
        complete_original_native_post_physical_build=None if expected is None else expected["post_execution_build"],
        explicit_activation_frames=0,activation_record=list(core_native.activation.ACTIVATE),
        activation_frames_in_original_resource_counters=False,
        actual_predicates_before=census, complete_execute_derivation=derivation,
        native_executed=False, native_executed_by_reader=False, actual_Torch_executed=False,
        actual_reference_compared=True, original_evidence_modified=False,
        noncontiguous_direct_VJP_supported=False, original_resource_populations_replaced=False,
        production_functions=2877, production_source=admission.SOURCE,
        historical2492_native_qualification_transferred=False,
        source_model_RLIMIT_result_transferred=False,
        full_pytorch_rewrite_complete=False, outcomes=[], sessions=[])
    run = None
    try:
        if args.mode == "native":
            report["sources"] = core_native.source_copies(output, build)
        else:
            need(expected["sources"] == build["complete_producers"], "complete original resource source census")
            for relative, fact in expected["sources"].items():
                need(identity(root / "producer" / relative) == identity(ROOT / relative) == fact,
                     "every original producer byte unchanged")
            report["sources"] = expected["sources"]
            need([value["directory"] for value in expected["sessions"]] == [row["id"] for row in population],
                 "all original limited-child sessions in fixed order")
        for index, item in enumerate(population):
            row = recipes[item["recipe_index"]]
            need(program.fixtures.digest(row) == item["recipe_sha256"], "complete original resource recipe bytes")
            directory = (output if args.mode == "native" else root) / item["id"]
            if args.mode == "native":
                directory.mkdir(exist_ok=False)
                run = start_limited(binary, directory, item["address_limit"], report)
                before_process = core_native.actual_process(run, binary, "before")
                verify_limit((directory / "before.limits").read_bytes(), item["address_limit"])
                report["native_executed"] = True
            else:
                run = program.Replay(directory, build)
                process = process_proof(directory, expected["sessions"][index], build,
                                        binary, item["address_limit"], run.transport)
            initialization = core_native.plan.initialized_owner(run,program,item["id"] + ":original-initialization")
            active = core_native.activation.activate(run,program,item["id"] + ":explicit225-activation")
            active["complete_original_initialization"] = initialization
            need(run.calls == 2 and active["actual_response_value"] == 225,
                 "separate activation is fully committed before the unchanged original resource case")
            if args.mode == "replay":
                need(active == expected["sessions"][index]["explicit_activation"]
                     and expected["sessions"][index]["explicit_activation_frames"] == 1,
                     "entire original resource activation response and both actual Owner observations replay")
            report["explicit_activation_frames"] += 1
            run.resource_controls = []
            value = execute(run, row, observed[item["recipe_index"]])
            need(len(run.resource_controls) == 8
                 and [control["index"] for control in run.resource_controls] == list(range(8)),
                 "all eight complete first-binding, accumulation, compatibility, clear/rebind and private-graph resource controls")
            outcome = dict(id=item["id"], address_limit=item["address_limit"], complete_native_case=value,
                           resource_prefixes=run.resource_controls,
                           allocation_failures=8, same_process_original_backward_recoveries=8)
            report["outcomes"].append(outcome)

            if args.mode == "native":
                after_process = core_native.actual_process(run, binary, "after")
                verify_limit((directory / "after.limits").read_bytes(), item["address_limit"])
                need(before_process["pid"] == after_process["pid"]
                     and before_process["actual_proc_exe"] == after_process["actual_proc_exe"] == build["binary"],
                     "all eight failed and successful backwards remain in the same actual limited child")
                core_native.dump(directory / "actual-process.json", dict(
                    before=before_process, after=after_process, complete_native_cases=1,
                    address_limit=item["address_limit"]))
                run.finish()
                session = dict(directory=item["id"], frames=run.calls, owner_observations=run.owners,
                    rollback_frames=run.rollbacks, owner_storage=run.cas.report(),
                    actual_process=identity(directory / "actual-process.json"),
                    limits_sha256=s.sha((directory / "child-limits.txt").read_bytes()),
                    initial_status=identity(directory / "child-status-start.txt"),
                    explicit_activation=active,explicit_activation_frames=1)
            else:
                need(outcome == expected["outcomes"][index],
                     "complete original limited numerical, allocation and physical lifetime outcome reproduced")
                run.finish(expected["sessions"][index])
                session = expected["sessions"][index]
                need(process["same_child_pid"] == run.transport["pid"],
                     "all original limited-child process and raw frame identities consumed")
            need(session["rollback_frames"] == value["counts"]["late_rollbacks"]
                 + value["counts"]["released_permission_refusals"]
                 + value["counts"]["old_domain_refusals"] + value["counts"]["original217_format_refusals"]
                 + value["counts"]["format_and_output_view_refusals"] + 8,
                 "all original failures plus exactly eight real allocation failures")
            report["sessions"].append(session)
            report["cases"] += 1
            run = None
            print(canonical(dict(mode=args.mode, completed=report["cases"], planned=12)), flush=True)
        need(report["cases"] == len(report["outcomes"]) == len(report["sessions"]) == 12,
             "entire twelve-session resource population")
        totals = collections.Counter()
        for outcome in report["outcomes"]:
            totals.update(outcome["complete_native_case"]["counts"])
        need(totals["backwards"] == 96 and totals["new_typed_backwards"] == 72
             and totals["original221_backwards"] == 24 and totals["lifetime_phases"] == 192
             and sum(row["allocation_failures"] for row in report["outcomes"]) == 96
             and sum(row["same_process_original_backward_recoveries"] for row in report["outcomes"]) == 96,
             "all96 failures and96 complete actual backwards, all192 lifetime phases")
        need(report["explicit_activation_frames"] == 12
             and sum(value["explicit_activation_frames"] for value in report["sessions"]) == 12,
             "exactly twelve separately retained and replayed resource activation frames")
        report["counts"] = dict(sorted(totals.items()))
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(session[key] for session in report["sessions"])

        need(program.predicates.code_identity(execute.__code__) == derivation["entire_actual_CodeType"]
             and all(execute.__globals__[name] is value for name,value in program.__dict__.items()
                     if name in execute.__code__.co_names)
             and execute.__globals__["resource_backward"] is resource_backward
             and execution_derivation()[1] == derivation,
             "held actual resource execute, every original global binding and entire inverse unchanged")
        report["post_execution_build"] = admission.bind(binary, candidate)
        report["actual_predicates_after"] = entry_census()
        need(report["post_execution_build"] == build
             and report["actual_predicates_after"] == census
             and all_reference(args.reference, population)[2] == reference,
             "all original source/cold/ELF,19-field actual CodeTypes and full3104 fresh observations unchanged")
        for relative, fact in report["sources"].items():
            need(identity(ROOT / relative) == fact
                 and identity((output if args.mode == "native" else root) / "producer" / relative) == fact,
                 "all complete resource producer bytes unchanged")
        if args.mode == "replay":
            need(inventory(root) == original_files, "all original limited-execution files unchanged after complete replay")
            report["original_files"] = original_files
            need(report["counts"] == expected["counts"]
                 and all(report[key] == expected[key] for key in ("frames", "owner_observations", "rollback_frames")),
                 "every original resource count and all retained physical observations reproduced")
        report.update(status=NATIVE_SUCCESS if args.mode == "native" else REPLAY_SUCCESS,
            all_original_limits_retained=True, allocation_failure_frames=96,
            same_process_original_backward_recoveries=96, complete_lifetime_phases=192,
            complete_actual_reference_and_original_numerical_predicates=True,
            all_raw_Owner_rows_and_bytes_replayed=args.mode == "replay",
            failed_frame_mmap_program_counter_claimed=False)
    except BaseException as exc:
        report.update(status="FAIL_TYPED2877_RESOURCE12_" + args.mode.upper(),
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
        ("status", "cases", "allocation_failure_frames", "same_process_original_backward_recoveries",
         "complete_lifetime_phases", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
