#!/usr/bin/env python3
"""Exercise the production1020 whole-source inverse against concrete source mutations."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        a.add_argument("--"+name,type=Path,required=True)
    args=a.parse_args()
    spec=importlib.util.spec_from_file_location("softplus_cpu_control_projection",HERE/"project.py")
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
    p.need(sys.flags.isolated and not sys.flags.optimize,"isolated enabled source controls")
    watched=p.verify_inputs()
    parent=p.read(args.parent_source,p.PARENT)
    fixed=p.read(args.fixed858_source,p.FIXED858)
    candidate=p.apply_extension(parent)
    positive=p.verify_complete(fixed,candidate)
    before=p.bodies(candidate)
    def body_change(name,old,new):
        changed=p.base().replace(before[name],old,new)
        return p.base().replace(candidate,before[name],changed)
    def remove(name):
        p.need(candidate.count(before[name])==1,"one complete removable body")
        return candidate.replace(before[name],b"",1)
    mutations=[
        ("truncated-source",candidate[:-1]),
        ("appended-source-bytes",candidate+b"\n"),
        ("changed-source-envelope",bytes([candidate[0]^1])+candidate[1:]),
        ("forward-forced-scalar",body_change("native_f32_softplus",
            b'phase:u64 = call(s_e,phase_input,index_e,phase_strides,phase_strides) {"function":"native_parameterized_leaky_phase"}',
            b'phase:u64 = const() {"value":0}')),
        ("backward-input-first",body_change("native_f32_softplus_backward",
            b'call(s_e,p_e,index_e,incoming_strides,input_strides)',
            b'call(s_e,p_e,index_e,input_strides,incoming_strides)')),
        ("changed-scalar-exp",body_change("native_softplus_phase_exp",
            b'{"function":"expf"}',b'{"function":"logf"}')),
        ("changed-vector-negative-exp",body_change("native_softplus_phase_exp",
            b'{"function":"native_elu_vector_exp_negative"}',b'{"function":"expf"}')),
        ("changed-positive-exp-upper-bound",body_change("native_softplus_vector_exp_positive",
            b'{"value":1120403456}',b'{"value":1120272384}')),
        ("changed-positive-exponent-sign",body_change("native_softplus_vector_exp_positive",
            b'e13:u64 = const() {"value":0}',b'e13:u64 = const() {"value":2147483648}')),
        ("changed-positive-scale-order",body_change("native_softplus_vector_exp_positive",
            b'call(e37,first_scale)',b'call(e37,second_scale)')),
        ("changed-vector-log-tiny-bound",body_change("native_softplus_phase_log1p",
            b'{"value":16777216}',b'{"value":16777215}')),
        ("changed-vector-log-half",body_change("native_softplus_phase_log1p",
            b'{"value":1056964608}',b'{"value":1065353216}')),
        ("changed-vector-log-double",body_change("native_softplus_phase_log1p",
            b'{"value":1073741824}',b'{"value":1065353216}')),
        ("changed-forward-division",body_change("native_f32_softplus_word",
            b'call(logarithm,beta_n)',b'call(beta_n,logarithm)')),
        ("changed-backward-operation-order",body_change("native_f32_softplus_backward_word",
            b'call(gradient_n,exponential)',b'call(exponential,gradient_n)')),
        ("changed-backward-denominator",body_change("native_f32_softplus_backward_word",
            b'{"value":1065353216}',b'{"value":1073741824}')),
        ("missing-exp-phase-helper",remove("native_softplus_phase_exp")),
        ("missing-positive-exp-helper",remove("native_softplus_vector_exp_positive")),
        ("missing-log-phase-helper",remove("native_softplus_phase_log1p")),
    ]
    outcomes=[]
    for name,mutated in mutations:
        p.need(mutated!=candidate,"each control changes complete input bytes")
        try:p.recover_parent(mutated)
        except (ValueError,AssertionError,KeyError) as error:
            outcomes.append(dict(name=name,rejected=True,exception_type=type(error).__name__,
                                 reason=str(error),candidate_sha256=p.sha(mutated)))
        else:raise AssertionError("production source inverse accepted corruption: "+name)
    wrong=bytearray(parent);wrong[-2]^=1
    try:p.construct(bytes(wrong),p.kernel_bytes())
    except (ValueError,AssertionError,KeyError) as error:
        outcomes.append(dict(name="different-complete-parent",rejected=True,
            exception_type=type(error).__name__,reason=str(error),candidate_sha256=p.sha(bytes(wrong))))
    else:raise AssertionError("accepted different whole parent")
    p.need(len(outcomes)==20 and all(row["rejected"] for row in outcomes),"all20 actual source refusals")
    p.need(all(p.read(path)==raw for path,raw in watched.items()),"all source files unchanged")
    report=dict(status="PASS_SOURCE_CONTROLS_ONLY",functions=p.FUNCTIONS,source_sha256=p.sha(candidate),
        positive=positive,rejected=outcomes,native_runtime_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(dict(status=report["status"],functions=p.FUNCTIONS,rejected=len(outcomes))),flush=True)


if __name__=="__main__":main()
