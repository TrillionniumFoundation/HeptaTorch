#!/usr/bin/env python3
"""Two actual fixed-Torch factory probes with unchanged uninstrumented baselines.

Independent instrumented objects may trigger lazy graph history through getters.
Their observations are never substituted for the complete original run_case baseline.
No native Tensor, HIA fix, comparator qualification, or original factory change occurs.
"""
import argparse
import base64
import copy
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

PREFIX = "continuation/f64_permute_gradient_layout_v1/seed-leaf-factory-probe-v1"
INPUT_SCHEMA = "heptatorch.permute-version.seed-leaf-factory-probe.reference-input.v1"
CHILD_SCHEMA = "heptatorch.permute-version.seed-leaf-factory-probe.reference-child.v1"
REPORT_SCHEMA = "heptatorch.permute-version.seed-leaf-factory-probe.reference-collection.v1"
BOOTSTRAP = {
    "path": "tests/public_tensor_training_main3908_v1/common.py",
    "blob_sha": "e0977580621dbc7eea905ad0e0aabde87f81ce84",
    "bytes": 5097,
    "sha256": "ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0",
}

def need(value, message):
    if not value:
        raise ValueError("fixed-Torch seed-alias pressure: " + message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def emit_complete_json(role,raw):
    """Transport every original JSON byte in bounded console rows."""
    full=identity(raw)
    count=(len(raw)+32767)//32768
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-manifest.v1",
        role=role,complete_identity=full,part_count=count),sort_keys=True),flush=True)
    for ordinal,offset in enumerate(range(0,len(raw),32768)):
        part=raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-part.v1",
            role=role,complete_identity=full,ordinal=ordinal,part_count=count,
            offset_bytes=offset,bytes=len(part),sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")),sort_keys=True),flush=True)
    print(json.dumps(dict(schema="heptatorch.private-reference.complete-json-console-end.v1",
        role=role,complete_identity=full,part_count=count,complete=True),sort_keys=True),flush=True)

def fixed(root,pin):
    path=(root/pin["path"]).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"canonical fixed source")
    raw=path.read_bytes()
    need(identity(raw)=={k:pin[k] for k in ("bytes","sha256","blob_sha")},"whole fixed source "+pin["path"])
    need(path.read_bytes()==raw,"whole stable source")
    return path,raw

def module(root,pin,name,register=False):
    path,raw=fixed(root,pin)
    need(name not in sys.modules,"fresh source module")
    value=types.ModuleType(name)
    value.__file__=str(path)
    if register:
        sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return value

def complete_error(error):
    return dict(type_module=type(error).__module__,type=type(error).__name__,
        message=str(error),traceback="".join(traceback.format_exception(error)),
        notes=list(getattr(error,"__notes__",[])))


def fresh(value):
    path = Path(value).absolute()
    need(path.resolve() == path and not path.exists() and not path.is_symlink(),
         "fresh canonical independent output")
    path.mkdir(mode=0o700, parents=True)
    need(path.resolve(strict=True) == path and path.is_dir(), "canonical created output")
    return path

def load_context(args, reference):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve(strict=True) == root,
         "same canonical repository and actual working directory")
    base = module(root, BOOTSTRAP, "seed_leaf_factory_reference_physical")
    input_path = args.input.absolute()
    need(input_path == root/PREFIX/"complete-inputs.json", "one fixed independent input path")
    raw, input_fact = base.whole(input_path)
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "complete caller-bound input")
    I = base.decode(raw)
    need(I["schema"] == INPUT_SCHEMA and I["population"] == "seed-leaf-factory-probe"
         and I["population_count"] == 10 and I["reference_processes"] == 2
         and I["supervisor_timeout_seconds"] == 600
         and I["actual_native_execution_requested"] is False
         and I["Version_candidate_loaded"] is False
         and I["original_54_cases_and_comparator_modified"] is False
         and I["numerical_snapshot_prediction_used_as_verdict"] is False,
         "exact independent reference-only observation scope")
    need(len(I["files"]) == I["source_files"]
         and len({row["path"] for row in I["files"]}) == len(I["files"]),
         "complete unique physical source population")
    registry = {row["path"]:row for row in I["files"]}
    need(I["program"]["path"] == PREFIX+"/run_reference_probe.py"
         and Path(__file__).resolve(strict=True) == root/I["program"]["path"]
         and registry[I["program"]["path"]] == I["program"], "this exact source-bound program")
    for pin in I["files"]:
        fixed(root, pin)
    for role, pin in I["roles"].items():
        need(registry.get(pin["path"]) == pin, "all exact original module roles: " + role)
    adapter = module(root, I["roles"]["adapter"],
                     "seed_leaf_factory_original_adapter", True)
    adapter.environment(torch=reference)
    env = dict(producer=root, inputs=adapter.Inputs(), G=adapter.B,
               config=dict(production_files={}, basis_files=registry),
               diagnostic=dict(production_files={}, basis_files={}))
    for pin in I["files"]:
        env["inputs"].read(root/pin["path"], pin)
    env["inputs"].read(input_path, input_fact["identity"])
    def original(role):
        pin = I["roles"][role]
        return adapter.module(env, root/pin["path"], "seed_leaf_factory_" + role)
    C = original("training_common")
    plan = C.decode(env["inputs"].read(root/I["roles"]["plan"]["path"], I["roles"]["plan"]))
    need(plan["schema"] == "heptatorch.f64.permute-version.seed-alias-pressure-plan.v1"
         and [case["name"] for case in plan["cases"]] == I["expected_case_names"]
         and len(plan["cases"]) == 16
         and plan["actual_fixed_Torch_source_commit"] == I["fixed_reference"]["wheel_source_commit"]
         and plan["original_54_cases_and_comparator_modified"] is False
         and plan["numerical_snapshot_prediction_is_not_an_allowed_Torch_outcome"] is True,
         "entire exact fixed16 observation plan and real wheel commit")
    suite = original("suite")
    need(suite.PLAN_SCHEMA == plan["schema"]
         and suite.SCHEMA == I["suite_report_schema"], "actual unchanged suite entry")
    original_input = C.decode(env["inputs"].read(
        root/I["original_reference_input"]["path"], I["original_reference_input"]))
    need(original_input["schema"] ==
             "heptatorch.permute-version.seed-alias-pressure-reference-input.v1"
         and original_input["population_count"] == 16
         and original_input["program"] == I["original_reference_driver"]
         and original_input["fixed_reference"] == I["fixed_reference"]
         and original_input["expected_case_names"] == I["expected_case_names"],
         "complete original16 input retained as an unchanged ancestor")
    need(all(registry.get(pin["path"]) == pin for pin in original_input["files"])
         and all(I["roles"][role] == pin for role, pin in original_input["roles"].items()),
         "every original reference file and every complete original role unchanged")
    probe_plan = C.decode(env["inputs"].read(
        root/I["roles"]["probe_plan"]["path"], I["roles"]["probe_plan"]))
    probe = original("probe_cases")
    need(probe_plan["schema"] == probe.PLAN_SCHEMA
         and probe.SCHEMA == I["probe_report_schema"]
         and probe_plan["original_plan"] == I["roles"]["plan"]
         and probe_plan["original_suite"] == I["roles"]["suite"]
         and probe_plan["original_reference_driver"] == I["original_reference_driver"]
         and probe_plan["original_ordinals"] == [7, 13]
         and probe_plan["complete_original_cases"] == [plan["cases"][i] for i in (7, 13)]
         and len(probe_plan["instrumented_cases"]) == 8
         and probe_plan["instrumented_case_names"] == I["instrumented_case_names"]
         and probe_plan["baseline_cases_per_child"] == 2
         and probe_plan["instrumented_cases_per_child"] == 8
         and probe_plan["total_backward_calls_per_child"] == 10
         and probe_plan["reference_processes"] == 2
         and probe_plan["total_backward_calls_planned"] == 20,
         "exact independent diagnostic plan with two unchanged baselines and eight new trials")
    need(I["original_evidence_used_as_new_execution"] is False
         and I["graph_getters_only_in_independent_trials"] is True
         and I["no_original_failure_reclassification"] is True
         and I["no_HIA_or_factory_fix_asserted"] is True,
         "historical evidence and additional graph observation scope remain distinct")
    return dict(root=root, base=base, C=C, I=I, env=env, adapter=adapter,
                input_fact=input_fact, plan=plan, suite=suite,
                probe_plan=probe_plan, probe=probe,
                original=original, private=original("private_boundary"))

class ProgressAPI:
    def __init__(self,base,output):
        self.base,self.output,self.progress_count=base,output,0
    def save_progress(self,report):
        self.progress_count+=1
        temporary=self.output/("suite-progress-"+str(self.progress_count)+".new")
        raw=self.base.encode(report)
        self.base.write_bytes(temporary,raw)
        temporary.replace(self.output/"suite-progress.json")
        need(self.base.whole(self.output/"suite-progress.json")[0]==raw,"whole current suite progress")

class TorchAPI(ProgressAPI):
    side="torch"
    def __init__(self,base,output,torch):
        super().__init__(base,output)
        self.torch=torch
    def make(self,shape,flat_values,dtype_name,requires_grad=False):
        value=self.torch.tensor(flat_values,dtype=getattr(self.torch,dtype_name)).reshape(tuple(shape))
        return value.requires_grad_(requires_grad)
    def copy_into(self,destination,source):
        with self.torch.no_grad():
            return destination.copy_(source)
    def close(self,value):
        return None
    def checkpoint(self,label):
        return None



def child(args):
    out = fresh(args.output)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED",
        population="seed-leaf-factory-probe", backend="reference", side=args.side,
        actual_CPython=True, actual_Torch_executed=False, actual_native_executed=False,
        reference_only=True, native_qualification_granted=False,
        Version_candidate_loaded=False, original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False,
        cases=[], case_outputs=[], complete_cleanup=[], complete_retention_errors=[])
    context = state = None
    primary = None
    try:
        context = load_context(args, True)
        C, I, env = (context[key] for key in ("C", "I", "env"))
        report["complete_fixed_input"] = context["input_fact"]
        report["complete_fixed_sources"] = I["files"]
        report["source_population"] = I["instrumented_case_names"]
        report["unchanged_baseline_ordinals"] = [7, 13]
        report["graph_getters_only_in_independent_trials"] = True
        state = context["private"].begin(env, out, Path(__file__).resolve(strict=True))
        torch, provenance = state["torch"], state["provenance"]
        report["actual_Torch_executed"] = True
        report["complete_private_binding"] = copy.deepcopy(state["binding"])
        report["oracle_provenance"] = copy.deepcopy(provenance)
        report["actual_process"] = copy.deepcopy(state["binding"]["actual_process"])
        C.need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
            and all(type(x) is bool and x for x in provenance["checks"].values())
            and str(torch.__version__) == "2.15.0+cpu"
            and torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            and torch.backends.cpu.get_cpu_capability() == torch._C._get_cpu_capability() == "AVX2"
            and torch.get_num_threads() == 1,
            "original11 provenance requirements and fixed CPU dispatch")
        api = TorchAPI(C, out, torch)
        observed = context["probe"].run_probe(
            api, context["suite"], context["plan"], context["probe_plan"])
        frozen = C.encode(observed)
        report["complete_probe_report"] = observed
        report["complete_probe_report_fact"] = C.write(out/"complete-probe-report.json", observed)
        saved, saved_fact = C.whole(
            out/"complete-probe-report.json", report["complete_probe_report_fact"]["identity"])
        C.need(saved_fact == report["complete_probe_report_fact"]
            and saved == frozen and C.encode(C.decode(saved)) == frozen
            and C.encode(observed) == frozen,
            "whole frozen actual observation bytes and complete physical write fact")
        C.need(observed["status"] == "PASS_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS_ONLY"
            and observed["backend"] == "torch" and observed["actual_Torch"] is True
            and observed["actual_native"] is False and observed["errors"] == []
            and observed["actual_baseline_case_count"] == 2
            and observed["actual_instrumented_case_count"] == 8
            and observed["actual_backward_call_count"] == 10
            and [row["name"] for row in observed["instrumented_cases"]] ==
                I["instrumented_case_names"],
            "ten actual diagnostic outcomes, with no numerical prediction asserted")
        report["complete_uninstrumented_baselines"] = observed["baseline_cases"]
        report["complete_independent_instrumented_trials"] = observed["instrumented_cases"]
        report["complete_cleanup"] = [
            row["complete_report"]["cases"][0]["cleanup"] for row in observed["baseline_cases"]]
    except BaseException as error:
        primary = error
    finally:
        if context is not None:
            try:
                progress = out/"suite-progress.json"
                if progress.is_file():
                    progress_raw, progress_fact = context["C"].whole(progress)
                    report["complete_last_suite_progress"] = context["C"].decode(progress_raw)
                    report["complete_last_suite_progress_fact"] = progress_fact
                    if "complete_probe_report" in report:
                        frozen = context["C"].encode(report["complete_probe_report"])
                        context["C"].need(progress_raw == frozen
                            and context["C"].encode(report["complete_last_suite_progress"]) == frozen,
                            "whole actual probe return equals complete durable byte encoding")
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-suite-progress-retention", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("complete actual suite progress also failed: " + repr(error))
        if state is not None:
            try:
                context["private"].finish(state)
                report["complete_private_finish"] = dict(
                    actual_process_unchanged=True, original_wheel_finish_returned=True)
            except BaseException as error:
                report["complete_private_finish"] = dict(
                    returned=False, complete_error=complete_error(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("original private reference finalization also failed: " + repr(error))
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-input-recheck", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("complete source input recheck also failed: " + repr(error))
            report["complete_inputs"] = context["env"]["inputs"].rows
        report["status"] = ("PASS_COMPLETE_FIXED_TORCH_FACTORY_PROBE_CHILD"
                            if primary is None else "FAIL_REFERENCE_CHILD")
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is not None:
                context["C"].write(out/"report.json", report)
            else:
                with (out/"report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete child report also failed: " + repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def validate_child(context, row, value, process_dir, child_out, argv):
    C, I, env = (context[key] for key in ("C", "I", "env"))
    expected_fields = dict(schema=CHILD_SCHEMA, side=row["side"],
        population="seed-leaf-factory-probe", backend="reference",
        status="PASS_COMPLETE_FIXED_TORCH_FACTORY_PROBE_CHILD",
        actual_CPython=True, actual_Torch_executed=True, actual_native_executed=False,
        reference_only=True, primary_present=False, native_qualification_granted=False,
        Version_candidate_loaded=False, original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False, complete_retention_errors=[],
        unchanged_baseline_ordinals=[7, 13], graph_getters_only_in_independent_trials=True)
    C.need(all(type(value[key]) is type(expected) and value[key] == expected
               for key, expected in expected_fields.items()),
           "complete actual fixed-Torch-only child and distinct observation scope")
    observed = value["complete_probe_report"]
    C.need(observed["schema"] == I["probe_report_schema"]
        and observed["status"] == "PASS_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS_ONLY"
        and observed["backend"] == "torch" and observed["actual_Torch"] is True
        and observed["actual_native"] is False and observed["numerical_qualification"] is False
        and observed["original_16_suite_modified"] is False
        and observed["original_54_suite_modified"] is False
        and observed["original_adapters_modified"] is False
        and observed["original_comparator_modified"] is False
        and observed["no_predicted_outcome_used"] is True
        and observed["factory_defect_or_HIA_defect_determined"] is False
        and observed["complete_probe_plan"] == context["probe_plan"]
        and observed["complete_original_plan"] == context["plan"] and observed["errors"] == []
        and observed["actual_baseline_case_count"] == 2
        and observed["actual_instrumented_case_count"] == 8
        and observed["actual_backward_call_count"] == 10
        and observed["baseline_cases"] == value["complete_uninstrumented_baselines"]
        and observed["instrumented_cases"] == value["complete_independent_instrumented_trials"]
        and observed == value["complete_last_suite_progress"],
        "entire exact observation population and separately retained original baselines")
    reads = []
    row["complete_actual_observation_readbacks"] = reads
    def retained(path, fact, expected, role):
        raw, actual_fact = C.whole(path, fact["identity"])
        reads.append(dict(role=role, original_fact=fact, actual_fact=actual_fact))
        frozen = C.encode(expected)
        C.need(actual_fact == fact and fact["path"] == str(path)
            and raw == frozen and C.encode(C.decode(raw)) == frozen
            and C.encode(expected) == frozen,
            "complete actual observation bytes and stable original physical fact: " + role)
        env["inputs"].read(path, fact["identity"])
    retained(child_out/"complete-probe-report.json", value["complete_probe_report_fact"],
             observed, "complete-probe-report")
    retained(child_out/"suite-progress.json", value["complete_last_suite_progress_fact"],
             observed, "complete-final-probe-progress")
    C.need(value["source_population"] == I["instrumented_case_names"]
        and [entry["original_ordinal"] for entry in observed["baseline_cases"]] == [7, 13]
        and [entry["name"] for entry in observed["instrumented_cases"]] ==
             I["instrumented_case_names"], "closed actual baseline and trial populations")
    for ordinal, entry in zip((7, 13), observed["baseline_cases"]):
        baseline = entry["complete_report"]
        case = baseline["cases"][0]
        original = context["plan"]["cases"][ordinal]
        C.need(entry["name"] == original["name"]
            and baseline["schema"] == I["suite_report_schema"]
            and baseline["status"] == "COMPLETE_UNCHANGED_ORIGINAL_CASE_OBSERVATION"
            and baseline["backend"] == "torch" and baseline["errors"] == []
            and baseline["selected_original_ordinal"] == ordinal
            and baseline["original_run_case_unchanged"] is True
            and baseline["added_graph_getters"] is False and len(baseline["cases"]) == 1
            and case["complete_case_plan"] == original
            and case["status"] == "ACTUAL_OUTCOMES_RECORDED"
            and case["source_prediction_used_as_verdict"] is False
            and case["native_numeric_qualification"] is False and case["error"] is None
            and not case.get("cleanup_errors")
            and all(action["status"] == "RETURNED" for action in case["cleanup"])
            and len(case["backward_operations"]) == 1
            and all(operation["status"] == "OUTCOME_RECORDED"
                and operation["outcome"] in ("RETURNED", "RAISED")
                and operation["source_prediction_used_as_verdict"] is False
                for operation in case["backward_operations"]),
            "whole unchanged original run_case result without extra graph getters")
        directory = child_out/"original-baselines"/("%02d"%ordinal)
        retained(directory/"complete-baseline.json", entry["complete_report_file"],
                 baseline, "original-baseline-%02d"%ordinal)
        retained(directory/"suite-progress.json", entry["complete_progress_file"],
                 baseline, "original-baseline-progress-%02d"%ordinal)
    for variant, entry in zip(context["probe_plan"]["instrumented_cases"],
                              observed["instrumented_cases"]):
        actual = entry["complete_report"]
        C.need(actual["name"] == entry["name"] == variant["name"]
            and actual["complete_variant"] == variant
            and actual["complete_original_case"] ==
                context["plan"]["cases"][variant["original_ordinal"]]
            and actual["status"] == "COMPLETE_ACTUAL_FACTORY_OBSERVATION"
            and actual["actual_Torch"] is True and actual["actual_native"] is False
            and actual["predicted_outcome_used"] is False and actual["error"] is None
            and [phase["phase"] for phase in actual["phases"]] ==
                ["before-copy", "after-copy-before-backward", "after-backward"]
            and all(phase["added_graph_getters_executed"] is True
                and phase["no_hooks_or_retain_grad_called"] is True
                and phase["tensor_labels"]["leaf"] == phase["tensor_labels"]["seed"]
                for phase in actual["phases"])
            and len(actual["backward_operations"]) == 1
            and all(operation["status"] == "OUTCOME_RECORDED"
                and operation["outcome"] in ("RETURNED", "RAISED")
                and operation["retain_graph"] is False
                and operation["explicit_seed_is_leaf"] is True
                for operation in actual["backward_operations"]),
            "complete independent actual trial and every actual backward outcome")
        directory = child_out/"instrumented"/variant["name"]
        retained(directory/"complete-case.json", entry["complete_report_file"],
                 actual, "instrumented-"+variant["name"])
        retained(directory/"suite-progress.json", entry["complete_progress_file"],
                 actual, "instrumented-progress-"+variant["name"])
    context["adapter"].recorded_inputs(env, value["complete_inputs_after"])
    C.need(value["complete_inputs_after"] == value["complete_inputs"],
           "the original child recorded complete physical inputs after finalization")
    custody = context["private"].read(
        env, child_out, process_dir, row["complete_original_supervisor"], argv, 600)
    row["complete_private_custody_readback"] = custody
    C.need(custody["status"] == "PASS"
        and custody["original_eleven_checks_unchanged"] is True
        and custody["actual_process"] == value["actual_process"]
        and value["complete_private_binding"]["actual_process"] == value["actual_process"]
        and value["complete_private_finish"] == dict(
            actual_process_unchanged=True, original_wheel_finish_returned=True),
        "entire original private reference readback and final process equality")

def collect(args):
    out = fresh(args.output)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED",
        reference_only=True, population="seed-leaf-factory-probe", population_count=10,
        actual_CPython=True, actual_native=False, full_PyTorch_qualification=False,
        native_qualification_granted=False, Version_candidate_loaded=False,
        original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False,
        strict_cross_backend_comparison_performed=False,
        expected_reference_processes=2, actual_completed_reference_processes=0,
        complete_observations=[], complete_retention_errors=[])
    context = None
    primary = None
    failures = []
    try:
        context = load_context(args, False)
        C, I, env = (context[key] for key in ("C", "I", "env"))
        root = context["root"]
        interpreter = args.python.absolute()
        C.need(interpreter.resolve(strict=True) == interpreter and interpreter.is_file()
            and not interpreter.is_symlink(), "actual private copied interpreter")
        python_raw, python_fact = C.whole(interpreter)
        report["actual_private_interpreter"] = python_fact
        env["inputs"].read(interpreter, python_fact["identity"])
        report["complete_fixed_input"] = context["input_fact"]
        report["complete_fixed_sources"] = I["files"]
        report["complete_case_plan"] = context["plan"]
        report["expected_case_names"] = I["expected_case_names"]
        report["unchanged_suite"] = I["roles"]["suite"]
        report["complete_probe_plan"] = context["probe_plan"]
        report["graph_getters_only_in_independent_trials"] = True
        report["original_reference_factory_unchanged"] = True
        supervisor = context["original"]("process")
        script = Path(__file__).resolve(strict=True)
        for side in ("a", "b"):
            process_dir = out/"processes"/side
            process_dir.mkdir(parents=True, exist_ok=False)
            child_out = out/"children"/side
            argv = [str(interpreter), "-I", "-B", str(script), "child",
                    "--repository", str(root), "--input", str(args.input.absolute()),
                    "--input-sha256", args.input_sha256, "--side", side,
                    "--output", str(child_out)]
            row = dict(side=side, argv=argv, status="ENTERED",
                       complete_original_supervisor=None)
            report["complete_observations"].append(row)
            error = None
            receipt = None
            try:
                row["complete_pre_spawn_intent"] = context["adapter"].process_intent(
                    env, process_dir, argv, 600)
                try:
                    receipt = supervisor.execute(argv, process_dir, 600, cwd=root)
                    row["supervisor_call_returned"] = True
                except BaseException as caught:
                    row["supervisor_call_returned"] = False
                    row["complete_supervisor_error"] = complete_error(caught)
                    error = caught
                saved_raw, saved_fact = C.whole(process_dir/"runner.json")
                saved = C.decode(saved_raw)
                row["complete_original_supervisor"] = saved
                row["complete_original_supervisor_fact"] = saved_fact
                emit_complete_json("reference-"+side+"-original-runner", saved_raw)
                row["complete_streams"] = {}
                for channel in ("stdout", "stderr"):
                    raw, fact = C.whole(process_dir/("runner."+channel))
                    row["complete_streams"][channel] = fact
                    emit_complete_json("reference-"+side+"-original-"+channel, raw)
                    C.need(fact["identity"] == dict(
                        bytes=saved[channel+"_bytes"], sha256=saved[channel+"_sha256"]),
                        "whole original reference process stream")
                    env["inputs"].read(process_dir/("runner."+channel), fact["identity"])
                if (child_out/"report.json").is_file():
                    raw, fact = C.whole(child_out/"report.json")
                    value = C.decode(raw)
                    row["complete_child_report"] = dict(fact=fact, value=value)
                    emit_complete_json("reference-"+side+"-complete-child-report", raw)
                    env["inputs"].read(child_out/"report.json", fact["identity"])
                C.need(error is None and receipt == saved,
                       "original bounded supervisor returned the entire saved receipt")
                C.need(saved["argv"] == argv and saved["timeout_seconds"] == 600
                    and saved["started"] is True and saved["exit_code"] == 0
                    and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
                    and saved["forced_cleanup"] is False
                    and not saved.get("timed_out") and not saved.get("execution_error")
                    and not saved.get("error") and saved["cleanup_errors"] == []
                    and saved["running_descendants_after_cleanup"] == []
                    and saved["terminated_process_groups"] == []
                    and saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
                    "complete unchanged original600s/normal-exit/EOF/cleanup boundary")
                C.need("complete_child_report" in row, "complete original child report present")
                validate_child(context, row, row["complete_child_report"]["value"],
                               process_dir, child_out, argv)
                row["status"] = "PASS_COMPLETE_FIXED_TORCH_FACTORY_PROBE_REFERENCE"
                report["actual_completed_reference_processes"] += 1
            except BaseException as caught:
                if error is not None and error is not caught:
                    error.add_note("reference result readback also failed: " + repr(caught))
                    caught = error
                row["status"] = "FAIL_REFERENCE_PROCESS_OR_READBACK"
                row["complete_primary"] = complete_error(caught)
                failures.append(caught)
            finally:
                try:
                    row["immutable_readback_fact"] = C.write(
                        out/"readbacks"/(side+".json"), copy.deepcopy(row))
                except BaseException as caught:
                    row["readback_storage_error"] = complete_error(caught)
                    failures.append(caught)
        if failures:
            for extra in failures[1:]:
                failures[0].add_note("additional reference failure: " + repr(extra))
            raise failures[0]
        C.need(report["actual_completed_reference_processes"] == 2,
               "both fresh full actual reference observation populations completed")
        left, right = [row["complete_child_report"]["value"]
                       for row in report["complete_observations"]]
        C.need(left["actual_process"]["pid"] != right["actual_process"]["pid"]
            and left["actual_process"]["argv"] != right["actual_process"]["argv"]
            and left["actual_process"]["python"] == right["actual_process"]["python"],
            "two independent original supervised processes with the same copied interpreter")
        outcomes = []
        for side, child_report in (("a", left), ("b", right)):
            observed = child_report["complete_probe_report"]
            for entry in observed["baseline_cases"]:
                case = entry["complete_report"]["cases"][0]
                outcomes.append(dict(side=side, kind="unchanged-uninstrumented-original",
                    ordinal=entry["original_ordinal"], name=entry["name"],
                    complete_original_backward_operations=case["backward_operations"],
                    complete_original_relations=case["relations"],
                    complete_original_case_fact=entry["complete_report_file"],
                    added_graph_getters=False, source_prediction_used_as_verdict=False))
            for entry in observed["instrumented_cases"]:
                case = entry["complete_report"]
                outcomes.append(dict(side=side, kind="independent-instrumented-trial",
                    ordinal=case["original_ordinal"], name=entry["name"],
                    complete_variant=case["complete_variant"],
                    complete_actual_backward_operations=case["backward_operations"],
                    complete_trial_fact=entry["complete_report_file"],
                    added_graph_getters=True, source_prediction_used_as_verdict=False))
        C.need(len(outcomes) == 20
            and sum(row["kind"] == "unchanged-uninstrumented-original" for row in outcomes) == 4
            and sum(row["kind"] == "independent-instrumented-trial" for row in outcomes) == 16,
            "all20 actual backward observations with disjoint baseline and instrumented objects")
        report["complete_actual_outcomes"] = outcomes
        report["actual_original_baseline_case_count"] = 4
        report["actual_independent_instrumented_case_count"] = 16
        report["actual_backward_call_count"] = 20
        report["factory_defect_or_HIA_defect_determined"] = False
        report["status"] = "PASS_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS"
    finally:
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="complete-input-recheck", complete_error=complete_error(error)))
                if primary is None:
                    primary = error
                    report["status"] = "FAIL_COMPLETE_REFERENCE_RETENTION"
                else:
                    primary.add_note("complete final input recheck also failed: " + repr(error))
            report["complete_actual_input_reads"] = context["env"]["inputs"].rows
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        try:
            if context is None:
                with (out/"report.json").open("x", encoding="utf-8") as stream:
                    json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
            else:
                C = context["C"]
                C.write(out/"report.json", report)
                emit_complete_json("collector-complete-report", C.whole(out/"report.json")[0])
                files = {}
                for path in sorted(out.rglob("*")):
                    info = path.lstat()
                    C.need(not path.is_symlink()
                        and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
                        "complete canonical regular output population")
                    if path.is_file():
                        files[path.relative_to(out).as_posix()] = C.whole(path)[1]
                C.write(out/"custody.json", dict(
                    schema="heptatorch.permute-version.seed-leaf-factory-probe-output-custody.v1",
                    complete_files=files, files=len(files),
                    bytes=sum(value["identity"]["bytes"] for value in files.values()),
                    self_exclusions=["custody.json"]))
                emit_complete_json("complete-output-custody", C.whole(out/"custody.json")[0])
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete actual reference output custody also failed: " + repr(error))
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
        and sys.flags.isolated and sys.flags.dont_write_bytecode
        and __debug__ and not sys.flags.optimize,
        "actual isolated unoptimized CPython3.12 with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("collect", "child"):
        command = commands.add_parser(name, allow_abbrev=False)
        for option in ("repository", "input", "output"):
            command.add_argument("--"+option, type=Path, required=True)
        command.add_argument("--input-sha256", required=True)
        if name == "collect":
            command.add_argument("--python", type=Path, required=True)
        else:
            command.add_argument("--side", choices=("a", "b"), required=True)
    args = parser.parse_args()
    if args.command == "collect":
        need(sys.flags.no_site and "torch" not in sys.modules,
             "reference-only supervisor has no Torch or native engine")
        collect(args)
        need("torch" not in sys.modules, "Torch remains in two fresh children")
    else:
        need(not sys.flags.no_site, "original private Torch child retains -I -B")
        child(args)

if __name__ == "__main__":
    main()
