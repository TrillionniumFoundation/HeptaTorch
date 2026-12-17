#!/usr/bin/env python3
"""Pure final binding of all sixteen original first-session cases to the complete3104 fresh reference."""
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
if hashlib.sha256(_raw).hexdigest() != "87086da566a5f2af97c79d8b191a179252bddc94b50b5a5b89c09dbf049dbee1":
    raise AssertionError("whole auxiliary common source")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_qualification_common",_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during qualification import")
need = common.need


core_native = common.load(HERE/"native.py","typed2877_case12_qualified_native_source",
    "c9b39e8e221b40dd61cdd74edccc5d1a71c2abf0c243710e527bdca7dc008805")
program = core_native.program
admission = core_native.admission
identity, canonical = core_native.identity, core_native.canonical


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no redirected numerical or physical evidence path")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result

def bind_stream(path, expected, inputs):
    path = Path(path).resolve(strict=True)
    actual = identity(path)
    need(actual == expected and (str(path) not in inputs.rows or inputs.rows[str(path)] == actual),
         "all streamed file bytes and every repeated original identity match")
    inputs.rows[str(path)] = actual
    return actual

def bind_inventory(root, expected, inputs):
    actual = inventory(root)
    need(actual == expected, "every original replayed file and full input census still match")
    for name, fact in expected.items():
        path = (root / name).resolve(strict=True)
        need(path.is_relative_to(root), "bounded entire evidence path")
        bind_stream(path, fact, inputs)
    return dict(files=len(actual), bytes=sum(row["bytes"] for row in actual.values()),
                complete_inventory_sha256=admission.sha(canonical(actual).encode()))

def final_case_stream(directory, recipes, actual_rows, report):
    path = directory / "cases.jsonl"
    before = identity(path)
    total = collections.Counter()
    with path.open("rb") as stream:
        for index, (row, observed) in enumerate(zip(recipes, actual_rows, strict=True)):
            raw = stream.readline()
            need(raw and raw.endswith(b"\n"), "one complete retained original native result per actual reference")
            value = json.loads(raw)
            need(raw == (canonical(value) + "\n").encode()
                 and value["id"] == row["id"] and value["index"] == index
                 and value["session"] == "batch-" + format(index // 16, "04d")
                 and value["recipe_sha256"] == program.fixtures.digest(row)
                 and value["actual_reference_row_sha256"] == program.digest(observed)
                 and value["status"] == "PASS",
                 "full canonical native result and exact fresh actual reference row identity")
            need([phase["label"] for phase in value["phases"]] == program.fixtures.phase_names(row)
                 and len(value["phases"]) == 16
                 and value["all84_descriptor_words_and_all8_tables_checked"] is True
                 and value["all_public_and_private_tensor_owners_reclaimed"] is True
                 and value["all_actual_response_bytes_retained_without_projection"] is True,
                 "every original complete physical lifetime and actual public response obligation")
            total.update(value["counts"])
        need(stream.read() == b"", "no omitted or extra original native result")
    need(identity(path) == before and dict(sorted(total.items())) == report["counts"],
         "entire result bytes and all original count denominators match")
    return before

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
    report = dict(schema="heptatorch.scoped-main-typed-triangle.case12-qualification.v1",
        status="RUNNING",native_executed_by_reader=False,Torch_executed_by_reader=False,
        old_native_qualification_transferred=False,original2492_failure_reclassified=False,
        complete_3104_qualified=False,resource12_qualified=False,auxiliary8_qualified=False,
        historical2492_prestate_identity_claimed=False,
        source_model_fresh_single_case_is_not_native_session_prestate=True,
        whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False,
        public_qualification="HOLD")
    try:
        contract = json.loads((HERE/"contract.json").read_bytes())
        def module(name):
            return common.load(HERE/(name+".py"),"typed2877_case12_final_actual_"+name,
                               contract["local_inputs"][name+".py"])
        binding,replay,launcher,checker,plan = [module(name) for name in
            ("binding","replay","launch","check","plan")]
        inputs = admission.reference.Inputs()
        inputs.read(HERE/"contract.json")
        before_sources = common.source_inventory()
        source_proof = checker.source_check(checker)
        binary,candidate = cold_root/"native-pair/a/native/heptatorch",cold_root/"native-pair/result.json"
        build = admission.bind(binary,candidate)
        reference = evidence/"typed-reference/observed"
        before_custody = launcher.reference_custody(evidence,reference,inputs)
        after_custody = launcher.reference_custody(evidence,reference,inputs,
                                                  "typed-reference-custody-after-session.json")
        need(before_custody == after_custody,
             "entire original3104 reference,7200 budget and private custody reproduced after both processes")
        private = {}
        for prefix in ("private-environment","private-dependencies"):
            before = inputs.json(evidence/(prefix+"-before.json"))
            after = inputs.json(evidence/(prefix+"-after.json"))
            after_session = inputs.json(evidence/(prefix+"-after-session.json"))
            need(before == after == after_session,
                 "every complete private interpreter and dependency remains unchanged after the original first session")
            private[prefix] = dict(report=after_session,
                complete_before=identity(evidence/(prefix+"-before.json")),
                complete_after=identity(evidence/(prefix+"-after.json")),
                complete_after_session=identity(evidence/(prefix+"-after-session.json")))
        launch = inputs.json(suite/"report.json")
        need(launch["schema"] == "heptatorch.scoped-main-typed-triangle.case12-supervised.v1"
             and launch["status"] == "PASS_SUPERVISED_TYPED2877_ORIGINAL_SESSION0"
             and launch["cold_root"] == str(cold_root) and launch["evidence_root"] == str(evidence)
             and launch["native_executed"] is True and launch["actual_reference_admitted"] is True
             and launch["native_executed_by_launcher"] is False
             and launch["Torch_executed_by_launcher"] is False
             and launch["explicit_activation_frames"] == 1
             and launch["complete_original_session0_preserved"] is True
             and launch["target_case_index"] == 12
             and launch["original2492_failure_reclassified"] is False
             and launch["complete_source_preflight"] == launch["complete_source_postflight"] == source_proof
             and launch["complete_original_reference_custody"] == before_custody
             and launch["all_inputs_unchanged"] is True,
             "whole actual two-process launcher, first-session inputs and separately visible225 activation")
        binding.require_local(launch["build"],launch["post_execution_build"])
        binding.require_same_content(launch["build"],build)
        for path,fact in launch["complete_inputs"].items():
            inputs.read(Path(path),fact)
        need(launch["actual_launcher_code"] == common.actual_code(launcher,HERE/"launch.py",
                                                                 (HERE/"launch.py").read_bytes()),
             "the entire actually supervised launcher CodeType equals complete physical source")
        planned = launcher.stages(binary,candidate,reference,suite)
        need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 2,
             "exactly the first-session native process and its independent complete pure replay")
        reports,processes = {},{}
        for (name,path,argv,timeout),stage in zip(planned,launch["stages"],strict=True):
            directory = suite/"processes"/name
            receipt = inputs.json(directory/"runner.json")
            result_path = suite/name/"report.json"
            result = inputs.json(result_path)
            command = [sys.executable,"-I","-S","-B",str(path),*argv]
            complete = admission.reference.completed(receipt,directory,inputs)
            result_identity = identity(result_path)
            need(stage["name"] == name and stage["status"] == "PASS"
                 and stage["argv"] == receipt["argv"] == command
                 and stage["timeout_seconds"] == receipt["timeout_seconds"] == timeout == 7200
                 and stage["actual_pid"] == receipt["pid"]
                 and stage["receipt"] == stage["actual_runner_identity"] == complete
                 and stage["result"] == stage["actual_result_identity"] == result_identity
                 and stage["actual_runner"] == receipt and stage["actual_result"] == result
                 and stage["actual_status"] == result["status"] == launcher.STATUSES[name],
                 "whole actual entry, argv, PID, original7200 deadline, result and both EOF/cleanup fields")
            post_key = "post_execution_build" if name == "native" else "post_readback_build"
            binding.require_local(result["build"],result[post_key])
            binding.require_same_content(build,result["build"])
            reports[name],processes[name] = result,dict(receipt=receipt,receipt_identity=complete,
                                                       result_identity=result_identity)
        live,pure = reports["native"],reports["replay"]
        recipes = program.fixtures.cases()
        selection = plan.select(recipes,0)
        selected = selection["selected"]
        observations,reference_proof = program.reader.read(reference,recipes)
        need(len(recipes) == len(observations) == 3104
             and reference_proof == before_custody["complete_original_private_custody"]["reference"]
             and selected["indices"] == list(range(16)) and selected["session_names"] == ["batch-0000"],
             "one complete original sixteen-case session and the entire independently collected3104 reference")
        census = program.predicate_census(program)
        entry = replay.expected_entry(HERE/"native.py")
        need(live["actual_predicates_before"] == live["actual_predicates_after"] == pure["actual_predicates"] == census
             and live["actual_entry_predicates_before"] == live["actual_entry_predicates_after"] ==
                 pure["original_native_entry_predicates"] == entry,
             "all original numerical/observer predicates and actual entry CodeTypes retained")
        for result in reports.values():
            need(result["cases"] == 16 and result["session_index"] == 0
                 and result["complete_session_partition"] == selection
                 and result["reference"] == reference_proof
                 and result["population_sha256"] == program.fixtures.digest(recipes)
                 and result["coverage"] == program.fixtures.coverage(recipes)
                 and result["explicit_activation_frames"] == 1
                 and result["activation_record"] == list(plan.ACTIVATION)
                 and result["activation_frames_in_original_numerical_counters"] is False
                 and result["all3104_reference_rows_read_in_original_order_through_EOF"] is True
                 and result["complete_original_3104_execution_claimed_by_this_session"] is False
                 and result["complete3104_native_qualification"] is False
                 and result["original_complete_session0_preserved"] is True
                 and result["production_functions"] == 2877
                 and result["production_source_sha256"] == admission.SOURCE["sha256"]
                 and result["target_case_index"] == 12
                 and result["historical2492_prestate_identity_claimed"] is False
                 and result["actual_Torch_compared"] is True,
                 "same actual image, entire original reference and explicit limited native population")
            plan.require_counts(result["counts"],0,result["cases"],len(result["sessions"]))
        need(live["native_executed"] is True
             and live["verified_original_empty_initialize_completed"] is True
             and live["torch_executed_by_this_process"] is False
             and pure["native_executed_by_reader"] is False
             and pure["actual_Torch_executed_by_reader"] is False
             and pure["all_complete_original_frames_and_Owners_consumed"] is True
             and pure["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
             and pure["original_evidence_modified"] is False
             and live["counts"] == pure["counts"]
             and all(live[key] == pure[key] for key in ("frames","owner_observations","rollback_frames")),
             "whole original pure execution covers every actual native frame, Owner, value and control")
        need([row["directory"] for row in live["sessions"]] ==
             [row["directory"] for row in pure["sessions"]] == ["batch-0000"],
             "one full original process lifetime with all sixteen cases in order")
        a,b = live["sessions"][0],pure["sessions"][0]
        need(all(a[key] == b[key] for key in ("directory","frames","owner_observations","rollback_frames",
                                             "explicit_activation","explicit_activation_frames"))
             and a["explicit_activation_frames"] == 1
             and a["explicit_activation"]["actual_response_value"] == 225
             and a["owner_storage"]["cumulative_raw_bytes"] == b["complete_owner_bytes_read"] ==
                 pure["complete_owner_bytes_read"]
             and a["owner_storage"]["unique_owners"] == b["unique_owners"]
             and a["owner_storage"]["unique_blocks"] == b["unique_blocks"],
             "exact full initialization, activation, owner/CAS accounting and per-session replay fields")
        native_root,pure_root = suite/"native",suite/"replay"
        cases_identity = final_case_stream(native_root,recipes[:16],
            plan.selected_rows(observations,recipes,0),live)
        with (native_root/"cases.jsonl").open("rb") as stream:
            whole_rows = [json.loads(raw) for raw in stream]
        need(len(whole_rows) == 16 and [row["index"] for row in whole_rows] == list(range(16))
             and whole_rows[12]["id"] == "typed-triangle-0012-rank-5-r5-legacy218-1",
             "all complete prior cases0..11, exact case12 and subsequent cases13..15 retained")
        for row in whole_rows:
            controls = [p["actual_owner_byte_controls"] for p in row["phases"]
                        if p["actual_owner_byte_controls"] is not None]
            need([item["rejected"] for item in controls] == ([49,53] if row["index"] == 0 else []),
                 "all original102 actual Owner corruption controls in both complete executions")
        native_inventory = bind_inventory(native_root,pure["original_inventory"],inputs)
        need(pure["original_report"] == identity(native_root/"report.json")
             and pure["complete_original_files"] == len(pure["original_inventory"])
             and pure["complete_original_bytes"] == sum(x["bytes"] for x in pure["original_inventory"].values())
             and pure["complete_original_native_physical_build"] == live["build"]
             and pure["complete_original_native_post_physical_build"] == live["post_execution_build"],
             "whole actual native report and every original file remain bound to the complete pure reader")
        pure_inventory = inventory(pure_root)
        for relative,fact in pure_inventory.items():
            bind_stream(pure_root/relative,fact,inputs)
        need(live["sources"] == build["complete_producers"],
             "complete original and current source population retained by the actual native producer")
        for relative,fact in live["sources"].items():
            raw = inputs.read(ROOT/relative,fact)
            need(inputs.read(native_root/"producer"/relative,fact) == raw,
                 "every full actual source snapshot equals its current producer")
        current = admission.bind(binary,candidate)
        binding.require_local(build,current)
        need(common.source_inventory() == before_sources
             and checker.source_check(checker) == source_proof
             and program.predicate_census(program) == census
             and launcher.reference_custody(evidence,reference,inputs) == before_custody
             and inventory(native_root) == pure["original_inventory"]
             and inventory(pure_root) == pure_inventory,
             "all actual source, cold/reference bytes and native/pure evidence remain unchanged")
        report.update(status="PASS_COMPLETE_TYPED2877_ORIGINAL_SESSION0_NATIVE_AND_PURE",
            actual_first_original_session_qualified=True,functions=2877,units=55,source=admission.SOURCE,
            actual_selected_native=build["binary"],complete_native_admission=build,
            complete_post_admission=current,complete_source_guard=source_proof,
            whole_original_reference_custody=before_custody,whole_after_session_reference_custody=after_custody,
            complete_after_session_private_installation=private,complete_original_reference_readback=reference_proof,
            complete_actual_processes=processes,complete_actual_native_report=live,
            complete_actual_pure_report=pure,complete_native_inventory=native_inventory,
            complete_pure_inventory=pure_inventory,complete_original_case_results=whole_rows,
            complete_case_stream=cases_identity,complete_original_session_selection=selection,
            cases=16,sessions=1,reference_cases=3104,reference_backwards=24832,reference_phases=49664,
            successful_backward_calls=128,typed_backward_calls=96,original221_backward_calls=32,
            lifetime_phases=256,extra_format_controls=15,old_domain_refusals=32,
            original217_format_refusals=16,actual_owner_corruption_controls_each_process=102,
            total_actual_owner_corruption_controls=204,observer_corruption_phases_each_process=2,
            explicit_activation_frames=1,activation_record=list(plan.ACTIVATION),
            target_case_index=12,complete_Owner_CAS_and_EOF_consumed=True,
            native_frames=live["frames"],native_owner_observations=live["owner_observations"],
            native_rollback_frames=live["rollback_frames"],complete_inputs=inputs.recheck(),
            all_complete_inputs_unchanged=True,
            scope="only the complete original sixteen-case first session on this admitted typed2877 image")
    except BaseException as exc:
        report.update(status="FAIL_COMPLETE_TYPED2877_ORIGINAL_SESSION0_QUALIFICATION",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        with output.open("x") as stream:
            stream.write(common.canonical(report)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","functions","cases","successful_backward_calls","lifetime_phases",
         "native_rollback_frames","total_actual_owner_corruption_controls","public_qualification")}))



if __name__ == "__main__":
    main()
