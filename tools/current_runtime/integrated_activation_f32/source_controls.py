#!/usr/bin/env python3
"""Reject incomplete, cross-wired or altered integrated activation source."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location("integrated_activation_source_controls",HERE/"project.py")
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
    watched=p.verify_inputs()
    parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
    candidate=p.apply_extension(parent);positive=p.verify_complete(fixed,candidate)
    p.need(positive["complete_source_inverse_chain_verified"],"full positive source ancestry")
    rows=p.bodies(candidate);mutants=[]
    def replace_body(name,body):
        return p.once(candidate,rows[name],body)
    def integer(body):
        match=re.search(rb'"value":(-?[0-9]+)',body)
        p.need(match is not None,"real numeric constant mutation")
        value=str(int(match[1])+1).encode()
        return body[:match.start(1)]+value+body[match.end(1):]
    for name in p.ADDED[2:6]:
        mutants.append(("changed-exact-SiLU-math-"+name,replace_body(name,integer(rows[name]))))
    helper="native_parameterized_leaky_incoming_layout"
    swapped=p.once(rows[helper],b"call(gs,gp,gi,gg)",b"call(gs,gp,gg,gi)")
    mutants.append(("Leaky-incoming-first-regression",replace_body(helper,swapped)))
    _,parts=p.components(parent)
    leaf=p.bodies(parts["silu"])["silu_previous_apply_node"]
    mutants.append(("lost-Softplus-apply-wrapper",replace_body("silu_previous_apply_node",leaf)))
    mutants.append(("changed-original-outer-unary",replace_body("silu_previous_unary",integer(rows["silu_previous_unary"]))))
    for index,(name,before,after) in enumerate(p.shared_sites()):
        mutants.append(("omitted-shared-graph-site-%d"%index,replace_body(name,p.once(rows[name],after,before))))
    for name in ("native_f32_softplus_word","native_f32_softplus_backward_word"):
        mutants.append(("changed-parent-math-"+name,replace_body(name,integer(rows[name]))))
    mutants.append(("missing-SiLU-word",candidate.replace(rows["native_f32_silu_word"],b"",1)))
    reordered=dict(rows);names=list(rows);names[-1],names[-2]=names[-2],names[-1]
    mutants.append(("reordered-private-function-suffix",p.ENVELOPE+b"".join(reordered[name] for name in names)))
    mutants.append(("duplicate-complete-function",candidate+rows["native_f32_silu_word"]))
    extra=p.once(rows["native_f32_silu_word"],b"fn native_f32_silu_word(",b"fn integrated_unplanned(")
    mutants.append(("undeclared-complete-function",candidate+extra))
    mutants.append(("truncated-source",candidate[:-1]))
    mutants.append(("wrong-complete-source-envelope",b"corrupt\n"+candidate))
    p.need(len(mutants)==20 and len({name for name,raw in mutants})==20,"all twenty distinct source controls")
    reports=[]
    for label,raw in mutants:
        p.need(raw!=candidate,"each control changes actual complete source bytes")
        error=None
        try:
            p.recover_parent(raw)
            p.verify_parent(parent,raw)
        except (ValueError,KeyError,IndexError) as exc:
            error=type(exc).__name__+": "+str(exc)
        p.need(error is not None,"production inverse accepted corruption: "+label)
        reports.append(dict(name=label,rejected=True,mutated_source_sha256=p.sha(raw),error=error))
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
    result=dict(schema="heptatorch.integrated-activations-f32.source-controls.v1",
        status="PASS_SOURCE_ONLY_AND_ALL_CORRUPTIONS_REJECTED",source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS,positive=positive,controls=reports,negative_controls=len(reports),
        all_controls_use_production_inverse=True,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as f:
        json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=result["status"],negative_controls=len(reports),
                         source_sha256=p.sha(candidate)),sort_keys=True),flush=True)


if __name__=="__main__":main()
