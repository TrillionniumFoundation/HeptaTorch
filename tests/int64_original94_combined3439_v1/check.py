#!/usr/bin/env python3
"""Compile and bind complete original94 application sources without native, Torch or numerical execution."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import textwrap

HERE=Path(__file__).resolve().parent
COMMON_SHA="c752ea98713d4a1218897602a5490493221495a10eafb98dc830dce4219bff46"
common_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(common_raw).hexdigest()!=COMMON_SHA:raise ValueError("whole current common")
spec=importlib.util.spec_from_file_location("Int64original94_source_common",HERE/"common.py")
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)


def replay(proof):
    current=proof["complete_original"];original=current;history=[]
    G.need(G.identity(current.encode("utf-8"))==proof["original"],"entire original derivation identity")
    for row in proof["edits"]:
        before,after=row["before"],row["after"]
        G.need(isinstance(before,str) and isinstance(after,str) and before and after and before!=after,"nonempty explicit source edit")
        positions=[];start=0
        while True:
            at=current.find(before,start)
            if at<0:break
            positions.append(at);start=at+len(before)
        count=row.get("count",1)
        G.need(before and before!=after and len(positions)==count and after not in current
               and G.identity(current.encode("utf-8"))==row["before_source"],
               "all complete forward source occurrences")
        if "at" in row:G.need(positions==[row["at"]],"complete unique source coordinate")
        if "original_occurrence_offsets" in row:
            G.need(positions==row["original_occurrence_offsets"],"every complete original occurrence coordinate")
        current=current.replace(before,after)
        G.need(G.identity(current.encode("utf-8"))==row["after_source"],"whole forward source identity")
        history.append((row,positions))
    G.need(current==proof["complete_current"] and G.identity(current.encode("utf-8"))==proof["current"],
           "entire current source produced")
    inverse=current;coordinate=current
    for row,positions in reversed(history):
        before,after=row["before"],row["after"]
        G.need(inverse.count(after)==len(positions),"whole inverse occurrence count")
        inverse=inverse.replace(after,before)
        for index in range(len(positions)-1,-1,-1):
            at=positions[index]+index*(len(after)-len(before))
            G.need(coordinate[at:at+len(after)]==after,"whole coordinate inverse context")
            coordinate=coordinate[:at]+before+coordinate[at+len(after):]
    G.need(inverse==coordinate==original,"both complete source inverses")
    return dict(original=proof["original"],current=proof["current"],edits=len(history),
                complete_forward=True,complete_global_inverse=True,complete_coordinate_inverse=True)


def execute(args):
    value,reads=G.contract(),G.Reads();G.source_inventory(reads)
    original=args.original_root.resolve(strict=True)
    A,_=G.local("adapt.py");A.ORIGINAL=original;original_inputs=A.package_inputs()
    provenance=G.parse(reads.bind(HERE/"source-provenance.json",value["local_inputs"]["source-provenance.json"]))
    derivations={}
    for name,proof in provenance["complete_production_derivations"].items():
        result=replay(proof)
        G.need(reads.bind(HERE/name,value["local_inputs"][name]).decode("utf-8")==proof["complete_current"],
               "derived whole production file "+name)
        derivations[name]=result
    compiled={}
    for name,expected in value["local_inputs"].items():
        raw=reads.bind(HERE/name,expected)
        if name.endswith(".py"):
            text=raw.decode("utf-8")
            if name=="historical-reference-block.py":text=textwrap.dedent(text)
            tree=ast.parse(text,filename=str(HERE/name))
            compile(tree,str(HERE/name),"exec",dont_inherit=True,optimize=0)
            compiled[name]=G.identity(raw)
    reference_config=G.parse(reads.bind(HERE/"reference-inputs.json",value["local_inputs"]["reference-inputs.json"]))
    reference_root=args.reference_source.resolve(strict=True)
    prefix=reference_config["input_prefix"]
    G.need(reference_config["source_publication"]==value["fixed_reference"]["publication"]
           and reference_config["reader"]==value["local_inputs"]["reference.py"]
           and reference_config["reference_block"]==value["local_inputs"]["historical-reference-block.py"],
           "whole original reference implementation and fixed publication")
    reads.bind(reference_root/reference_config["mapping"]["path"],
               {key:reference_config["mapping"][key] for key in ("bytes","sha256")})
    for name,wanted in reference_config["files"].items():reads.bind(reference_root/prefix/name,wanted)
    reads.bind(reference_root/reference_config["custody_manifest"]["path"],
               {key:reference_config["custody_manifest"][key] for key in ("bytes","sha256")})
    for row in reference_config["custody_parts"]:
        reads.bind(reference_root/reference_config["custody_prefix"]/row["path"],
                   {key:row[key] for key in ("bytes","sha256")})
    plan_raw=reads.bind(original/"basis-native/cases94-original.json",value["original94_fixture"])
    plan=G.parse(plan_raw)
    G.need(len(plan["cases"])==94 and plan["success_cases"]==80 and plan["refusal_cases"]==14,
           "complete literal original94 fixture retained")
    counts=dict(forwards=0,matmul_refusals=0,factory97_only=0,native_resources=0,reference_cases=0)
    for index,case in enumerate(plan["cases"]):
        counts["reference_cases"]+=case["actual_reference"] is True
        if index<80:G.need(case["error"]==0,"all original80 forwards");counts["forwards"]+=1
        elif index<91:G.need(case["error"] in (2,7),"all original11 matmul refusals");counts["matmul_refusals"]+=1
        elif index==91:G.need(case["name"]=="refuse_UInt64" and case["error"]==7,"factory97-only UInt64");counts["factory97_only"]+=1
        else:G.need(case["actual_reference"] is False and case["error"]==2,"two original native resources");counts["native_resources"]+=1
    G.need(counts==dict(forwards=80,matmul_refusals=11,factory97_only=1,native_resources=2,reference_cases=92),
           "all original categories without reassignment")
    for path,wanted in original_inputs.items():reads.bind(Path(path),wanted)
    return dict(schema="heptatorch.int64-original94-combined3439.actual-source-check.v1",
        status="PASS_CURRENT_ORIGINAL94_APPLICATION_SOURCE_ONLY",source=value["source"],
        complete_derivations=derivations,compiled_complete_Python_sources=compiled,
        original94=G.identity(plan_raw),population=counts,complete_inputs=reads.unchanged(),
        original_actual_Torch_reference_received=False,reference_gzip_executed=False,
        native_executed=False,Torch_executed_this_run=False,qualification="HOLD")


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.version_info[:2]==(3,12),"CPython3.12 -I -S -B source gate")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("original-root","reference-source","output"):parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    result=dict(status="FAIL_CURRENT_ORIGINAL94_APPLICATION_SOURCE",native_executed=False,
                Torch_executed_this_run=False,qualification="HOLD")
    try:result=execute(args)
    except BaseException as error:
        import traceback
        result["failure"]=dict(type=type(error).__name__,message=str(error))
        with (output/"failure.txt").open("x") as stream:stream.write(traceback.format_exc())
        raise
    finally:
        G.dump(output/"report.json",result)
        print(json.dumps({key:result.get(key) for key in ("status","native_executed","Torch_executed_this_run","qualification")}),flush=True)
if __name__=="__main__":main()
