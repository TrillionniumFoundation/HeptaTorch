#!/usr/bin/env python3
"""Reject complete corrupted SiLU fused-factor candidates without native execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated stdlib-only source controls")
    path=HERE/"project.py"
    spec=importlib.util.spec_from_file_location("silu_fma_complete_source_controls",path)
    p=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
    watched=p.verify_inputs()
    parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
    candidate=p.apply_extension(parent)
    proof=p.verify_complete(fixed,candidate)
    rows=p.bodies(candidate)
    changed=rows[p.FUNCTION]
    variants=[
        ("truncated",candidate[:-1]),("extra-byte",candidate+b"\n"),
        ("changed-envelope",candidate.replace(b"heptatorch_runtime",b"heptatorch_runtime_changed",1)),
        ("old-split-factor",parent),
        ("wrong-fma-addend",p.replace(candidate,changed,changed.replace(
            b"call(input,complement,one)",b"call(input,complement,sigmoid)",1))),
        ("wrong-fma-product",p.replace(candidate,changed,changed.replace(
            b"call(input,complement,one)",b"call(input,sigmoid,one)",1))),
        ("wrong-fma-call-order",p.replace(candidate,changed,changed.replace(
            b"call(input,complement,one)",b"call(complement,input,one)",1))),
        ("changed-left-rounding",p.replace(candidate,changed,changed.replace(
            b'call(incoming,sigmoid) {"function":"mulf"}',b'call(incoming,sigmoid) {"function":"addf"}',1))),
        ("changed-complement",p.replace(candidate,changed,changed.replace(
            b"call(one,sigmoid)",b"call(sigmoid,one)",1))),
        ("removed-existing-fmaf",p.replace(candidate,rows["fmaf"],b"")),
        ("changed-forward",p.replace(candidate,rows["native_f32_silu_word"],
            rows["native_f32_silu_word"].replace(b'{"function":"divf"}',b'{"function":"mulf"}',1))),
        ("changed-public-selector",candidate.replace(b'{"value":65548}',b'{"value":65549}',1)),
        ("missing-old-wrapper",p.replace(candidate,rows["silu_previous_unary"],b"")),
        ("removed-layout-hook",candidate.replace(
            b"bool.or(elu_graph_match,silu_layout_match)",b"bool.and(elu_graph_match,silu_layout_match)",1)),
        ("removed-reserve-hook",candidate.replace(
            b"bool.or(silu_preserve_previous,silu_preserve_selected)",
            b"bool.and(silu_preserve_previous,silu_preserve_selected)",1)),
        ("reordered-functions",p.replace(p.replace(candidate,rows["native_f32_silu_word"],
             b"__EXACT_BODY_SLOT__"),changed,rows["native_f32_silu_word"]).replace(
             b"__EXACT_BODY_SLOT__",changed,1)),
    ]
    rejected=[]
    for name,damaged in variants:
        p.need(damaged!=candidate,"every negative control changes whole source")
        try:p.recover_parent(damaged)
        except (ValueError,KeyError):
            rejected.append(dict(control=name,candidate_sha256=p.sha(damaged),rejected=True))
        else:raise AssertionError("corrupted complete source accepted: "+name)
    p.need(len(rejected)==16,"all16 full-source refusal controls")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
    result=dict(schema="heptatorch.silu-fma-f32.source-controls.v1",status="PASS_SOURCE_CONTROLS_ONLY",
        source_proof=proof,rejected=rejected,corrupted_candidates_rejected=len(rejected),
        complete_preserved_layout1015_inverse=True,all_inputs_unchanged=True,
        native_runtime_executed=False,Torch_executed=False,all_previous_failures_preserved=True,
        numerical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=result["status"],functions=p.FUNCTIONS,rejected=len(rejected))),flush=True)


if __name__=="__main__":main()
