#!/usr/bin/env python3
"""Reject complete candidate corruptions through both production source entry points."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent

BODY_MUTATIONS=(
    ("direct-gradient-disabled","gradient_direct",b"logsigmoid_direct_graph:u64 = const() {\"value\":71}",b"logsigmoid_direct_graph:u64 = const() {\"value\":70}"),
    ("wire-selector","native_parameterized_elu_unary",b"{\"value\":65550}",b"{\"value\":65551}"),
    ("graph-dispatch","partial_apply_node",b"{\"value\":71}",b"{\"value\":72}"),
    ("graph-record","native_f32_logsigmoid",b"{\"value\":71}",b"{\"value\":70}"),
    ("buffer-requires-grad","native_f32_logsigmoid",b"call(bs,br,bshape,no_gradient)",b"call(bs,br,bshape,breq)"),
    ("buffer-not-saved-parent","native_f32_logsigmoid",b"call(rs,ry,graph_operation,rx,rb)",b"call(rs,ry,graph_operation,rx,rx)"),
    ("buffer-values-overwritten","native_f32_logsigmoid",b"call(es,buffer_address,buffer_word)",b"call(es,buffer_address,output_word)"),
    ("forward-exp-forced-scalar","native_logsigmoid_buffer_word",b"{\"value\":1}",b"{\"value\":0}"),
    ("forward-log-forced-scalar","native_logsigmoid_output_word",b"{\"value\":1}",b"{\"value\":0}"),
    ("backward-ratio-denominator","native_logsigmoid_backward_word",b"{\"value\":1065353216}",b"{\"value\":1073741824}"),
    ("backward-buffer-input-order","native_f32_logsigmoid_backward",b"call(input_word,buffer_word,incoming)",b"call(buffer_word,input_word,incoming)"),
    ("incoming-wrong-stride-slot","native_logsigmoid_incoming_layout",b"{\"value\":496}",b"{\"value\":128}"),
    ("incoming-empty-dense-canonicalized","native_logsigmoid_incoming_layout",b"preserve:bool = compare.ne(dense,zero)",b"preserve:bool = compare.eq(dense,zero)"),
    ("incoming-zero-stride-stops-insertion","native_logsigmoid_incoming_axis_order",b"branch ambiguous advance(cs,cp,cg,cr,co,ci,cc,cb)",b"branch ambiguous next_outer(cs,cp,cg,cr,co,ci)"),
    ("incoming-tie-size-reversed","native_logsigmoid_incoming_axis_order",b"compare.gt(earlier_size,current_size)",b"compare.lt(earlier_size,current_size)"),
    ("incoming-initial-axis-reversed","native_logsigmoid_incoming_axis_order",b"int.sub.wrap(remaining,one)",b"int.add.wrap(remaining,one)"),
    ("saved-input-disabled","record_body",b"v378:u64 = select(logsigmoid_or_previous,v377,v363)",b"v378:u64 = select(softplus_or_previous,v377,v363)"),
    ("saved-buffer-disabled","record_body",b"v381:u64 = select(logsigmoid_selected,v377,logsigmoid_previous_save_b)",b"v381:u64 = select(v380,v362,v364)"),
    ("reservation-wrong-graph","scalar_previous_incoming_mark_preserve_targets",b"logsigmoid_preserve_graph:u64 = const() {\"value\":71}",b"logsigmoid_preserve_graph:u64 = const() {\"value\":70}"),
    ("incoming-destination-shifted","to_original_incoming_describe",b"logsigmoid_destination:u64 = const() {\"value\":3856}",b"logsigmoid_destination:u64 = const() {\"value\":3864}"),
    ("inherited-node-release-corrupted","graph_release_edge",b"ret(v64)",b"ret(v61)"),
)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        a.add_argument("--"+name,type=Path,required=True)
    args=a.parse_args()
    spec=importlib.util.spec_from_file_location("logsigmoid_source_control_projection",HERE/"project.py")
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
    p.need(sys.flags.isolated and not sys.flags.optimize,"isolated enabled source controls")
    watched=p.verify_inputs()
    parent_path=args.parent_source.resolve(strict=True)
    fixed_path=args.fixed858_source.resolve(strict=True)
    parent=p.read(parent_path,p.PARENT);fixed=p.read(fixed_path,p.FIXED858)
    watched[parent_path]=parent;watched[fixed_path]=fixed
    candidate=p.apply_extension(parent)
    positive=p.verify_complete(fixed,candidate)
    before=p.bodies(candidate)
    def body_change(name,old,new):
        return p.replace(candidate,before[name],p.replace(before[name],old,new))
    def remove(name):
        p.need(candidate.count(before[name])==1,"one complete removable body")
        return candidate.replace(before[name],b"",1)
    last=before[p.ADDED[-2]]+before[p.ADDED[-1]]
    p.need(candidate.endswith(last),"two complete trailing layout functions")
    mutations=[
        ("truncated-source",candidate[:-1]),
        ("appended-source-bytes",candidate+b"\n"),
        ("changed-source-envelope",bytes([candidate[0]^1])+candidate[1:]),
        ("missing-saved-buffer-helper",remove("native_logsigmoid_buffer_word")),
        ("missing-original-dispatch",remove("logsigmoid_previous_parameterized_unary")),
        ("reordered-native-suffix",candidate[:-len(last)]+before[p.ADDED[-1]]+before[p.ADDED[-2]]),
    ]
    mutations.extend((label,body_change(name,old,new)) for label,name,old,new in BODY_MUTATIONS)
    outcomes=[]
    for name,mutated in mutations:
        p.need(mutated!=candidate,"each control changes complete input bytes")
        refusals={}
        for role,check in (("production_admit",lambda:p.admit(parent,mutated)),
                           ("production_inverse",lambda:p.recover_parent(mutated))):
            try:check()
            except (ValueError,AssertionError,KeyError) as error:
                refusals[role]=dict(rejected=True,exception_type=type(error).__name__,reason=str(error))
            else:raise AssertionError(role+" accepted source corruption: "+name)
        outcomes.append(dict(name=name,rejected=True,candidate_sha256=p.sha(mutated),entrypoints=refusals))
    wrong=bytearray(parent);wrong[-2]^=1
    try:p.admit(bytes(wrong),candidate)
    except (ValueError,AssertionError,KeyError) as error:
        outcomes.append(dict(name="different-complete-parent",rejected=True,
            exception_type=type(error).__name__,reason=str(error),parent_sha256=p.sha(bytes(wrong))))
    else:raise AssertionError("production admission accepted different whole parent")
    p.need(len(mutations)==27 and len(outcomes)==28 and all(row["rejected"] for row in outcomes),
           "all28 source corruptions and all55 production refusals")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all source files unchanged")
    report=dict(schema="heptatorch.logsigmoid-f32.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY",functions=p.FUNCTIONS,source_sha256=p.sha(candidate),
        positive=positive,rejected=outcomes,source_corruptions=28,production_refusals=55,
        same_production_admission_and_inverse=True,native_runtime_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=report["status"],functions=p.FUNCTIONS,rejected=len(outcomes),
                         production_refusals=55)),flush=True)


if __name__=="__main__":main()
