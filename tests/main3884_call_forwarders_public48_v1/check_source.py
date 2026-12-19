#!/usr/bin/env python3
"""Bind new3908 application sources, then run the entire unchanged parent source gate."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMMON_SHA="03816bf5112209761911e89a19adac391d568965d0f57988ce9181d5452a99c9"
PARENT_NAMESPACE="tests/main3884_step64_public16x2_v1"
raw=(HERE/"common.py").read_bytes();assert hashlib.sha256(raw).hexdigest()==COMMON_SHA
G=importlib.util.module_from_spec(importlib.util.spec_from_file_location("main3908_behavior_source_helpers",HERE/"common.py"))
exec(compile(raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),G.__dict__)
assert (HERE/"common.py").read_bytes()==raw
def forward(text,edits):
    for row in edits:
        G.need(G.identity(text.encode())==row["whole_before"],"whole source before narrow edit")
        starts=[];at=0
        while True:
            at=text.find(row["before"],at)
            if at<0:break
            starts.append(at);at+=len(row["before"])
        G.need(starts==row["positions"] and len(starts)==row["occurrences"],"exact source edit coordinates")
        text=text.replace(row["before"],row["after"])
        G.need(G.identity(text.encode())==row["whole_after"],"whole source after narrow edit")
    return text
def reverse(text,edits):
    for row in reversed(edits):
        G.need(G.identity(text.encode())==row["whole_after"],"whole inverse input")
        delta=len(row["after"])-len(row["before"])
        for ordinal in range(len(row["positions"])-1,-1,-1):
            at=row["positions"][ordinal]+ordinal*delta
            G.need(text[at:at+len(row["after"])]==row["after"],"exact inverse coordinate")
            text=text[:at]+row["before"]+text[at+len(row["after"]):]
        G.need(G.identity(text.encode())==row["whole_before"],"whole inverse output")
    return text
def observer(text):
    start=text.index("def observe(");end=text.index("\ndef main(",start)
    G.need(text.count("def observe(")==1,"one entire original observer")
    return text[start:end]
def main():
    G.environment();parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("historical-root","output"):parser.add_argument("--"+name,type=Path,required=True)
    a=parser.parse_args();output=a.output.absolute();historical=a.historical_root.absolute()
    G.need(not output.exists(),"fresh complete source admission");output.mkdir(parents=True)
    inputs=G.Inputs();checks=[];code=1
    report=dict(schema="heptatorch.main3908.original48.complete-application-source-admission.v1",
        status="FAIL_COMPLETE_ORIGINAL48_SOURCE",source=G.SOURCE,checks=checks,
        Python_source_compilation_only=True,native_executed=False,compiler_executed=False,
        linker_executed=False,Torch_executed=False,qualification="SOURCE_ONLY")
    def check(value,label):
        G.need(value,label);checks.append(dict(label=label,ok=True))
    try:
        c,cp=G.contract();inputs.read(HERE/"contract.json",cp)
        check(c["execution_enabled"] is True and c["source"]==G.SOURCE,"explicit candidate source admission")
        check(c["current_runtime_image"] is None and c["current_runtime_ELF"] is None
              and c["current_runtime_stack"] is None and c["old_image_qualification_inherited"] is False,
              "no parent image or runtime result substituted")
        actual={}
        for name,wanted in c["local_inputs"].items():
            data=inputs.read(G.relative(HERE,name),wanted);actual[name]=data
            if name.endswith(".py"):compile(data,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        parent=c["parent_application"]
        check(parent["namespace"]==PARENT_NAMESPACE
              and parent["publication"]=="63604ff2e5a83049eeb6e2fe926c87cf20ffac59",
              "fixed complete original source namespace and publication")
        root=G.relative(HERE.parents[1],PARENT_NAMESPACE)
        old_contract_raw=inputs.read(root/"contract.json",parent["contract"]);old=G.decode(old_contract_raw)
        check(old["local_inputs"]==parent["files"] and len(parent["files"])==52,"all52 original complete files")
        originals={}
        for name,wanted in parent["files"].items():
            data=inputs.read(G.relative(root,name),wanted);originals[name]=data
            if name.endswith(".py"):compile(data,str(root/name),"exec",dont_inherit=True,optimize=0)
        ledger=G.decode(actual["forwarder-source-derivation.json"])
        check(ledger["schema"]=="heptatorch.main3908.original48.complete-source-derivation.v1"
              and ledger["parent_contract"]==G.identity(old_contract_raw)
              and ledger["parent_source"]==old["source"] and ledger["source"]==G.SOURCE,
              "complete exact source derivation")
        covered=set()
        for row in ledger["complete_derived_sources"]:
            name=row["name"];check(name not in covered,"unique derivation "+name);covered.add(name)
            before=originals[name].decode("utf-8","strict");after=actual[name].decode("utf-8","strict")
            check(before==row["complete_before"] and after==row["complete_after"]
                  and G.identity(originals[name])==row["before_identity"]
                  and G.identity(actual[name])==row["after_identity"],"entire before/after "+name)
            check(forward(before,row["edits"])==after and reverse(after,row["edits"])==before,
                  "whole forward and coordinate reverse "+name)
        unchanged=ledger["complete_unchanged_sources"]
        check(isinstance(unchanged,list) and len(unchanged)==len(set(unchanged))
              and covered.isdisjoint(unchanged)
              and (covered|set(unchanged))==set(parent["files"])-{"check_source.py"},
              "disjoint complete derived and unchanged original source coverage")
        check(ledger["complete_candidate_source_wrapper"]==G.identity(actual["check_source.py"]),
              "complete separately derived source wrapper")
        for name in ledger["complete_unchanged_sources"]:
            check(actual[name]==originals[name],"unchanged full source "+name)
        check({k:v for k,v in c.items() if k not in ("local_inputs","source_derivation")}==
              ledger["complete_candidate_contract_fields"],"every candidate contract field bound")
        check(set(c["local_inputs"])==set(parent["files"])|{"forwarder-source-derivation.json"}
              and c["source_derivation"]==G.identity(actual["forwarder-source-derivation.json"]),
              "all53 candidate files and complete derivation")
        for profile in ("f32step16","f64step16","original16"):
            check(actual[profile+"/cases.json"]==originals[profile+"/cases.json"],"entire original16 cases "+profile)
            check(observer(actual[profile+"/native.py"].decode())==observer(originals[profile+"/native.py"].decode()),
                  "entire original native numerical observer "+profile)
        for profile in ("f32step16","f64step16"):
            for leaf in ("reader.py","public_wire.py","compare_component.py","historical-source-lock.json"):
                check(actual[profile+"/"+leaf]==originals[profile+"/"+leaf],"entire original reader/wire/comparator "+profile+"/"+leaf)
            lock=G.decode(actual[profile+"/source-lock.json"])
            check({r["path"] for r in lock["files"]}==
                  {"cases.json","native.py","public_wire.py","reader.py","compare_component.py","historical-source-lock.json"}
                  and len(lock["files"])==6,"complete six-file profile lock "+profile)
            for row in lock["files"]:
                check(G.identity(actual[profile+"/"+row["path"]])=={k:row[k] for k in ("bytes","sha256")},
                      "whole profile lock "+profile+"/"+row["path"])
        comparator=actual["original16/compare.py"].decode("utf-8","strict")
        for before,after in (
            ("current_build['runtime_compiler_linker_children']==128","current_build['runtime_compiler_linker_children']==130"),
            ("len(current_build['compared_files'])==130","len(current_build['compared_files'])==132"),
            ("paired_units=63,paired_products=130,compiler_link_processes=128","paired_units=64,paired_products=132,compiler_link_processes=130")):
            check(comparator.count(after)==1 and before not in comparator,"one exact current build-lineage comparator row")
            comparator=comparator.replace(after,before)
        check(comparator.encode("utf-8")==originals["original16/compare.py"],
              "entire original comparator recovered; every numeric, saved-frame and resource predicate unchanged")
        for name in ("original16/public_wire.py","original16/run_native.py",
                     "basis-resource.py","basis-supervisor.py","original16/basis-resource.py","original16/basis-supervisor.py"):
            check(actual[name]==originals[name],"entire original numerical/resource gate "+name)
        for key in ("comparison","public_fields","archived_reference_fields","original_resource_limits",
                    "effective_resource_child_timeout_seconds","outer_phase_timeout_seconds",
                    "original_wire_request_response_timeout_seconds","original_wire_finish_timeout_seconds",
                    "original_comparator_negative_controls","profiles","historical_inputs",
                    "historical_git_blobs","historical_sparse_paths","historical_reference"):
            check(c[key]==old[key],"original mathematical/resource/reference field "+key)
        n=c["native_producer"];native_root=G.relative(HERE.parents[1],n["namespace"])
        native_raw=inputs.read(native_root/"contract.json",n["contract"]);native=G.decode(native_raw)
        check(n["namespace"]=="tools/current_runtime/main3884_call_forwarders_native_v1"
              and n["publication"]=="70104e04014a1e7523b84389d7058629495dc709"
              and native["candidate"]==G.SOURCE and native["functions"]==3908 and native["units"]==64
              and native["native_execution_enabled"] is True
              and native["source_preflight_actual_receipt"]==c["source_preflight_actual_receipt"]
              and c["source_preflight_actual_receipt"]["actual_CPython_source_report_qualification"] is True
              and c["source_preflight_actual_receipt"]["publication"]=="b2ac0930680356438c8eaa0cf238e76cf04da0da",
              "complete activated native source contract and actual source-only qualification")
        for name,pin in native["local_inputs"].items():
            inputs.read(G.relative(native_root,name),pin)
        sub=G.decode(actual["original16/contract.json"])
        old_sub=G.decode(originals["original16/contract.json"])
        expected_native={n["namespace"]+"/"+name:pin for name,pin in native["local_inputs"].items()}
        expected_native[n["namespace"]+"/contract.json"]=G.identity(native_raw)
        check(sub["namespace"]==c["namespace"]+"/original16" and sub["native_namespace"]==n["namespace"]
              and sub["source"]==G.SOURCE and sub["Owner_source"]==native["Owner_source"]
              and sub["native_contract"]==G.identity(native_raw)
              and sub["native_producer_files"]==expected_native
              and sub["actual_source_preflight"]==native["source_preflight_actual_receipt"]
              and sub["source_publication"]==native["source_publication_commit"]
              and sub["source_preflight_publication"]==c["source_preflight_actual_receipt"]["publication"]
              and sub["execution_enabled"] is True and sub["actual_runtime_image"] is None,
              "complete original16 current source and native pins without an inherited image")
        check(set(sub["files"])==set(old_sub["files"]),"all23 complete original16 inputs")
        for name,pin in sub["files"].items():
            check(G.identity(actual["original16/"+name])==pin,"whole original16 input "+name)
        for key in ("reference_observed_files","fixed_reference","fixed_case_source",
                    "original_reference_source_commit","original_reference_files","historical_reference_only",
                    "original_private_environment_reopened","actual_Torch_reexecuted","original_observer",
                    "original_strict_reader","original_wire","original_resource_runner","staged_source_map",
                    "comparison","original_resource_limits","original_observer_outer_timeout_seconds",
                    "original_public_command_timeout_seconds","original_public_EOF_timeout_seconds",
                    "current_controller_outer_phase_timeout_seconds","planned_per_image","planned_images",
                    "planned_native_case_processes","planned_actual_reference_processes",
                    "actual_native_case_processes","actual_comparison_reports",
                    "original_profile_publication","original_profile_contract","original_c55d_failure_reclassified"):
            check(sub[key]==old_sub[key],"entire original16 reference/math/resource field "+key)
        check(c["original_adam16_replay"]["namespace"]==sub["namespace"]
              and c["original_adam16_replay"]["contract"]==G.identity(actual["original16/contract.json"])
              and c["original_adam16_replay"]["fixed_reference"]==sub["fixed_reference"]
              and c["original_adam16_replay"]["fixed_case_source"]==sub["fixed_case_source"],
              "outer and subcontroller bind the complete same original16 profile")
        for key in ("per_image","both_images","independent_native_case_processes","separate_fresh_linker_children"):
            check(c["expected_populations"][key]==old["expected_populations"][key],
                  "original32 mathematical population "+key)
        check(c["expected_populations"]["runtime_compiler_linker_children"]==130
              and c["native_original_limits"]==native["limits"]
              and c["source_partition_limits"]==native["source_partition_limits"]
              and c["source_packing_limits"]==native["source_packing_limits"]
              and c["original_global_source_prediction"]==native["original_global_source_prediction"]
              and c["preserved_parent_global_source_prediction"]==old["original_global_source_prediction"],
              "unchanged budgets and distinct current strict source call population")
        check(c["combined_expected_populations"]==dict(
            per_image=dict(cases=48,cycles=384,snapshots=9440,fields=113280,frames=37984),
            both_images=dict(cases=96,cycles=768,snapshots=18880,fields=226560,frames=75968),
            independent_native_case_processes=96,runtime_compiler_linker_children=130,separate_fresh_linker_children=8),
            "unchanged96 behavior processes and separate130+8 build children")
        original=G.module(root/"check_source.py","main3908_unchanged_parent_source_gate",parent["files"]["check_source.py"])
        previous=sys.argv
        try:
            sys.argv=[str(root/"check_source.py"),"--historical-root",str(historical),
                      "--output",str(output/"complete-original-parent")]
            returned=original.main()
        finally:sys.argv=previous
        prior_raw=inputs.read(output/"complete-original-parent/report.json");prior=G.decode(prior_raw)
        check(returned==0 and prior["status"]=="PASS_COMPLETE_STEP32_AND_ORIGINAL_ADAM16_APPLICATION_SOURCE_ONLY"
              and prior["source"]==old["source"] and prior["original_case_objects_unchanged"] is True
              and prior["original_native_observe_bodies_unchanged"] is True
              and prior["original_complete_pure_readers_and_comparators_unchanged"] is True,
              "entire unchanged original source gate ran in this CPython process")
        report.update(status="PASS_COMPLETE_MAIN3908_ORIGINAL48_APPLICATION_SOURCE_ONLY",
            contract=cp,complete_derivation=G.identity(actual["forwarder-source-derivation.json"]),
            complete_original_parent_report=prior,original_parent_report=G.identity(prior_raw),
            original_parent_invocation=dict(same_process=True,argv_restored=sys.argv is previous,returncode=returned),
            complete_inputs=inputs.finish(),check_count=len(checks),all_original_cases_unchanged=True,
            all_original_numeric_and_resource_predicates_unchanged=True,runtime_qualified=False)
        code=0
    except BaseException:report["complete_failure"]=traceback.format_exc()
    finally:
        G.save(output/"report.json",report)
        print(json.dumps({k:report.get(k) for k in ("schema","status","check_count","qualification","complete_failure")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
