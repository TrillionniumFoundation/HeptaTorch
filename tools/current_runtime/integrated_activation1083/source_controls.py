#!/usr/bin/env python3
"""Preserve every component source corruption on actual composed bytes, then run inherited111 once."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
METADATA_CONTROLS=13
LOCAL_CONTROLS=130+METADATA_CONTROLS

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);sys.modules[name]=value
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def lift_component(p,kind,original,damaged,actual,name):
    m=p.component(kind)
    if name=="truncated-source":
        p.need(damaged==original[:-1],"exact original truncation")
        return actual[:-1]
    if name=="extra-source-byte":
        p.need(damaged==original+b"\n","exact original trailing byte")
        return actual+b"\n"
    if name=="changed-envelope":
        p.need(damaged==original.replace(b"heptatorch_runtime",b"invalid_runtime",1),
               "exact original envelope corruption")
        return p.replace(actual,b"heptatorch_runtime\n",b"invalid_runtime\n")
    for fn,before,operation,ending in m.HOOKS:
        expected_name=("missing-hook-" if kind=="glu" else "removed-hook-")+fn
        if name==expected_name:
            p.need(damaged==p.replace(original,m.addition(operation,ending),before),
                   "whole original primary-hook corruption retained")
            row=next(row for row in p.selu_hooks() if row[0]==fn)
            _,g_ending,s_actual,g_prefix,s_original,_=row
            if kind=="glu":
                return p.replace(actual,g_prefix+s_actual,s_original)
            return p.replace(actual,s_actual,g_ending)
    for fn,before,after in m.EXTRA_HOOKS:
        expected_name=("missing-preserve-" if kind=="glu" else "removed-extra-hook-")+fn
        if name==expected_name:
            p.need(damaged==p.replace(original,after,before),
                   "whole original extra-hook corruption retained")
            row=next(row for row in p.selu_extra_hooks() if row[0]==fn)
            _,g_ending,s_actual,g_prefix,s_original,original_before=row
            if kind=="glu":
                return p.replace(actual,g_prefix+s_actual,s_original)
            return p.replace(actual,s_actual,g_ending)
    old,new,composed=p.bodies(original),p.bodies(damaged),p.bodies(actual)
    removed=set(old)-set(new)
    changed={fn for fn in set(old)&set(new) if old[fn]!=new[fn]}
    p.need(not(set(new)-set(old)) and len(removed|changed)==1,
           "each original native-body mutation changes exactly one complete function")
    fn=next(iter(removed|changed))
    p.need(p.replace(original,old[fn],b"" if fn in removed else new[fn])==damaged,
           "every other original component byte retained")
    target="selu_previous_apply_node" if kind=="glu" and fn=="partial_apply_node" else fn
    p.need(target in composed,"same actual executing function is present")
    if fn in removed:
        if kind=="selu" and fn=="selu_previous_apply_node":
            glu_rows=p.bodies(p.standalone_sources(p.recover_parent(actual))["glu"])
            expected=p.replace(glu_rows["partial_apply_node"],b"fn partial_apply_node(",
                               b"fn selu_previous_apply_node(")
            p.need(composed[target]==expected,"actual composed previous GLU dispatch deletion")
        else:
            p.need(composed[target]==old[fn],"complete original missing-function bytes")
        return p.replace(actual,composed[target],b"")
    before,after=old[fn],new[fn]
    if target!=fn:
        before=p.replace(before,("fn "+fn+"(").encode(),("fn "+target+"(").encode())
        after=p.replace(after,("fn "+fn+"(").encode(),("fn "+target+"(").encode())
    p.need(composed[target]==before,"byte-identical actual numerical or dispatch body before corruption")
    return p.replace(actual,before,after)

def local_variants(p,parent,candidate):
    independent=p.standalone_sources(parent);results=[]
    for kind,function,count in (("glu","corruptions",49),("selu","variants",40)):
        m=p.component(kind)
        controls=load(m.HERE/"source_controls.py","actual1083_"+kind+"_source_controls")
        originals=getattr(controls,function)(m,independent[kind])
        p.need(len(originals)==count and len({n for n,_ in originals})==count,
               "complete original component corruption catalog")
        for name,damaged in originals:
            lifted=lift_component(p,kind,independent[kind],damaged,candidate,name)
            results.append((kind+"/"+name,lifted,dict(
                component=kind,original_mutant_name=name,original_mutant_sha256=p.sha(damaged),
                original_component_source_sha256=p.sha(independent[kind]),
                actual_executing_full_source_corrupted=True)))
    m=p.component("refresh")
    controls=load(m.HERE/"source_controls.py","actual1083_refresh_source_controls")
    originals=controls.local_variants(m,parent,candidate)
    p.need(len(originals)==41,"all41 original refresh variants applied to actual1083 bytes")
    for name,damaged in originals:
        results.append(("refresh/"+name,damaged,dict(component="refresh",original_mutant_name=name,
            actual_executing_full_source_corrupted=True)))
    m=p.component("metadata")
    controls=load(m.HERE/"source_controls.py","actual1083_metadata_source_controls")
    originals=controls.local_variants(m,parent,candidate)
    p.need(len(originals)==METADATA_CONTROLS,"all original metadata corruptions on actual1083 source")
    for name,damaged in originals:
        results.append(("metadata/"+name,damaged,dict(component="metadata",original_mutant_name=name,
            actual_executing_full_source_corrupted=True)))
    p.need(len(results)==LOCAL_CONTROLS and len({name for name,_,_ in results})==LOCAL_CONTROLS,
           "all original four-component mutations without ancestor duplication")
    return results

def interpret(p,fragment,environment):
    values=dict(environment)
    for line in fragment.decode().splitlines():
        match=re.fullmatch(r"  (\w+):(u64|bool) = (const|compare.eq|bool.or|select)\(([^)]*)\)(?: (\{.*\}))?",line)
        p.need(match is not None,"complete supported actual predicate instruction")
        target,typ,operation,args,attributes=match.groups()
        p.need(target not in values,"no source predicate shadowing")
        argv=[values[x] for x in args.split(",")] if args else []
        if operation=="const":
            p.need(attributes is not None and not argv,"complete exact const instruction")
            result=json.loads(attributes)["value"]
        elif operation=="compare.eq":
            p.need(len(argv)==2 and attributes is None,"exact compare arity")
            result=argv[0]==argv[1]
        elif operation=="bool.or":
            p.need(len(argv)==2 and attributes is None and all(type(x) is bool for x in argv),
                   "exact boolean merge input types")
            result=argv[0] or argv[1]
        else:
            p.need(len(argv)==3 and type(argv[0]) is bool and attributes is None,"exact select inputs")
            result=argv[1] if argv[0] else argv[2]
        p.need(type(result) is (bool if typ=="bool" else int),"exact predicate result type")
        values[target]=result
    return values

def shared_semantics(p,parent,candidate):
    rows=p.bodies(candidate);cases=0
    for name,_,after,prefix,_,_ in p.selu_hooks():
        fragment=prefix+after
        p.need(rows[name].count(fragment)==1,"actual merged membership block")
        operation=next(row[2] for row in p.component("selu").HOOKS if row[0]==name)
        for graph in range(81):
            for inherited in (False,True):
                for other in (False,True):
                    env={operation:graph,"mish_or_previous":inherited,
                         "v377":37,"v363":19,"v11":other,"v352":other}
                    observed=interpret(p,fragment,env)
                    union=inherited or graph in (75,76)
                    if name=="record_body":
                        p.need(observed["v378"]==(37 if union else 19),"exact Saved input membership union")
                    elif name=="gradient_direct":
                        p.need(observed["direct_edge"]==(other or union),"exact direct-leaf membership union")
                    else:
                        p.need(observed["owned_contribution"]==(other or union),"exact owned contribution union")
                    cases+=1
    for name,_,after,prefix,_,_ in p.selu_extra_hooks():
        fragment=prefix+after
        p.need(rows[name].count(fragment)==1,"actual extra-hook block")
        for graph in range(81):
            for first in (False,True):
                for second in (False,True):
                    if name=="scalar_previous_incoming_mark_preserve_targets":
                        result=interpret(p,fragment,dict(v61=graph,
                            mish_preserve_previous=first,mish_preserve_selected=second))
                        expected=first or second or graph in (75,76)
                        p.need(result["v63"]==expected,"actual preservation membership union")
                    else:
                        result=interpret(p,fragment,dict(lgo=graph,
                            mish_or_tanhshrink_layout=first,elu_graph_match=second))
                        expected=first or second or graph==76
                        p.need(result["silu_or_elu_layout"]==expected,
                               "SELU same-shape ELU layout; GLU retains full-input-C contribution")
                    cases+=1
    p.need(cases==1620,"all merged predicate truth assignments on graph0..80")
    return dict(status="PASS_SOURCE_INTERPRETATION_ONLY",cases=cases,graph_domain=[0,80],
                actual_source_sha256=p.sha(candidate),native_runtime_executed=False)

def run_local(p,parent,candidate):
    m=p.component("refresh")
    guard=load(m.HERE/"guard_controls.py","actual1083_complete_refresh_guard")
    guard_report=guard.observe(m,parent,candidate)
    metadata=p.component("metadata")
    metadata_guard=load(metadata.HERE/"guard_controls.py","actual1083_metadata_guard")
    metadata_report=metadata_guard.observe(metadata,parent,candidate)
    merged=shared_semantics(p,parent,candidate)
    results=[]
    for name,damaged,origin in local_variants(p,parent,candidate):
        p.need(damaged!=candidate,"real full executing-source corruption")
        rejected=0
        for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
            try:reader()
            except(ValueError,KeyError):rejected+=1
            else:raise AssertionError("corrupted source admitted: "+name)
        results.append(dict(name=name,sha256=p.sha(damaged),origin=origin,
                            rejected_by_production_readers=rejected))
    p.need(len(results)==LOCAL_CONTROLS and all(row["rejected_by_production_readers"]==2 for row in results),
           "all actual composed-source production refusals")
    return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",controls=results,
                corrupted_candidates=LOCAL_CONTROLS,production_refusals=2*LOCAL_CONTROLS,
                guard_interpretation=guard_report,metadata_guard_interpretation=metadata_report,
                shared_membership_interpretation=merged)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--local-only",action="store_true")
    args=parser.parse_args()
    if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
           and sys.version_info[:2]==(3,12)):
        raise ValueError("isolated unoptimized CPython3.12 source controls")
    p=load(HERE/"project.py","actual1083_production_source_controls")
    watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
    candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
    local=run_local(p,parent,candidate)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    local_path=args.output.with_name(args.output.name+".local.json")
    with local_path.open("x") as stream:json.dump(local,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(stage="local-composed-source-controls",status=local["status"],
        mutants=LOCAL_CONTROLS,refusals=2*LOCAL_CONTROLS,guard_cases=local["guard_interpretation"]["cases"],
        shared_predicate_cases=1620)),flush=True)
    original=None;process=None
    if not args.local_only:
        inherited=args.output.parent/"inherited-source-controls"
        inherited.mkdir(parents=True,exist_ok=False)
        old_parent=p.base().recover_parent(parent)
        parent_input=inherited/"original1056.hepta";parent_input.write_bytes(old_parent)
        inherited_report=inherited/"report.json"
        argv=[sys.executable,"-I","-S","-B",str(p.RUNTIME/p.PARENT_DIRECTORY/"source_controls.py"),
              "--parent-source",str(parent_input),"--fixed858-source",str(args.fixed858_source),
              "--output",str(inherited_report)]
        started=time.monotonic()
        with (inherited/"stdout").open("xb") as out,(inherited/"stderr").open("xb") as err:
            child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                                 timeout=7200,check=False)
        process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,
            seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,
            stdout_sha256=p.sha((inherited/"stdout").read_bytes()),
            stderr_sha256=p.sha((inherited/"stderr").read_bytes()))
        (inherited/"process.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
        p.need(child.returncode==0,"complete unchanged inherited111 source controls executed once")
        original=json.loads(p.read(inherited_report.resolve(strict=True)))
        p.need(original["status"]=="PASS_SOURCE_CONTROLS_ONLY"
            and original["source_sha256"]==p.PARENT and original["functions"]==1063
            and original["corrupted_candidates"]==111 and original["production_refusals"]==222
            and original["all_inputs_unchanged"] is True and parent_input.read_bytes()==old_parent,
            "all111 original1063 corruptions and222 production refusals unchanged")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all source inputs unchanged")
    report=dict(schema="heptatorch.integrated-activation1083.source-controls.v1",
        status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS,source_sha256=p.sha(candidate),source_proof=proof,
        local_controls=local,inherited_controls=original,inherited_process=process,
        inherited_corrupted_candidates=0 if args.local_only else 111,
        corrupted_candidates=LOCAL_CONTROLS if args.local_only else 111+LOCAL_CONTROLS,
        production_refusals=2*LOCAL_CONTROLS if args.local_only else 222+2*LOCAL_CONTROLS,
        inherited111_executions=0 if args.local_only else 1,all_inputs_unchanged=True,
        native_runtime_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:json.dump(report,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps({k:report[k] for k in ("status","source_sha256","functions",
        "corrupted_candidates","production_refusals","inherited111_executions")}),flush=True)

if __name__=="__main__":main()
