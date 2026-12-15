#!/usr/bin/env python3
"""Read complete fresh Int32 and original Int64 records bound to one exact native image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("application","evidence","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    new=load(HERE/"native.py","int32_final_complete_native")
    i64=load(HERE/"i64.py","int32_final_original_i64")
    old,_,_,old_proof=i64.modules()
    need,identity=new.s.need,new.reader.identity
    source=load(HERE/"source_check.py","int32_final_source_inverses")
    source_proof=source.check()
    app,evidence=args.application.resolve(strict=True),args.evidence.resolve(strict=True)
    inputs={}
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True)
        actual=identity(path)
        if expected is not None:
            need(all(actual[k]==expected[k] for k in ("bytes","sha256")),"entire original input: "+str(path))
        previous=inputs.setdefault(str(path),actual)
        need(previous==actual,"every complete bound input stays unchanged")
        return path
    def read(path):
        return json.loads(bind(path).read_bytes())
    def inventory(directory,replay_directory,report):
        path=replay_directory/"input-inventory.json"
        rows=read(path)
        need(identity(path)["sha256"]==report["input_inventory_sha256"]
             and len(rows)==report["complete_files_read"],"entire pure-reader inventory")
        declared={row["path"] for row in rows}
        actual=set()
        for path in directory.rglob("*"):
            need(not path.is_symlink(),"ordinary original retained evidence")
            if path.is_file():
                actual.add(path.relative_to(directory).as_posix())
        need(len(declared)==len(rows) and declared==actual,"every entire retained evidence file")
        for row in rows:
            path=(directory/row["path"]).resolve(strict=True)
            need(path.is_relative_to(directory),"bounded retained evidence path")
            bind(path,row)
    build=new.bind(app/"native-first/heptatorch",app/"native-first/build.json")
    need(old.bind(app/"native-first/heptatorch",app/"native-first/build.json")==build,
         "all original Int64 and new Int32 predicates use one exact source and executable")
    before,after=read(evidence/"build-before.json"),read(evidence/"build-after.json")
    need(before==after and after["status"]=="PASS_COMPLETE_INT32_INDICES_BUILD_RECORD_RECHECK"
         and after["source_sha256"]==build["source_sha256"]
         and after["native_sha256"]==build["native_sha256"]
         and after["source_inverse_regenerated"] and not after["original_reports_modified"]
         and after["parent_mode"]=="reconstructed_and_cold_built_2313"
         and after["counts"]==dict(native_products=266,native_processes=86,coordinator_processes=5),
         "entire original ancestor and both complete new cold products unchanged")
    need(after["parent_result"]["status"]=="PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK"
         and after["parent_result"]["source_sha256"]==
             "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"
         and after["parent_result"]["native_sha256"]==
             "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9",
         "full original I64 ancestor is independently rebound, not relabeled")
    for path,fact in after["inputs"].items():
        bind(path,fact)
    refs,populations,resources=[],{},{}
    for label,module,total,actual_total,successful,status,replay_status,resource_status,resource_replay_status in (
        ("int32",new,1404,1354,1392,"PASS_NATIVE_INT32_INDICES_DECLARED_POPULATION",
         "PASS_COMPLETE_INT32_INDICES_RAW_REPLAY","PASS_NATIVE_INT32_INDICES_ALLOCATION_RECOVERY",
         "PASS_COMPLETE_INT32_INDICES_RESOURCE_REPLAY"),
        ("i64",old,1368,1318,1356,"PASS_NATIVE_TRIANGLE_INDICES_DECLARED_POPULATION",
         "PASS_COMPLETE_TRIANGLE_INDICES_RAW_REPLAY","PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY",
         "PASS_COMPLETE_TRIANGLE_INDICES_RESOURCE_REPLAY"),
    ):
        ref_dir=evidence/(label+"-reference")
        recipes=module.cases.cases()
        reference_rows,reference=module.reader.read(ref_dir,recipes)
        ref_report=read(ref_dir/"report.json")
        need(len(recipes)==len(reference_rows)==actual_total
             and reference["counts"]==dict(success=actual_total-8,error=8),
             "every complete fresh actual-Torch input and unchanged negative-dimension population")
        actual=read(evidence/(label+"-native")/"report.json")
        replay=read(evidence/(label+"-replay")/"report.json")
        sessions=(total+31)//32
        expected_counts=dict(cases=total,successes=successful,argument_refusals=12,
            actual_reference_cases=actual_total,mathematical_boundary_cases=50,
            frames=successful*6+12+sessions*4+14,
            owner_observations=successful*7+12*3+sessions*4+23,
            rollback_frames=successful+12+sessions+9)
        need(actual["status"]==status and actual["native_executed"]
             and actual["actual_torch_comparison"] and actual["reference"]==reference
             and actual["build"]==replay["build"]==build
             and all(actual[k]==v for k,v in expected_counts.items()),
             "every complete actual native case and independently counted observation")
        need(replay["status"]==replay_status
             and not replay["actual_native_execution_in_this_reader"]
             and not replay["torch_execution_in_this_reader"]
             and all(replay[k]==actual[k] for k in
                 ("cases","actual_reference_cases","mathematical_boundary_cases","frames",
                  "owner_observations","rollback_frames","population_sha256"))
             and replay["original_report_sha256"]==
                 identity(evidence/(label+"-native")/"report.json")["sha256"]
             and replay["complete_owner_bytes_read"]>0,
             "complete original transport/Owner replay over this actual native execution")
        inventory(evidence/(label+"-native"),evidence/(label+"-replay"),replay)
        native_resource=read(evidence/(label+"-resource-native")/"report.json")
        pure_resource=read(evidence/(label+"-resource-replay")/"report.json")
        counts=dict(actual_allocation_failures=6,successful_prefix_rollbacks=2,
                    mutating_prefix_rollbacks=2,same_process_recoveries=2,stale_handle_refusals=2)
        need(native_resource["status"]==resource_status and pure_resource["status"]==resource_replay_status
             and native_resource["build"]==pure_resource["build"]==build
             and native_resource["counts"]==pure_resource["counts"]==counts
             and native_resource["cases"]==pure_resource["cases"]==2
             and native_resource["actual_child_address_limit_bytes"]==20971520
             and native_resource["native_executed"] and not pure_resource["native_executed"]
             and not native_resource["torch_executed"] and not pure_resource["torch_executed"],
             "both complete real memory-refusal/recovery sessions and pure readback")
        need(pure_resource["original_report_sha256"]==
             identity(evidence/(label+"-resource-native")/"report.json")["sha256"]
             and all(native_resource[k]==pure_resource[k]
                     for k in ("frames","owner_observations","rollback_frames","population_sha256")),
             "resource reader bound the entire original execution")
        inventory(evidence/(label+"-resource-native"),evidence/(label+"-resource-replay"),pure_resource)
        bind(ref_dir/"report.json",reference["reference_report"])
        bind(ref_dir/"cases.jsonl.gz",ref_report["observations"])
        for name,fact in ref_report["artifacts"].items():
            path=(ref_dir/name).resolve(strict=True)
            need(path.is_relative_to(ref_dir),"bounded actual-reference artifact")
            bind(path,fact)
        for path,fact in ref_report["sources_before"].items():
            bind(new.ROOT/path,fact)
            need(ref_report["sources_after"][path]==fact,"complete actual-reference producer unchanged")
        refs.append(dict(label=label,cases=actual_total,process=ref_report["process"],
                         report=identity(ref_dir/"report.json"),observations=ref_report["observations"]))
        populations[label]=dict(native_status=actual["status"],replay_status=replay["status"],
            **expected_counts,complete_owner_bytes_read=replay["complete_owner_bytes_read"],
            complete_retained_files=replay["complete_files_read"])
        resources[label]=dict(native_status=native_resource["status"],replay_status=pure_resource["status"],
            counts=counts,cases=2,complete_owner_bytes_read=pure_resource["complete_owner_bytes_read"])
    for entry,directory in (("native","i64-native"),("replay","i64-replay"),
                            ("resource-native","i64-resource-native"),("resource-replay","i64-resource-replay")):
        admitted=read(evidence/directory/"i64-entry-admission.json")
        need(admitted["status"]=="PASS_COMPLETE_ORIGINAL_I64_ENTRY_ON_EXACT2320"
             and admitted["entry"]==entry and admitted["complete_source_derivation"]==old_proof
             and admitted["adapter"]==identity(HERE/"i64.py"),
             "complete unmodified Int64 numerical/resource producer with explicit exact-image binding")
    control=read(evidence/"int32-resource-counts-control/report.json")
    need(control["status"]=="PASS_CHANGED_COUNT_REJECTED" and control["exit_code"]!=0
         and control["original_value"]==6 and control["changed_value"]==5
         and control["original_evidence_unchanged"] and not control["native_executed"]
         and not control["torch_executed"],"pure reader rejects a false resource count")
    bind(evidence/"int32-resource-native/report.json",control["original_report"])
    bind(evidence/"int32-resource-counts-control/mutated-copy/report.json",control["mutated_report"])
    for stream in ("stdout","stderr"):
        bind(evidence/"int32-resource-counts-control"/(stream+".bin"),control[stream])
    bind(HERE/"resources.py",control["verifier"])
    bind(HERE/"counts_control.py",control["controller"])
    environment_before=read(evidence/"private-environment-before.json")
    environment_after=read(evidence/"private-environment-after.json")
    expected_private=dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        all_private_inodes_unique=True,all_regular_files=True,all_single_link=True,
        complete_wheel_member_bytes_and_modes_verified=True,
        original_immutable_member_and_installed_mode_predicates_used=True,
        public_installation_not_reused=True,wheel_members=12567)
    need(environment_before==environment_after
         and all(environment_after.get(k)==v for k,v in expected_private.items()),
         "complete private copied interpreter unchanged around all actual reference execution")
    manifest=bind(evidence/"private-copy-manifest.json")
    need(identity(manifest)["sha256"]==environment_after["copied_manifest_sha256"],
         "complete original private interpreter copy manifest")
    dependencies_before=read(evidence/"private-dependencies-before.json")
    dependencies_after=read(evidence/"private-dependencies-after.json")
    need(dependencies_before==dependencies_after
         and dependencies_after["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
         and dependencies_after["reference_import_executed"]
         and dependencies_after["torch_git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and dependencies_after["torch_version"]=="2.15.0+cpu"
         and dependencies_after["torch_numpy_interoperability"],"every dependency and actual import unchanged")
    plan=bind(evidence/"complete-reference-dependencies.json")
    need(identity(plan)["sha256"]==dependencies_after["plan_sha256"],"complete original dependency plan")
    need(all(row["process"]["executable"]==environment_after["python"]
             and row["process"]["prefix"]==environment_after["prefix"] for row in refs)
         and refs[0]["process"]["python"]==refs[1]["process"]["python"],
         "both actual reference populations executed in this same complete private interpreter")
    need(read(evidence/"source-preflight.json")==source_proof,
         "complete preflight producer inverses and original input population unchanged")
    bind(HERE/"qualification.py")
    for path,fact in inputs.items():
        need(identity(path)==fact,"every entire final qualification input unchanged")
    result=dict(schema="heptatorch.triidx32.complete-qualification.v1",
        status="PASS_COMPLETE_INT32_AND_ORIGINAL_I64_SAME_IMAGE",
        build=build,complete_source_inverses=source_proof,
        numerical_cases=2772,actual_reference_cases=2672,mathematical_cases=100,
        populations=populations,resources=resources,resource_count_control=control["status"],
        private_reference=dict(references=refs,copied_manifest=identity(manifest),
                               dependency_plan=identity(plan),immutable_wheel_members=12567),
        complete_original_i64_numerical_and_resource_population_preserved=True,
        complete_original_ancestor_and_new_two_cold_builds_rechecked=True,
        full_inputs=inputs,complete_files_bound=len(inputs),
        original_reports_modified=False,all_complete_inputs_unchanged=True,
        native_executed_by_this_reader=False,Torch_executed_by_this_reader=False,
        general_Int32_arithmetic_qualified=False,general_Int32_logical_qualified=False,
        native_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items()
                     if k not in ("full_inputs","complete_source_inverses","private_reference")},sort_keys=True))


if __name__=="__main__":
    main()
