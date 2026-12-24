#!/usr/bin/env python3
"""Run or independently re-read the unchanged complete backward(inputs) SOURCE producer."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_inputs_v1/reachable-blocks-v1/native-workflow-v1/"
CORE_INPUT = {"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/input.json","blob_sha":"60fb03a100f063bdbbfa33291f1884941552bda9","bytes":63557,"sha256":"4b5aac276869b3b576eb1ed6e6efaa1d5776d4291da9fb1edfe99c830d7213c9"}
CORE_APPLY = {"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/ordered-targets-v1/apply_repair.py","blob_sha":"7a0a63528e867cc0b9c910a19c4b93843c9406e4","bytes":42876,"sha256":"97fc2362dd9eec8d4ab73b2fbc74dfb6fa529aa6a5643510e4c796b2fba76359"}
CONTRACT = {"blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")
PHASE_SCHEMA = "heptatorch.backward-inputs.actual-source-phase.v1"
SOURCE_FLAGS = ("actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "native_numeric_qualification", "full_PyTorch_qualification")


def bind(args):
    root, ip = Path(args.repository).absolute(), Path(args.input).absolute()
    program = root / CORE_APPLY["path"]
    raw = program.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                    bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if identity != {key: CORE_APPLY[key] for key in identity}:
        raise ValueError("whole unchanged SOURCE producer identity")
    A = types.ModuleType("backward_inputs_unchanged_source")
    A.__file__ = str(program)
    exec(compile(raw, str(program), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    repository, I, input_pin = A.bind_input(root, ip, args.input_sha256, custody)
    A.need(repository == root and ip == root / CORE_INPUT["path"]
           and args.input_sha256 == CORE_INPUT["sha256"]
           and A.same(I["programs"]["apply"], CORE_APPLY)
           and A.same(input_pin, dict(path=str(ip), **{key: CORE_INPUT[key]
                      for key in ("blob_sha", "bytes", "sha256")})),
           "actual original producer and fixed whole input without CLI impersonation")
    own = Path(__file__).absolute()
    A.need(own == root / PREFIX / "source_phase.py", "exact independent phase entry")
    audit = A.Custody()
    own_raw = audit.read(own, limit=1 << 20)
    A.need(A.identity(own_raw)["sha256"] == args.program_sha256, "caller-bound whole source adapter")
    adapter = dict(path=PREFIX + "source_phase.py", **A.identity(own_raw))
    output = Path(args.output).absolute()
    scope = output.parent
    parent_source, parent_client = Path(args.source).absolute(), Path(args.client).absolute()
    context = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    A.need(all(type(value) is str and value and "\0" not in value for value in context.values())
           and context["GITHUB_ACTIONS"] == "true"
           and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and context["GITHUB_JOB"] == "backward-inputs-native"
           and root == Path(context["GITHUB_WORKSPACE"]) / ".backward-inputs-native-current"
           and scope.parent == Path(context["RUNNER_TEMP"])
           and scope.name == "heptatorch-backward-inputs-native-" + context["GITHUB_RUN_ID"]
               + "-" + context["GITHUB_RUN_ATTEMPT"]
           and output == scope / "repair"
           and parent_source == scope / "recovered/source70"
           and parent_client == scope / "recovered/hardsigmoid-client14"
           and audit.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
           and A.same(A.decode(audit.read(scope / "current-job.json", limit=1 << 20)), context),
           "actual same job, original recovery roots and detached current head")
    A.no_links(scope)
    A.need(scope.resolve(strict=True) == scope and not scope.is_relative_to(root),
           "existing canonical external evidence scope")
    return A, custody, audit, root, I, input_pin, parent_source, parent_client, output, adapter, context


def summary(A, result):
    return dict(schema=A.SOURCE_SCHEMA, status=A.SOURCE_STATUS, report=result["report"],
        complete_source_files=71, complete_client_files=14, original_complete_SOURCE_families=5,
        current_module_count=53, original_None_source_observations=108,
        new_inputs_source_observations=64, ordered_target_observations=12, predecessor_observations=64,
        complete_current_client_observations=184, new_inputs_cases=35, new_inputs_backward_attempts=48,
        preserved_None_cases=28, preserved_None_backward_attempts=46,
        actual_CPython=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def expected_core_paths(A, root, I, parent_source, parent_client, output):
    paths = {str(root / pin["path"]) for pin in I["fixed_dependencies"]}
    paths.add(str(root / CORE_INPUT["path"]))
    paths.update(str(A.relative(parent_source, name)) for name in I["original_recovered_source_paths"])
    paths.update(str(A.relative(parent_client, name)) for name in I["expected_client14"])
    paths.update(str(A.relative(output, name)) for name in A.expected_output_names(I))
    A.need(len(I["fixed_dependencies"]) == 151 and I["python_count"] == 80
           and len(I["original_recovered_source_paths"]) == 70
           and len(I["expected_client14"]) == 14
           and len(A.expected_output_names(I)) == 170 and len(paths) == 406,
           "exact151 fixed dependencies,input,original84 and stopped170 physical output domain")
    return paths


def verify_source_value(A, root, I, parent_source, parent_client, output, result):
    A.need(result["schema"] == "heptatorch.public-backward-inputs.stopped-source.v1"
           and result["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_SOURCE_ONLY"
           and result["actual_CPython"] is True and result["actual_HIA"] is False
           and result["actual_Torch"] is False and result["native_numeric_qualification"] is False
           and result["full_PyTorch_qualification"] is False,
           "complete original stopped SOURCE return and exact limited authority")
    wrapper, source = result["value"], result["value"]["source"]
    A.need(set(wrapper) == {"schema", "status", "input", "source"}
           and wrapper["schema"] == source["schema"] == A.SOURCE_SCHEMA
           and wrapper["status"] == source["status"] == A.SOURCE_STATUS
           and A.same(source["authority"], A.AUTHORITY)
           and source["actual_CPython_source_execution"] is True
           and all(source[key] is False for key in SOURCE_FLAGS)
           and source["physical_relocation_verification"] is False,
           "all complete source reports remain SOURCE-only")
    A.need(A.same(source["producer"], CORE_APPLY)
           and A.same(source["original_joint_producer"], I["joint"]["program"])
           and A.same(source["original_joint_input"], I["joint"]["input"])
           and A.same(source["original_None_producer"], I["none_client"]["program"])
           and A.same(source["original_None_input"], I["none_client"]["input"])
           and source["parent_source"] == str(parent_source)
           and source["parent_client14"] == str(parent_client)
           and source["candidate"] == str(output / "candidate")
           and source["client14"] == str(output / "client14")
           and source["original_joint_source70"] == str(output / "joint-source70")
           and source["original_joint_client14"] == str(output / "joint-client14"),
           "unchanged producer and both exact physical ancestor/output root pairs")
    A.need(A.same(source["final_runtime_counts"], I["runtime_counts"])
           and A.same(source["whole_source71"][A.RUNTIME], I["expected_runtime"])
           and A.same(source["whole_source71"][A.MANIFEST], I["expected_manifest"])
           and len(source["whole_source71"]) == 71
           and source["external_source_call_sites"] == I["external_source_calls"] == 22396
           and A.same(source["unchanged_original46_object_expectations"], I["future_original46_objects"])
           and len(source["unchanged_joint50_units"]) == 50
           and len(source["complete4230_function_ownership"]) == 4230,
           "exact final71 aggregate,manifest,4230 owners,22396 source calls and46 old objects")
    population = source["source_summary"]
    A.need(all(type(population[key]) is int and population[key] == value for key, value in (
                ("functions", 4230), ("blocks", 43413), ("instructions", 199405),
                ("units_planned", 53), ("complete_core_bodies_matched", 4230)))
           and len(source["complete53_unit_facts"]) == 53
           and len(source["complete53_module_layers"]) == 34
           and len(source["all14_limits"]) == 14
           and source["original_4211_ABIs_retained"] is True
           and source["original_4209_joint_functions_byte_identical"] is True
           and source["whole_source_aggregate_units_manifest_and_client_inverses"] is True,
           "complete actual final builder,ABI,DAG and inverse SOURCE checks")
    joint = source["complete_original_joint_SOURCE"]
    controls = joint["complete_original_SOURCE_controls"]
    A.need(set(controls) == {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"}
           and joint["candidate"] == str(output / "joint-source70")
           and joint["client14"] == str(output / "joint-client14")
           and joint["external_source_call_sites"] == 22177
           and joint["actual_CPython_source_execution"] is True
           and all(joint[key] is False for key in SOURCE_FLAGS)
           and controls["shift"]["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
           and controls["divrem"]["status"] == "PASS_THREE_WHOLE_FUNCTION_SOURCE_CONTROLS_ONLY"
           and controls["bool_clone"]["observation_total"] == 304
           and controls["geometry"]["rejection_control_count"] == 10
           and controls["readonly_owner"]["source_control_total"] == 400,
           "all five original complete controls execute only on their exact physical ancestor")
    client = source["complete_final_client_SOURCE"]
    A.need(client["original_population"] == len(client["complete_original108"]) == 108
           and client["new_population"] == client["complete_new64"]["total"] == 64
           and len(client["complete_new64"]["routes"]) == 42
           and client["mutant_total"] == len(client["actual_six_mutations_rejected"]) == 6
           and client["other_thirteen_complete_files_identical"] is True
           and client["actual_CPython"] is True and client["actual_HIA"] is False
           and client["actual_Torch"] is False and client["gradients_computed"] is False,
           "original108 and full new64 public SOURCE controls plus six mutations")
    A.need(client["complete_predecessor64"]["total"] == 64
           and len(client["complete_predecessor64"]["routes"]) == 42
           and len(client["complete_predecessor_order_counterexamples"]) == 2
           and client["ordered_target_population"] == len(client["complete_ordered_target12"]) == 12
           and client["ordering_mutant_total"] == len(client["actual_three_ordering_mutations_rejected"]) == 3
           and client["original64_semantic_projection_exact"] is True
           and client["total_current_client_observations"] == 184,
           "whole old64 and exact ordered12 with three new refusals remain in the complete SOURCE result")
    hia = source["complete_final_HIA_SOURCE"]
    A.need(len(hia["complete21_typed_checks"]) == 21
           and len(hia["complete_eight_rejections"]) == 8
           and hia["original_compiler_limits_preserved"] is True
           and hia["gradients_computed"] is False and hia["actual_HIA"] is False
           and hia["actual_Torch"] is False and hia["native_numeric_qualification"] is False,
           "all21 complete typed functions and eight actual-body rejection controls")
    reachability = hia["complete_reachability_controls"]
    projection = source["complete_reachability_projection"]
    A.need(len(reachability["complete19_current_graphs"]) == 19
           and all(row["unreachable"] == [] for row in reachability["complete19_current_graphs"])
           and len(reachability["complete19_original_graphs"]) == 19
           and len(reachability["complete_two_original_rejections"]) == 2
           and reachability["all_reachable_blocks_retained"] is True
           and reachability["actual_CPython_SOURCE_only"] is True
           and reachability["actual_HIA_compilation"] is False
           and reachability["native_numeric_qualification"] is False
           and A.same(projection["original_runtime"], I["reachability_repair"]["original_runtime"])
           and A.same(projection["candidate_runtime"], I["expected_runtime"])
           and projection["whole_packet_module_aggregate_and_manifest_inverses"] is True,
           "complete nineteen actual SOURCE CFG checks and two original dead-block refusals")
    A.need(source["new_inputs_plan"]["cases"] == 35 and source["new_inputs_plan"]["attempts"] == 48
           and source["retained_None_plan"]["cases"] == 28 and source["retained_None_plan"]["attempts"] == 46
           and A.same(source["new_inputs_plan"]["program"], I["new_case_program"])
           and A.same(source["retained_None_plan"]["program"], I["original_None_case_program"])
           and A.same(result["whole_source71"], source["whole_source71"])
           and A.same(result["complete_client14"], source["complete_client14"]),
           "complete frozen35/48 and28/46 plans remain pending numeric execution")
    for name, pin in I["expected_client14"].items():
        A.need(A.same(source["complete_client14"][name],
                     dict(path=str(A.relative(output / "client14", name)), **pin)),
               "all14 exact final public client files and paths")
    return source


def read_source(A, custody, R, root, scope, W, I):
    """Pure stopped read; never execute the SOURCE model or compile an HIA image."""
    output, parent_source, parent_client = (scope / "repair", scope / "recovered/source70",
                                           scope / "recovered/hardsigmoid-client14")
    report = R.read_json(A, custody, output / "REPORT.json", 64 << 20)
    run = R.read_json(A, custody, scope / "source-run-readback.json", 64 << 20)
    read = R.read_json(A, custody, scope / "source-read-readback.json", 64 << 20)
    expected_paths = expected_core_paths(A, root, I, parent_source, parent_client, output)
    phase_proofs = {}
    for mode, record in (("run", run), ("read", read)):
        value = record["value"]
        A.need(value["schema"] == PHASE_SCHEMA
               and value["status"] == "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_PHASE"
               and value["mode"] == mode and value["error"] is None
               and A.same(value["adapter"], W["programs"]["source_phase"])
               and A.same(value["core_program"], CORE_APPLY)
               and A.same(value["core_input"], CORE_INPUT)
               and value["actual_CPython"] is True and value["actual_HIA"] is False
               and value["actual_Torch"] is False and value["native_numeric_qualification"] is False,
               "complete isolated phase proof and exact producer/adapter identities")
        verify_source_value(A, root, I, parent_source, parent_client, output, value["readback"])
        A.need(A.same(value["readback"]["value"], report["value"])
               and A.same(value["readback"]["report"], report["fact"])
               and A.same(value["input_pin"], report["value"]["input"])
               and set(value["complete_core_custody"]) == expected_paths
               and value["all406_core_files_and_nine_fields_stable"] is True,
               "whole original report,return and complete406 fixed physical file facts")
        for path, fact in value["complete_core_custody"].items():
            A.need(fact["path"] == path, "literal actual physical source path")
            custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            A.need(A.same(custody.files[path], fact), "every complete source byte and nine fields")
        adapter_path = str(root / value["adapter"]["path"])
        A.need(value["adapter_fact"]["path"] == adapter_path, "literal complete adapter path")
        custody.read(Path(adapter_path), value["adapter"])
        A.need(A.same(custody.files[adapter_path], value["adapter_fact"]), "whole actual adapter unchanged")
        actual_context = A.decode(custody.read(scope / "current-job.json", limit=1 << 20))
        A.need(A.same(value["actual_context"], actual_context), "both phases have actual same job context")
        phase_proofs[mode] = dict(original=record["fact"],
            complete_value_identity=A.identity(A.encode(value)),
            complete_core_custody_identity=A.identity(A.encode(value["complete_core_custody"])))
    A.need(A.same(run["value"]["readback"], read["value"]["readback"])
           and A.same(run["value"]["complete_core_custody"], read["value"]["complete_core_custody"])
           and A.same(read["value"]["original_run_proof"], run["fact"])
           and read["value"]["same_complete_original_run_return"] is True,
           "fresh original read process exactly reproduces run return and all406 physical facts")
    expected = summary(A, run["value"]["readback"])
    stdout = custody.read(scope / "apply-process/runner.stdout", limit=64 << 20)
    A.need(stdout == custody.read(scope / "read-process/runner.stdout", limit=64 << 20)
           and A.same(A.decode(stdout), expected), "both complete stopped stdout summaries equal the original producer shape")
    A.need(A.inventory(output) == A.expected_output_names(I), "all170 output files and no additions")
    custody.stable()
    return dict(schema="heptatorch.backward-inputs.source.complete-readback.v1",
        status="PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_SOURCE_AND_PHYSICAL_READBACK_ONLY",
        original_report=report, complete_phase_proof_files=phase_proofs,
        exact170_output_files=A.expected_output_names(I), all406_core_files_and_nine_fields_stable=True,
        independent_run_and_read_processes_agree=True, runtime=I["expected_runtime"],
        runtime_counts=I["runtime_counts"], complete_final_client14=I["expected_client14"],
        all14_original_limits_unchanged=True, actual_CPython_SOURCE=True,
        actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
        physical_relocation_verification=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for key in ("repository", "input", "input-sha256", "program-sha256", "source", "client", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    A, custody, audit, root, I, ip, parent_source, parent_client, output, adapter, context = bind(args)
    scope = output.parent
    proof = dict(schema=PHASE_SCHEMA, status="RUNNING", mode=args.mode, error=None,
        adapter=adapter, adapter_fact=audit.files[str(Path(__file__).absolute())],
        core_program=CORE_APPLY, core_input=CORE_INPUT, input_pin=ip, actual_context=context,
        actual_CPython=True, actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    exit_code, result = 1, None
    try:
        if args.mode == "run":
            result = A.run(root, I, ip, parent_source, parent_client, output, custody)
        else:
            result = A.read_source_report(root, I, ip, parent_source, parent_client, output, custody)
        result = A.decode(A.encode(result))
        verify_source_value(A, root, I, parent_source, parent_client, output, result)
        custody.stable()
        facts = A.decode(A.encode(custody.files))
        A.need(set(facts) == expected_core_paths(A, root, I, parent_source, parent_client, output),
               "every original core input/output fact, with no unaccounted physical file")
        proof.update(readback=result, complete_core_custody=facts,
                     all406_core_files_and_nine_fields_stable=True)
        if args.mode == "read":
            original_raw = audit.read(scope / "source-run-readback.json", limit=64 << 20)
            original = A.decode(original_raw)
            A.need(original["schema"] == PHASE_SCHEMA
                   and original["status"] == "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_PHASE"
                   and original["mode"] == "run" and original["error"] is None
                   and A.same(original["adapter"], adapter)
                   and A.same(original["actual_context"], context)
                   and A.same(original["readback"], result)
                   and A.same(original["complete_core_custody"], facts),
                   "complete original fresh-process SOURCE return and physical custody agree")
            proof.update(original_run_proof=dict(path=str(scope / "source-run-readback.json"),
                                                  **A.identity(original_raw)),
                         same_complete_original_run_return=True)
        audit.stable()
        proof["status"] = "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_PHASE"
        exit_code = 0
    except BaseException as error:
        proof.update(status="FAIL_BACKWARD_INPUTS_SOURCE_PHASE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        A.put_report(scope / ("source-" + args.mode + "-readback.json"), A.encode(proof))
    if exit_code == 0:
        sys.stdout.buffer.write(A.encode(summary(A, result)))
        sys.stdout.buffer.flush()
    else:
        print(A.encode(dict(status=proof["status"], error=proof["error"])).decode(), file=sys.stderr)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
