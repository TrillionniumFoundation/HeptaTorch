#!/usr/bin/env python3
"""Bind all completed2436 actual numeric, lifetime and unchanged original regression evidence."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

B=Path("/data/heptatorch-26f138-recovery/native_gap")
C=B/"chain-layout2436-candidate02"
D=B/"chain-layout2436-gates-v1"
G=D/"source/tests/rankn_strided_chained_layout_v1"
O=D/"qualification-complete4984-v2"
SOURCE="3ab2ff79f720e0b5d1db364939b6c4ddd791e42ab50277c1584dd1b9ba1b65a7"
IMAGE="702c14c063f75f6a00c39a1417637b0bab36e3e44aafdcfb0608fcde424e2c21"

def need(ok,rule):
    if not ok: raise ValueError(rule)

def identity(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"ordinary complete input")
    h=hashlib.sha256();size=0
    with path.open("rb") as stream:
        while block:=stream.read(1<<20):h.update(block);size+=len(block)
    after=path.lstat()
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(fields(before)==fields(after) and size==before.st_size,"every source byte stable through EOF")
    return dict(bytes=size,sha256=h.hexdigest())

def read(path):return json.loads(Path(path).read_bytes())
def dump(path,value):
    with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write("\n")

def load(path,name):
    before=identity(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(identity(path)==before,"complete exact producer unchanged through import")
    return module

def whole_inventory(root,expected):
    found={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(found==set(expected),"complete original/private file census")
    for name,pin in expected.items():need(identity(root/name)==pin,"complete original/private bytes "+str(root/name))
    return dict(files=len(expected),bytes=sum(v["bytes"] for v in expected.values()))

def process(root,label,report_path):
    proc=read(root/(label+".process.json"))
    need(proc["exit_code"]==0 and proc["stdout_EOF"] is proc["stderr_EOF"] is True
         and proc["stderr"]["bytes"]==0 and proc["report"]==identity(report_path),
         "actual completed independent process and exact report")
    for channel in ("stdout","stderr"):
        need(identity(root/(label+"."+channel+".bin"))==proc[channel],"all process stream bytes to EOF")
    return proc

def negative(root,original,expected_build,expected_reference,expected_inventory):
    report=read(root/"report.json")
    need(report["status"].startswith("PASS_") and report["build"]==expected_build
         and report["reference"]==expected_reference and report["original_inventory"]==expected_inventory
         and report["original_native_report"]==identity(original/"report.json")
         and report["original_evidence_unchanged"] is True
         and report["comparator_source_changed"] is False
         and report["native_executed"] is report["torch_executed"] is False,
         "whole original negative producer contract")
    need(len(report["controls"])==2,"two exact original isolated negative controls")
    summaries=[]
    for item,label,changed in zip(report["controls"],("changed-case-observation","changed-report-count"),
                                 ({"cases.jsonl.gz","report.json"},{"report.json"})):
        need(item["control"]==label and item["status"].startswith("PASS_")
             and item["exit_code"]==1 and item["stdout_EOF"] is item["stderr_EOF"] is True,
             "actual rejected unmodified reader and both complete terminal streams")
        need(set(item["private_inventory"])==set(expected_inventory)
             and {name for name in expected_inventory if expected_inventory[name]!=item["private_inventory"][name]}==changed
             and set(item["changed_files"])==changed
             and item["unchanged_files"]==len(expected_inventory)-len(changed),
             "all and only the original declared private evidence bytes changed")
        directory=root/label
        census=whole_inventory(directory/"private-native-copy",item["private_inventory"])
        for channel in ("stdout","stderr"):
            need(identity(directory/(channel+".bin"))==item[channel],"every complete rejection stream")
        need(item["expected_reason"] in (directory/"stderr.bin").read_text()
             and not (directory/"rejected-reader-output/report.json").exists(),
             "the original unchanged numerical or fixed-count predicate rejected the controlled bytes")
        summaries.append(dict(control=label,changed_files=sorted(changed),complete_private_census=census,
            expected_reason=item["expected_reason"],exit_code=item["exit_code"],
            stdout=item["stdout"],stderr=item["stderr"]))
    for path,pin in report["reader_sources"].items():need(identity(path)==pin,"all whole negative reader sources")
    return dict(report=identity(root/"report.json"),status=report["status"],controls=summaries)

def read_pair(native_root,pure_root,build,reference):
    nr,pr=read(native_root/"report.json"),read(pure_root/"report.json")
    need(nr["status"].startswith("PASS_") and pr["status"].startswith("PASS_")
         and nr["build"]==nr["post_execution_build"]==pr["build"]==build
         and nr["reference"]==pr["reference"]==reference and nr["counts"]==pr["counts"],
         "same complete native/reference/build result in independent original reader")
    need(pr["original_report"]==identity(native_root/"report.json")
         and pr["native_executed_by_reader"] is pr["torch_executed_by_reader"] is False
         and pr["original_evidence_modified"] is False,"pure reader original provenance")
    census=whole_inventory(native_root,pr["original_inventory"])
    need(census==dict(files=pr["complete_original_files"],bytes=pr["complete_original_bytes"]),
         "whole pure inventory counters")
    for path,pin in pr["reader_sources"].items():need(identity(path)==pin,"every complete pure reader source")
    for key in ("frames","owner_observations","rollback_frames"):
        need(nr[key]==pr[key]==sum(x[key] for x in pr["sessions"]),"whole original process counts "+key)
    if nr["schema"]=="heptatorch.chained-layout2436.cross-endpoints-private-lifetimes.v1":
        need(len(nr["results"])==26 and all(row["status"]=="PASS_REAL_NATIVE_CROSS_ENDPOINT_OR_PRIVATE_BRANCH"
             and row["all_owners_reclaimed"] is True for row in nr["results"]),
             "all exact original cross-endpoint detailed native results")
        native_sessions=[row["session"] for row in nr["results"]]
    else:
        native_sessions=nr["sessions"]
    need(len(native_sessions)==len(pr["sessions"])
         and all(s["exit_code"]==0 and s["stdout_EOF"] is s["stderr_EOF"] is True for s in native_sessions),
         "all actual native children ended normally")
    for current,replayed in zip(native_sessions,pr["sessions"]):
        for key in ("directory","frames","owner_observations","rollback_frames"):
            need(current[key]==replayed[key],"each complete actual child matches original pure child "+key)
    return nr,pr,dict(native_report=identity(native_root/"report.json"),pure_report=identity(pure_root/"report.json"),
        native_status=nr["status"],pure_status=pr["status"],counts=nr["counts"],
        complete_original_files=pr["complete_original_files"],complete_original_bytes=pr["complete_original_bytes"],
        complete_owner_bytes_read=pr["complete_owner_bytes_read"],
        **{key:pr[key] for key in ("frames","owner_observations","rollback_frames")})

def main():
    # All independent readers must have ended before any qualification directory is created.
    completed1692=read(D/"readback1692-supervision-v1/report.json")
    completed3292=read(D/"regressions3292-readback-v1/report.json")
    need(completed1692["status"]=="PASS_COMPLETE1692_PURE_AND_NEGATIVE_CONTROLS"
         and completed3292["status"]=="PASS_COMPLETE_ORIGINAL3292_PURE_AND_NEGATIVES",
         "all current full pure and negative processes actually completed")
    O.mkdir(exist_ok=False)
    native=load(G/"native.py","full2436_exact1692")
    binary=C/"paired-v1/native-first/heptatorch";build_path=C/"paired-v1/report.json"
    build=native.bind(binary,build_path)
    need(build["source_sha256"]==SOURCE and build["native_sha256"]==IMAGE,"one exact actual source and ELF")
    recipes=native.cases.cases()
    need(len(recipes)==1692 and native.cases.digest(recipes)==native.POPULATION,"entire frozen1692 population")
    actual,reference=native.reader.read(B/"chain-layout1692-referencefix-v2/actual-reference-v2/reference",recipes)
    need(len(actual)==1692,"all real original actual Torch observations")
    nr,pr,full=read_pair(D/"native1692-v1",D/"pure1692-v1",build,reference)
    need(nr["counts"]==nr["required_counts"]==native.REQUIRED_COUNTS and nr["failures"]==[]
         and len(nr["sessions"])==1692,"all exact native1692 counts")
    need(identity(D/"native1692-v1/cases.jsonl.gz")==nr["complete_cases"],"entire original compressed case stream")
    count=0;reclaimed=0
    with gzip.open(D/"native1692-v1/cases.jsonl.gz","rb") as stream:
        for recipe in recipes:
            line=stream.readline();need(line.endswith(b"\n"),"all complete original case lines")
            row=json.loads(line)
            need(row["id"]==recipe["id"] and row["recipe_sha256"]==native.cases.digest(recipe)
                 and row["status"]=="PASS_NATIVE2436_ACTUAL_CHAIN_LAYOUT_CASE"
                 and row["native_opcode"]==60017 and row["native_executed"] is True
                 and row["actual_differences"]==[] and row["all_owners_reclaimed"] is True
                 and row["construction_refusal"] is None
                 and row["construction_attempts"]==row["view_constructions"]==len(row["constructions"])==recipe["chain_depth"]
                 and row["backward_calls"]==len(row["backward"])==4 and row["gradient_clear_calls"]==1
                 and row["mutation_calls"]==int(recipe["mutation"] is not None)
                 and row["remaining_constructions_not_attempted"]==row["backward_not_attempted"]==0,
                 "every original native numerical, chain and complete reclamation outcome")
            count+=1;reclaimed+=1
        need(stream.read()==b"" and count==reclaimed==1692,"full original gzip trailer and exact denominator")
    full["negative"]=negative(D/"negative1692-v1",D/"native1692-v1",build,reference,pr["original_inventory"])
    full["pure_process"]=process(D/"readback1692-supervision-v1","pure1692",D/"pure1692-v1/report.json")
    full["negative_process"]=process(D/"readback1692-supervision-v1","negative1692",D/"negative1692-v1/report.json")
    native_process=read(D/"native1692-supervision-v1/process.json")
    need(native_process["report"]==identity(D/"native1692-v1/report.json")
         and native_process["exit_code"]==0 and native_process["stdout_EOF"] is native_process["stderr_EOF"] is True
         and native_process["stderr"]["bytes"]==0,"whole native1692 supervisor")
    for channel in ("stdout","stderr"):
        need(identity(D/"native1692-supervision-v1"/(channel+".bin"))==native_process[channel],"whole original native stream")
    full["native_process"]=native_process

    cross,cross_read,cross_result=read_pair(D/"cross-endpoints-v1",D/"cross-read-v1",build,reference)
    need(cross["counts"]==dict(cross_endpoint_cases=24,private_branch_cases=2,old_backward_refusal_frames=184,
        branch_prefix_refusals=92,private_branch_backward_calls=4,all_reclaimed=26,failures=0)
         and cross["failures"]==[],"all original cross-endpoint and private lifetime control predicates")
    for name in ("cross-endpoints-supervision-v1","cross-read-supervision-v1"):
        proc=read(D/name/"process.json")
        need(proc["exit_code"]==0 and proc["stdout_EOF"] is proc["stderr_EOF"] is True
             and proc["stderr"]["bytes"]==0,"complete original control process")
        for channel in ("stdout","stderr"):need(identity(D/name/(channel+".bin"))==proc[channel],"complete control streams")
    cross_result["whole_control_derivation"]=cross_read["whole_control_derivation"]

    old_root=D/"regressions3292-v1";old_read=D/"regressions3292-readback-v1"
    old_summary=read(old_root/"report.json")
    need(old_summary["status"]=="PASS_UNCHANGED_ORIGINAL3292_NATIVE_REGRESSIONS"
         and old_summary["totals"]==dict(cases=3292,backward_success=13168)
         and old_summary["original_numerical_and_owner_predicates_changed"] is False
         and old_summary["actual_reference_recomputed"] is False,"full unchanged inherited native population")
    legacy=load(D/"source/tests/rankn_strided_chained_layout_legacy_v1/native.py","full2436_exact1032")
    direct=load(D/"source/tests/rankn_strided_chained_layout_regression_v1/native.py","full2436_exact2260")
    legacy_build=legacy.bind(binary,build_path);direct_build=direct.bind(binary,build_path,SOURCE,IMAGE)
    need(legacy_build==old_summary["legacy_build"] and direct_build==old_summary["direct_build"],
         "all complete original inherited admissions unchanged")
    cohorts={}
    for label,amount in (("legacy1032",1032),("original2088",2088),("layout112",112),("version60",60)):
        native_root=old_root/(label+"-native");pure_root=old_read/(label+"-pure")
        original=read(native_root/"report.json")
        own_build=legacy_build if label=="legacy1032" else direct_build
        need(own_build["source_sha256"]==SOURCE and own_build["native_sha256"]==IMAGE,
             "all inherited cohorts ran the identical actual candidate02 source and ELF")
        orig,reader,summary=read_pair(native_root,pure_root,own_build,original["reference"])
        need(orig["counts"].get("cases_attempted",orig["counts"].get("cases"))==amount
             and orig["counts"]["backward_success"]==amount*4 and orig["counts"]["actual_mismatches"]==0,
             "entire exact original cohort with zero numerical difference")
        summary["negative"]=negative(old_read/(label+"-negative"),native_root,own_build,original["reference"],reader["original_inventory"])
        summary["native_process"]=process(old_root,label,native_root/"report.json")
        summary["pure_process"]=process(old_read,label+"-pure",pure_root/"report.json")
        summary["negative_process"]=process(old_read,label+"-negative",old_read/(label+"-negative/report.json"))
        cohorts[label]=summary
    for path,pin in old_summary["source_files"].items():need(identity(path)==pin,"every whole inherited producer unchanged")

    baseline=B/"chain-layout1692-baseline2414-v1"
    before,before_read=read(baseline/"native-v1/report.json"),read(baseline/"pure-v1/report.json")
    need(before["status"]=="OPEN_OLD2414_CHAINED_LAYOUT_DIFFERENTIAL"
         and before_read["status"]=="PASS_COMPLETE_OLD2414_CHAIN_LAYOUT_BASELINE_RAW_READBACK"
         and before["counts"]==before_read["counts"] and before["counts"]["construction_refusals"]==1560
         and before["counts"]["full_chain_success"]==132 and before["counts"]["full_chain_agreements"]==66,
         "all old2414 refusals and version differences remain preserved")
    need(native.bind(binary,build_path)==build and legacy.bind(binary,build_path)==legacy_build
         and direct.bind(binary,build_path,SOURCE,IMAGE)==direct_build,
         "all exact complete source identities and both cold products unchanged after final reading")
    for name,pin in nr["sources"].items():
        need(identity(D/"source"/name)==pin==identity(D/"native1692-v1/producer"/name),
             "every saved and live whole current producer source unchanged")
    proof=build["complete_build_proof"]
    dump(O/"complete-build-proof.json",proof)
    totals=dict(cases=1692+sum(x["counts"].get("cases_attempted",x["counts"].get("cases")) for x in cohorts.values()),
        backward_calls=6768+sum(x["counts"]["backward_success"] for x in cohorts.values()),
        negative_controls=2+sum(len(x["negative"]["controls"]) for x in cohorts.values()))
    for key in ("frames","owner_observations","rollback_frames","complete_original_files","complete_original_bytes","complete_owner_bytes_read"):
        totals[key]=full[key]+sum(x[key] for x in cohorts.values())
    need(totals["cases"]==4984 and totals["backward_calls"]==19936 and totals["negative_controls"]==10,
         "all current and inherited fixed denominators")
    result=dict(schema="heptatorch.chained-layout2436.complete-local-qualification.v1",
        status="PASS_NATIVE2436_ACTUAL4984_COMPLETE_PURE_TEN_NEGATIVES_AND_PRIVATE_LIFETIMES",
        source_sha256=SOURCE,native_sha256=IMAGE,functions=2436,current_population_sha256=native.POPULATION,
        totals=totals,current1692=full,inherited3292=cohorts,cross_endpoint_and_private_branch=cross_result,
        current_source_derivation=nr["complete_baseline_derivation"],actual_reference=reference,
        full_build_proof=dict(identity=identity(O/"complete-build-proof.json"),status=proof["status"],
            inputs=len(proof["inputs"]),reports=len(proof["reports"]),counts=proof["counts"],
            original_cold_reader=identity(C/"complete-build-recheck-v1.json")),
        old2414_baseline=dict(path=str(baseline),native_report=identity(baseline/"native-v1/report.json"),
            pure_report=identity(baseline/"pure-v1/report.json"),counts=before["counts"]),
        resource_gate_separate=True,resource_internal_instruction_claim_transferred=False,
        original_actual_populations_numeric_predicates_and_owner_predicates_changed=False,
        host_tensor_or_gradient_arithmetic=False,library_or_release_preservation_closed=False,
        full_pytorch_rewrite_complete=False,producer=identity(__file__))
    dump(O/"local-qualification.json",result)
    print(json.dumps(dict(status=result["status"],totals=totals,
        report=identity(O/"local-qualification.json"),producer=identity(__file__))),flush=True)

if __name__=="__main__":main()
