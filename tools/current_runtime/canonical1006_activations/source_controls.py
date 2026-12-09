#!/usr/bin/env python3
"""Check the full route projection and reject concrete lossy integration changes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source",type=Path,required=True)
    parser.add_argument("--fixed858-source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    path=HERE/"project.py"
    spec=importlib.util.spec_from_file_location("canonical1006_source_controls",path)
    p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    watched=p.verify_inputs()
    parent=p.read(args.parent_source,p.PARENT)
    fixed=p.read(args.fixed858_source,p.FIXED858)
    sources=p.component_sources(parent)
    candidate,proof=p._assemble(parent,sources)
    admitted=p.verify_complete(fixed,candidate)
    p.need(p.recover_parent(candidate)==parent,"full public inverse")
    # These are real route loss/cycle errors, an AD domain omission, and numerical body changes.
    cases=[]
    def rejected(name,action):
        try:action()
        except (ValueError,KeyError):cases.append(dict(name=name,status="REJECTED"));return
        raise ValueError("source control unexpectedly admitted: "+name)
    replacements=(
        ("ELU-selector-route-bypassed",b'"function":"native_parameterized_elu_unary"',b'"function":"native_parameterized_threshold_unary"'),
        ("Shrinks-backward-wrapper-bypassed",b'"function":"shrink_previous_apply_node"',b'"function":"parameterized_elu_previous_apply_node"'),
        ("ELU-backward-wrapper-bypassed",b'"function":"hard_sigmoid_swish_previous_apply_node"',b'"function":"parameterized_elu_previous_apply_node"'),
        ("ELU-backward-fallback-cycle",b'"function":"parameterized_elu_previous_apply_node"',b'"function":"partial_apply_node"'),
        ("parameterized-shrink-fallback-cycle",b'"function":"shrink_previous_parameterized_unary"',b'"function":"native_parameterized_threshold_unary"'),
        ("Hard-unary-fallback-cycle",b'"function":"hard_sigmoid_swish_previous_unary"',b'"function":"unary"'),
    )
    for name,before,after in replacements:
        p.need(candidate.count(before)==1,"one actual integration failure site: "+name)
        wrong=candidate.replace(before,after,1)
        rejected(name,lambda wrong=wrong:p.recover_parent(wrong))
    rows=p.bodies(candidate)
    for name in p.GRAPH_HOOKS:
        before=rows[name];wrong=p.replace(candidate,before,p.replace(before,
            b"bool.or(elu_or_previous,shrink_activation_selected)",
            b"bool.or(threshold_or_previous,shrink_activation_selected)"))
        rejected(name+"-drops-Hard-and-ELU-graph-domain",lambda wrong=wrong:p.recover_parent(wrong))
    for component in p.COMPONENTS:
        original=sources[component]
        wrong=dict(sources);wrong[component]=original+b"\n"
        rejected(component+"-full-source-identity",lambda wrong=wrong:p._assemble(parent,wrong))
    for name in ("native_f32_hard_sigmoid_swish_word","native_parameterized_elu_forward_word","native_f32_shrink_word"):
        raw=rows[name]
        wrong=p.replace(candidate,raw,raw.replace(b"block ",b"block  ",1))
        rejected(name+"-complete-mathematical-body",lambda wrong=wrong:p.recover_parent(wrong))
    wrong=p.replace(candidate,rows["so_tensor_live"],rows["so_tensor_live"].replace(b"block ",b"block  ",1))
    rejected("unrelated-owner-body-modified",lambda:p.recover_parent(wrong))
    p.need(len(cases)==16,"frozen explicit source refusal denominator")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all executed input bytes unchanged")
    result=dict(schema="heptatorch.canonical1006-activations.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=1006,
        control_count=len(cases),controls=cases,full_projection=admitted,
        whole_source_inverse_exact=True,all_three_complete_component_reconstructions_exact=True,
        numerical_qualification_transferred=False,native_execution_performed=False,Torch_executed=False,
        source_inputs={str(path):p.sha(raw) for path,raw in watched.items()},inputs_unchanged=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],functions=1006,control_count=len(cases),
        source_sha256=p.sha(candidate)),sort_keys=True),flush=True)


if __name__=="__main__":main()
