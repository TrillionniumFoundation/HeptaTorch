#!/usr/bin/env python3
"""Join all complete2398 positive, raw-reader and isolated-corruption records."""
import argparse
import hashlib
import json
from pathlib import Path

SOURCE="99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d"
NATIVE="28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95"
PLANS=(
    ("original2088",("native2088-v1","replay2088-v1","negative2088-v1"),2088,
     "0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a",6,(58635,85664,22993)),
    ("layout112",("layout112-native-v1","layout112-replay-v1","layout112-negative-v1"),112,
     "6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41",6,(3248,4592,1232)),
    ("version60",("version60-native-v1","version60-replay-v1","version60-negative-v1"),60,
     "7e67d89136d72cbc2bf41e80ccbade5ee49cc107c706d5009f8b7a9309e2c499",7,(1980,3180,720)))


def need(value,message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    raw=Path(path).read_bytes()
    return json.loads(raw),dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def process(root,name):
    result,pin=read(root/(name+".process.json"))
    need(result["exit_code"]==0 and result["stdout_EOF"] is True and result["stderr_EOF"] is True
         and result["timed_out"] is False,"whole original process actually completed "+name)
    for channel in ("stdout","stderr"):
        need(identity(root/(name+"."+channel))==result[channel],"entire original process stream "+name)
    need(result["stderr"]["bytes"]==0,"empty successful original process stderr")
    producer=result["producer"]
    need(identity(producer["path"])=={key:producer[key] for key in ("bytes","sha256")},"complete executed capture source")
    return dict(record=pin,**result)


def group(root,key,names,count,population,prefix,totals):
    reports,records,captures={},{},{}
    for name in names:
        value,pin=read(root/name/"report.json")
        records[name]=value
        reports[name]=dict(path=str(root/name/"report.json"),**pin)
        captures[name]=process(root,name)
    native,pure,negative=(records[name] for name in names)
    if key=="original2088":
        statuses=("PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088","PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK",
                  "PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED")
    else:
        statuses=("PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED","PASS_COMPLETE_STRIDED2398_TARGETED_RAW_READBACK",
                  "PASS_STRIDED2398_TARGETED_CHANGED_CASE_AND_COUNT_REJECTED")
        need(native["population"]==pure["population"]==negative["population"]==key,"exact targeted population identity")
    need(tuple(result["status"] for result in (native,pure,negative))==statuses,"all three complete group gates")
    expected=dict(cases=count,forward_success=count,backward_success=4*count,gradient_clear=count,
                  prefix_rollbacks=prefix*count,stale_refusals=5*count,actual_mismatches=0)
    need(native["counts"]==pure["counts"]==expected and native["population_sha256"]==pure["population_sha256"]==population,
         "all fixed population denominators and exact actual results")
    build=native["build"]
    need(build==native["post_execution_build"]==pure["build"]==negative["build"]
         and build["functions"]==2398 and build["source_sha256"]==SOURCE and build["native_sha256"]==NATIVE,
         "same complete successor source, native ELF and both cold builds")
    need(native["reference"]==pure["reference"]==negative["reference"]
         and native["reference"]["counts"]==dict(success=count,error=0,backward_success=4*count,backward_error=0),
         "same full original actual Torch observations")
    need(native["native_executed"] is True and native["actual_torch_executed_this_run"] is False
         and pure["native_executed_by_reader"] is False and pure["torch_executed_by_reader"] is False
         and pure["original_evidence_modified"] is False and negative["native_executed"] is False
         and negative["torch_executed"] is False and negative["comparator_source_changed"] is False,
         "actual native execution and independent pure-reader boundaries")
    native_pin=identity(root/names[0]/"report.json")
    need(pure["original_report"]==negative["original_native_report"]==native_pin,
         "every reader binds the unchanged whole native report")
    need(identity(root/names[0]/"cases.jsonl.gz")==native["complete_cases"],"all compressed native observations")
    inventory=pure["original_inventory"]
    need(inventory==negative["original_inventory"] and len(inventory)==pure["complete_original_files"]
         and sum(value["bytes"] for value in inventory.values())==pure["complete_original_bytes"],
         "complete original native file census shared by all readers")
    for field,value in zip(("frames","owner_observations","rollback_frames"),totals):
        need(native[field]==pure[field]==value and sum(row[field] for row in native["sessions"])==value,
             "every complete raw "+field)
    for session in native["sessions"]:
        need(session["exit_code"]==0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
             "every original own-child native process actually terminated")
    expected_reasons=(
        "every original full Owner graph, numerical and identity observation replays exactly" if key=="original2088"
        else "every complete original numerical and Owner observation replays exactly",
        "complete fixed population and report counters before any raw replay" if key=="original2088"
        else "all fixed report counters before raw replay")
    controls=[]
    need(len(negative["controls"])==2,"both independent corruption controls")
    for control,label,changed,reason in zip(negative["controls"],
        ("changed-case-observation","changed-report-count"),
        ({"cases.jsonl.gz","report.json"},{"report.json"}),expected_reasons):
        expected_status="PASS_CHANGED_EVIDENCE_REJECTED" if key=="original2088" else "PASS_CHANGED_TARGETED_EVIDENCE_REJECTED"
        need(control["control"]==label and control["status"]==expected_status
             and control["exit_code"]==1 and control["stdout_EOF"] is True and control["stderr_EOF"] is True
             and control["expected_reason"]==reason,"actual unchanged reader rejected precisely the intended mutation")
        private=control["private_inventory"]
        need(set(private)==set(inventory) and {name for name in inventory if private[name]!=inventory[name]}==changed
             and set(control["changed_files"])==changed and control["unchanged_files"]==len(inventory)-len(changed),
             "every private source hash preserved except the intended changed files")
        directory=root/names[2]/label
        for channel in ("stdout","stderr"):
            need(identity(directory/(channel+".bin"))==control[channel],"entire negative reader process stream")
        need(reason in (directory/"stderr.bin").read_text()
             and not (directory/"rejected-reader-output/report.json").exists(),"declared rejection and no success report")
        controls.append({field:control[field] for field in ("control","status","changed_files","unchanged_files",
            "expected_reason","argv","exit_code","stdout_EOF","stderr_EOF","stdout","stderr")})
    need(negative["original_evidence_unchanged"] is True,"all native originals preserved by negative controls")
    for report in (pure,negative):
        for path,pin in report["reader_sources"].items():
            need(identity(path)==pin,"every complete unchanged raw-reader input")
    repo=root.parents[1]/"HeptaTorch"
    for relative,pin in native["sources"].items():
        need(identity(repo/relative)==pin and identity(root/names[0]/"producer"/relative)==pin,
             "every original native producer and executed source snapshot")
    result=dict(status="PASS_COMPLETE_NATIVE_PURE_AND_TWO_INDEPENDENT_NEGATIVES",cases=count,
        population_sha256=population,counts=expected,reports=reports,process_captures=captures,
        native_processes=len(native["sessions"]),frames=totals[0],owner_observations=totals[1],rollback_frames=totals[2],
        complete_original_files=len(inventory),complete_original_physical_bytes=pure["complete_original_bytes"],
        complete_owner_logical_bytes_read=pure["complete_owner_bytes_read"],reference=native["reference"],
        negative_controls=controls,original_predicates_changed=False)
    return result,build


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    root=args.work.resolve(strict=True)
    need(not args.output.exists(),"fresh complete qualification output")
    producer=identity(__file__)
    populations={};build=None
    for key,names,count,population,prefix,totals in PLANS:
        result,current=group(root,key,names,count,population,prefix,totals)
        need(build is None or current==build,"all three populations actually used one complete image and source")
        build=current
        populations[key]=result
    proof=build["complete_build_proof"]
    final,final_pin=read(root/"post-qualification-recheck.json")
    need(proof==final and proof["status"]=="PASS_COMPLETE_STRIDED_AUTOGRAD_FIX_BUILD_RECORD_RECHECK"
         and proof["source_inverse_regenerated"] is True and proof["counts"]==dict(
             native_products=272,native_processes=88,coordinator_processes=4)
         and proof["parent_mode"]=="provided_exact_2394","same complete final source and product proof")
    need(proof["complete_files_rechecked"]==len(proof["inputs"])
         and proof["complete_reports_rechecked"]==len(proof["reports"]),"all complete dynamic input and report populations")
    for path,pin in proof["inputs"].items():
        need(identity(path)==pin,"every whole final bound source and product")
    need(identity(root/"paired2398-v1/report.json")==build["paired_build_report"],"same entire paired cold build record")
    actual_path=root/"reference-publication-v1/reference-qualification.json"
    actual,actual_pin=read(actual_path)
    need(actual["status"]=="PASS_COMPLETE_LAYOUT112_AND_VERSION60_ACTUAL_REFERENCE_BINDINGS"
         and actual["original_populations_changed"] is False,"full fresh actual reference and private custody binding")
    for key in ("layout112","version60"):
        need(actual["populations"][key]["complete_actual_reader"]==populations[key]["reference"],
             "native successor used precisely the unchanged full original actual oracle")
    source_inverse_path=root/"replay2088-v1/whole-source-inverse.json"
    negative_inverse_path=root/"negative2088-v1/whole-source-inverse.json"
    for path in (source_inverse_path,negative_inverse_path):
        inverse,_=read(path)
        need(inverse["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_UNCHANGED" and inverse["source_edits"]==0
             and inverse["complete_original_inverse"] is True and inverse["original_predicates_changed"] is False,
             "whole original2088 pure and negative functions are unchanged")
    need(identity(__file__)==producer,"whole qualification producer unchanged")
    result=dict(schema="heptatorch.strided2398.complete-local-qualification.v1",
        status="PASS_NATIVE_ACTUAL2260_COMPLETE_RAW_AND_SIX_NEGATIVE_CONTROLS",producer=producer,
        source=dict(functions=2398,sha256=SOURCE),native_sha256=NATIVE,populations=populations,
        cases=sum(item["cases"] for item in populations.values()),
        backward_success=sum(item["counts"]["backward_success"] for item in populations.values()),
        actual_mismatches=sum(item["counts"]["actual_mismatches"] for item in populations.values()),
        frames=sum(item["frames"] for item in populations.values()),
        owner_observations=sum(item["owner_observations"] for item in populations.values()),
        rollback_frames=sum(item["rollback_frames"] for item in populations.values()),
        complete_owner_logical_bytes_read=sum(item["complete_owner_logical_bytes_read"] for item in populations.values()),
        complete_original_files=sum(item["complete_original_files"] for item in populations.values()),
        actual_reference_qualification=dict(path=str(actual_path),**actual_pin),
        original2394_failures_preserved=actual["original2394_open_diagnostics"],
        final_build_record=dict(path=str(root/"post-qualification-recheck.json"),**final_pin),
        build=dict(paired_report=build["paired_build_report"],status=proof["status"],counts=proof["counts"],
            complete_files_rechecked=proof["complete_files_rechecked"],complete_reports_rechecked=proof["complete_reports_rechecked"],
            parent_mode=proof["parent_mode"],all_complete_before_after_proofs_equal=True),
        whole_original_reader_inverses=[identity(source_inverse_path),identity(negative_inverse_path)],
        qualification=dict(dtype="F32",implementation_ranks=[5,64],original2088_all60ranks=True,
            direct_contiguous_leaf_only=True,layout112_and_mutated_version60_ranks=[5,64],
            singleton_zero_stride_gradient_layout_fixed_in_actual_population=True,
            pure_geometry_graph_allows_actual_shared_version_mutation=True,
            retained_and_repeated_graph_backward_and_clear=True,all_native_expected_values_from_actual_torch=True,
            arbitrary_value_dependent_graph_version_rules_changed=False,host_tensor_arithmetic=False,
            resource_v4="separate root-owned actual OOM and same-request recovery proof",
            open=["chained differentiable views and intermediate retained gradients",
                  "other dtypes, ranks below5 and larger admitted populations",
                  "create_graph and arbitrary upstream graph integration",
                  "default historical rebuild route not locally executed in this provided-parent run"]),
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","cases","backward_success","actual_mismatches", "frames",
        "owner_observations","rollback_frames","complete_owner_logical_bytes_read")}),flush=True)


if __name__=="__main__":
    main()
