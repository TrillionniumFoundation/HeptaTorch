#!/usr/bin/env python3
"""Bind both fixed actual populations to complete original private process evidence."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path


def need(value,message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes()==raw,"complete imported source unchanged")
    return value


def verify(workspace,name,package,count,population):
    repo=workspace/"HeptaTorch"
    directory=workspace/"native_gap"/name/"actual-reference-v1"
    outer=json.loads((directory/"report.json").read_bytes())
    cases=load(repo/"tests"/package/"cases.py",name+"_cases")
    reader=load(repo/"tests"/package/"reference_rows.py",name+"_actual_reader")
    recipes=cases.cases()
    need(len(recipes)==count and cases.digest(recipes)==population,"all predeclared original cases")
    rows,readback=reader.read(directory/"reference",recipes)
    saved_readback=json.loads((directory/"pure-readback.json").read_bytes())
    need(readback==saved_readback,"complete original actual pure reader result")
    expected=dict(success=count,error=0,backward_success=count*4,backward_error=0)
    need(outer["counts"]==readback["counts"]==expected and outer["cases"]==count
         and outer["population_sha256"]==population and outer["actual_torch_executed"] is True
         and outer["native_executed"] is False,"all actual process denominators and scope")
    need(outer["observations"]==readback["observations"]==identity(directory/"reference/cases.jsonl.gz")
         and outer["reference_report"]==readback["reference_report"]==identity(directory/"reference/report.json")
         and outer["pure_readback"]==identity(directory/"pure-readback.json"),"every complete reference artifact")
    sources=outer["sources_before"]
    need(sources==outer["sources_after"]==readback["sources"],"whole actual-source census before and after")
    for relative,pin in sources.items():
        need(identity(repo/relative)==pin and identity(directory/"producers"/relative)==pin,
             "complete source and executed producer snapshot "+relative)
    before=json.loads((directory/"environment-before.json").read_bytes())
    after=json.loads((directory/"environment-after.json").read_bytes())
    need(before==after==outer["environment"],"full private environment before and after identical")
    need(before["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and before["installation_files"]==17643 and before["wheel_members"]==12567
         and before["wheel_member_bytes"]==751277549
         and before["complete_wheel_member_bytes_and_modes_verified"] is True
         and before["all_regular_files"] is True and before["all_single_link"] is True
         and before["all_private_inodes_unique"] is True
         and before["public_installation_not_reused"] is True,"entire immutable private installation predicates")
    support=outer["private_support_sources"]
    for path,pin in support.items():
        need(identity(path)==pin,"whole private Python, copied manifest and custodian input")
    need(before["wheel"]["bytes"]==209530490
         and before["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
         and readback["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and readback["torch_version"]=="2.15.0+cpu","exact official immutable Torch identity")
    processes=[]
    names=["environment-before","actual-reference","pure-readback","environment-after"]
    need([item["name"] for item in outer["processes"]]==names,"complete original four-process order")
    for item in outer["processes"]:
        base=directory/"processes"/item["name"]
        receipt=json.loads((base/"runner.json").read_bytes())
        need(receipt==item["receipt"] and receipt["started"] is True and receipt["exit_code"]==0
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and receipt["forced_cleanup"] is False and receipt["cleanup_errors"]==[]
             and receipt["running_descendants_after_cleanup"]==[],"actual terminal process with no forced cleanup")
        for stream in ("stdout","stderr"):
            need(identity(base/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],
                 sha256=receipt[stream+"_sha256"]),"complete original terminal process stream")
        need(receipt["stderr_bytes"]==0,"each complete original process stderr empty")
        processes.append(dict(name=item["name"],receipt=receipt,
            artifacts={f"runner.{suffix}":identity(base/("runner."+suffix)) for suffix in ("json","stdout","stderr")}))
    offsets=Counter(str(row["outcome"]["backward"][0]["after"]["leaf_gradient"]["offset"]) for row in rows)
    versions=Counter(str(tuple(step["after"]["leaf_gradient"]["version"] for step in row["outcome"]["backward"])) for row in rows)
    mutation_count=sum("mutation" in row["outcome"] and row["outcome"]["mutation"]["status"]=="success" for row in rows)
    return dict(status="PASS_COMPLETE_ACTUAL_REFERENCE_PROCESS_AND_PRIVATE_BINDING",cases=count,
        population_sha256=population,counts=expected,mutation_success=mutation_count,
        actual_first_gradient_offsets=dict(offsets),actual_gradient_version_sequences=dict(versions),
        actual_reference_report=identity(directory/"report.json"),observations=readback["observations"],
        complete_actual_reader=readback,complete_private_environment=before,
        environment_records={name:identity(directory/(name+".json")) for name in ("environment-before","environment-after")},
        private_support_inputs=support,complete_processes=processes,source_census=sources,
        supervisor=identity(workspace/"native_gap"/name/"execute_reference.py"),
        supervisor_inverse=identity(workspace/"native_gap"/name/"execute-reference-derivation.json"),
        actual_torch_executed_in_original_process=True,native_executed_by_this_producer=False,
        torch_executed_by_this_producer=False,host_gradient_model=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    workspace=args.workspace.resolve(strict=True)
    before=identity(__file__)
    inputs=(
        ("layout112","strided-leaf-layout-v1","rankn_strided_leaf_layout_v1",112,
         "6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41"),
        ("version60","strided-version-v1","rankn_strided_version_v1",60,
         "7e67d89136d72cbc2bf41e80ccbade5ee49cc107c706d5009f8b7a9309e2c499"))
    results={key:verify(workspace,name,package,count,population) for key,name,package,count,population in inputs}
    need(results["layout112"]["mutation_success"]==0 and results["version60"]["mutation_success"]==60,
         "literal complete mutation populations")
    baselines={}
    for key,name,_,count,_ in inputs:
        path=workspace/"native_gap"/name/("native2394-diagnostic%d-v1" % count)/"report.json"
        old=json.loads(path.read_bytes())
        need(old["complete_population_attempted"] is True and old["cases"]==count
             and old["reference"]==results[key]["complete_actual_reader"]
             and old["build"]["source_sha256"]=="896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3"
             and old["build"]["native_sha256"]=="7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c",
             "every original2394 diagnostic bound to the same complete actual oracle")
        need(old["open_cases"]==(8 if key=="layout112" else 60)
             and old["whole_population_qualified"] is False,"all original compatibility failures retained")
        if key=="version60":
            need(old["native_backward_refusals"]==old["actual_torch_backward_success"]==240,
                 "all240 original refusals remain differences")
        baselines[key]=dict(report=identity(path),complete_cases=identity(path.parent/"cases.jsonl.gz"),
            status=old["status"],cases=count,open_cases=old["open_cases"],
            frames=old["frames"],owner_observations=old["owner_observations"],rollback_frames=old["rollback_frames"])
    need(identity(__file__)==before,"complete publication producer unchanged")
    result=dict(schema="heptatorch.strided2398.actual-reference-qualification.v1",
        status="PASS_COMPLETE_LAYOUT112_AND_VERSION60_ACTUAL_REFERENCE_BINDINGS",populations=results,
        original2394_open_diagnostics=baselines,producer=before,
        original_populations_changed=False,native2398_qualification_claimed=False,
        pure_observation_summary_only=True,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],output=identity(args.output))),flush=True)


if __name__=="__main__":
    main()
