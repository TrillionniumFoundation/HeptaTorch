#!/usr/bin/env python3
"""Pure final qualification of the complete original auxiliary8 on the actual typed2877 image."""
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
_path = HERE/"common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "462a42e9626f9c15dab8b1be43efbc3aaa4c211dd5e7f2882885354407504a8f":
    raise AssertionError("whole auxiliary common source")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_qualification_common",_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during qualification import")
need = common.need


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cold-root","evidence","suite","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"use unoptimized Python -I -S -B")
    cold_root,evidence,suite = [getattr(args,name).resolve(strict=True)
                               for name in ("cold_root","evidence","suite")]
    output = args.output.resolve()
    need(not output.exists() and all(output != root and root not in output.parents
             for root in (cold_root,evidence,suite)),
         "fresh final report outside every immutable actual input root")
    output.parent.mkdir(parents=True,exist_ok=True)
    report = dict(schema="heptatorch.scoped-main-typed-triangle.auxiliary-qualification.v1",
        status="RUNNING",native_executed_by_reader=False,Torch_executed_by_reader=False,
        old_native_qualification_transferred=False,original2492_failure_reclassified=False,
        complete_3104_qualified=False,resource12_qualified=False,
        whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False,
        public_qualification="HOLD")
    try:
        contract = json.loads((HERE/"contract.json").read_bytes())
        def module(name):
            return common.load(HERE/(name+".py"),"typed2877_final_actual_"+name,
                               contract["local_inputs"][name+".py"])
        admission,binding,negative,launcher,checker = [module(name) for name in
            ("native_admission","binding","negative","launch","check")]
        inputs = admission.reference.Inputs()
        inputs.read(HERE/"contract.json")
        before_sources = common.source_inventory()
        source_proof = checker.source_check(checker)
        binary,candidate = cold_root/"native-pair/a/native/heptatorch",cold_root/"native-pair/result.json"
        build = admission.bind(binary,candidate)
        reference = evidence/"domain-reference/observed"
        before_custody = launcher.reference_custody(evidence,reference,inputs)
        after_custody = launcher.reference_custody(evidence,reference,inputs,
                                                  "domain-reference-custody-after-aux.json")
        need(before_custody == after_custody,
             "the entire original actual-reference custody report is reproduced after both processes")
        private = {}
        for prefix in ("private-environment","private-dependencies"):
            before = inputs.json(evidence/(prefix+"-before.json"))
            after = inputs.json(evidence/(prefix+"-after.json"))
            after_aux = inputs.json(evidence/(prefix+"-after-aux.json"))
            need(before == after == after_aux,
                 "all original complete private interpreter/dependency predicates remain true after actual auxiliary work")
            private[prefix] = dict(report=after_aux,complete_before=admission.reference.identity(
                evidence/(prefix+"-before.json")),complete_after=admission.reference.identity(
                evidence/(prefix+"-after.json")),complete_after_aux=admission.reference.identity(
                evidence/(prefix+"-after-aux.json")))
        launch = inputs.json(suite/"report.json")
        need(launch["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-supervised.v1"
             and launch["status"] == "PASS_SUPERVISED_TYPED2877_ORIGINAL_AUXILIARY8"
             and launch["cold_root"] == str(cold_root) and launch["evidence_root"] == str(evidence)
             and launch["native_executed"] is True
             and launch["actual_reference_admitted"] is True
             and launch["native_executed_by_launcher"] is False
             and launch["Torch_executed_by_launcher"] is False
             and launch["explicit_activation_frames"] == 0
             and launch["all_eight_original_sessions_unactivated"] is True
             and launch["original_late_invalid_status"] == 7
             and launch["original2492_failure_reclassified"] is False
             and launch["complete_source_preflight"] == launch["complete_source_postflight"] == source_proof
             and launch["complete_original_reference_custody"] == before_custody
             and launch["all_inputs_unchanged"] is True,
             "whole actual two-process launcher, unchanged source and exact original error contract")
        binding.require_local(launch["build"],launch["post_execution_build"])
        binding.require_same_content(launch["build"],build)
        for path,fact in launch["complete_inputs"].items():
            inputs.read(Path(path),fact)
        need(launch["actual_launcher_code"] == common.actual_code(launcher,HERE/"launch.py",
                                                                 (HERE/"launch.py").read_bytes()),
             "the entire actually supervised launcher CodeType agrees with its complete physical source")
        planned = launcher.stages(binary,candidate,reference,suite)
        need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 2,
             "exactly the original native auxiliary process and complete pure replay")
        reports,processes = {},{}
        for (name,path,argv,timeout),stage in zip(planned,launch["stages"],strict=True):
            directory = suite/"processes"/name
            receipt = inputs.json(directory/"runner.json")
            result_path = suite/name/"report.json"
            result = inputs.json(result_path)
            command = [sys.executable,"-I","-S","-B",str(path),*argv]
            complete = admission.reference.completed(receipt,directory,inputs)
            result_identity = admission.reference.identity(result_path)
            need(stage["name"] == name and stage["status"] == "PASS"
                 and stage["argv"] == receipt["argv"] == command
                 and stage["timeout_seconds"] == receipt["timeout_seconds"] == timeout == 600
                 and stage["actual_pid"] == receipt["pid"]
                 and stage["receipt"] == stage["actual_runner_identity"] == complete
                 and stage["result"] == stage["actual_result_identity"] == result_identity
                 and stage["actual_runner"] == receipt and stage["actual_result"] == result
                 and stage["actual_status"] == result["status"] == launcher.STATUSES[name],
                 "whole actual entry, argv, PID, deadline, result and every process/EOF/cleanup field")
            binding.require_local(result["build"],result["post_execution_build"])
            binding.require_same_content(build,result["build"])
            reports[name],processes[name] = result,dict(receipt=receipt,receipt_identity=complete,
                                                       result_identity=result_identity)
        live,pure = reports["negative-native"],reports["negative-replay"]
        recipes = negative.domain_fixtures.cases()
        coverage = negative.domain_fixtures.coverage(recipes)
        observations,reference_proof = negative.domain_reader.read(reference,recipes)
        expected_census = negative.entry_census(negative)
        expected_observer = negative.domain_memory()[1]
        for name,result in reports.items():
            need(result["cases"] == 8 and result["population"] == recipes and result["coverage"] == coverage
                 and result["reference"] == reference_proof
                 and result["actual_predicates_before"] == result["actual_predicates_after"] == expected_census
                 and result["complete_current_domain_observer"] == expected_observer
                 and result["actual_image_functions"] == 2877
                 and result["actual_image_source"] == admission.SOURCE
                 and result["explicit_activation_frames"] == 0
                 and result["unchanged_v2_domain_sessions_unactivated"] is True
                 and result["native_executed_by_reader"] is False
                 and result["torch_executed"] is False and result["actual_Torch_compared"] is True
                 and result["original_late_invalid_status"] == 7
                 and result["original2492_failure_reclassified"] is False
                 and result["old_image_qualification_transferred"] is False
                 and result["full_pytorch_rewrite_complete"] is False,
                 "every full actual numerical/physical/reference result and honest bounded scope")
            need(result["rollback_frames"] == 208 and result["late_rollbacks"] == 128
                 and result["stale_permission_refusals"] == 48
                 and result["unsupported_domain_refusals"] == 32
                 and result["supported_forward_requests"] == 16
                 and result["original_inputs"] == result["nonuniform_companion_inputs"] == 4
                 and result["counts"]["backwards"] == result["counts"]["new_typed_backwards"] == 48
                 and result["counts"]["original221_backwards"] == 0
                 and result["counts"]["lifetime_phases"] == 128
                 and result["counts"]["actual_owner_byte_corruptions"] == 102
                 and result["counts"]["observer_corruption_phases"] == 2
                 and result["counts"]["tensors_retired"] == 64
                 and result["all_actual_raw16_values_strides_and_gradient_Versions_compared"] is True
                 and result["all_owned_rows_and_complete_descriptors_reclaimed"] is True
                 and result["all_actual_response_bytes_retained_without_projection"] is True,
                 "all original8/48/128/208 and102 actual complete Owner corruption controls per process")
        need(live["mode"] == "native" and pure["mode"] == "replay"
             and live["native_executed"] is True and pure["native_executed"] is False
             and live["verified_original_empty_initialize_completed"] is True
             and live["outcomes"] == pure["outcomes"]
             and live["sessions"] == pure["sessions"]
             and live["counts"] == pure["counts"]
             and all(live[key] == pure[key] for key in ("frames","owner_observations","rollback_frames")),
             "the whole original pure execution consumes every unchanged native request, response and Owner")
        need(len(live["outcomes"]) == len(live["sessions"]) == len(recipes) == len(observations) == 8,
             "no missing, duplicate or extra actual complete lifetime")
        whole_rows = []
        for row,outcome,session,observed in zip(recipes,live["outcomes"],live["sessions"],observations,strict=True):
            need(outcome["id"] == session["directory"] == row["id"]
                 and outcome["recipe"] == row and outcome["index"] == row["index"]
                 and outcome["category"] == row["category"] and outcome["status"] == "PASS"
                 and [phase["label"] for phase in outcome["phases"]] == negative.domain_fixtures.phase_names(row)
                 and outcome["actual_reference_row_sha256"] == negative.domain_program.digest(observed)
                 and outcome["counts"]["backwards"] == 6
                 and outcome["counts"]["lifetime_phases"] == 16
                 and session["rollback_frames"] == 26
                 and outcome["all_raw16_forward_VJP_physical_bytes_strides_and_Versions_compared"] is True
                 and outcome["all84_words_and_eight_tables_checked"] is True
                 and outcome["all_public_and_private_owners_reclaimed"] is True
                 and outcome["original_input_allocation_and_release_late_controls_preserved"] is True
                 and outcome["original_root202_and_seed147_stale_permissions_preserved"] is True,
                 "every complete original/companion recipe, sixteen phases, real values and exact lifetime")
            controls = [phase["actual_owner_byte_controls"] for phase in outcome["phases"]
                        if phase["actual_owner_byte_controls"] is not None]
            need([item["rejected"] for item in controls] == ([49,53] if row["index"] == 0 else []),
                 "the complete original two actual Owner corruption populations, without count substitution")
            whole_rows.append(dict(id=row["id"],full_outcome=outcome,full_session=session,
                                   actual_reference_row_sha256=negative.domain_program.digest(observed)))
        native_root,pure_root = suite/"negative-native",suite/"negative-replay"
        native_inventory = negative.inventory(native_root)
        need(native_inventory == pure["original_files"],
             "every complete native transport, Owner CAS block/manifest and source snapshot is unchanged after pure readback")
        for relative,fact in native_inventory.items():
            need(admission.reference.identity(native_root/relative) == fact,
                 "whole original native retained file: "+relative)
        pure_inventory = negative.inventory(pure_root)
        need(live["sources"] == pure["sources"] == build["complete_producers"],
             "the whole original and current source producer population is retained")
        for relative,fact in live["sources"].items():
            raw = inputs.read(ROOT/relative,fact)
            need(inputs.read(native_root/"producer"/relative,fact) == raw,
                 "every actual complete source snapshot equals its current producer")
        current = admission.bind(binary,candidate)
        binding.require_local(build,current)
        need(common.source_inventory() == before_sources
             and checker.source_check(checker) == source_proof
             and negative.entry_census(negative) == expected_census
             and negative.inventory(native_root) == native_inventory
             and negative.inventory(pure_root) == pure_inventory,
             "all current code, cold images, complete native/pure evidence and source gates remain unchanged")
        report.update(status="PASS_COMPLETE_TYPED2877_AUXILIARY8_NATIVE_AND_PURE_QUALIFICATION",
            actual_auxiliary_native_qualified=True,functions=2877,units=55,source=admission.SOURCE,
            actual_selected_native=build["binary"],complete_native_admission=build,
            complete_post_admission=current,complete_source_guard=source_proof,
            whole_original_reference_custody=before_custody,whole_after_auxiliary_reference_custody=after_custody,
            complete_after_auxiliary_private_installation=private,
            complete_original_reference_readback=reference_proof,complete_actual_processes=processes,
            complete_actual_native_report=live,complete_actual_pure_report=pure,
            complete_unchanged_native_inventory=native_inventory,complete_pure_inventory=pure_inventory,
            complete_original_trajectories=whole_rows,cases=8,original_inputs=4,nonuniform_companion_inputs=4,
            successful_typed_backward_calls=48,lifetime_phases=128,refused_frames=208,
            late_atomic_failures=128,stale_permission_refusals=48,original_domain_refusals=32,
            actual_owner_corruption_controls_each_process=102,total_actual_owner_corruption_controls=204,
            observer_corruption_phases_each_process=2,explicit_activation_frames=0,
            original_late_invalid_status=7,complete_Owner_CAS_and_EOF_consumed=True,
            all_complete_inputs_unchanged=True,complete_inputs=inputs.recheck(),
            scope="only the eight original noncontiguous auxiliary and companion lifetimes on this admitted image")
    except BaseException as exc:
        report.update(status="FAIL_COMPLETE_TYPED2877_AUXILIARY8_QUALIFICATION",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        with output.open("x") as stream:
            stream.write(common.canonical(report)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","functions","cases","successful_typed_backward_calls","lifetime_phases",
         "refused_frames","total_actual_owner_corruption_controls","public_qualification")}))


if __name__ == "__main__":
    main()
