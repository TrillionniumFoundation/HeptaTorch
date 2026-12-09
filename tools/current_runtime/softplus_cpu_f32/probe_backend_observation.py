#!/usr/bin/env python3
"""Independent read-only pinned AVX2 observation; no shared lock or native qualification."""
import argparse
from contextlib import nullcontext
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
MAIN=ROOT/"tools/current_runtime/softplus_f32/qualify_main.py"
MAIN_SHA="29b9ddf28d8e11049e95f4dfbce8c052b55a2b2cf25a2a8bc82c29dcfda1f4a5"

def u32(value):return struct.unpack("<I",struct.pack("<f",value))[0]
def f32(word):return struct.unpack("<f",struct.pack("<I",word))[0]
def packed(words):return b"".join(struct.pack("<I",word) for word in words)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","oracle-lock"):
        p.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256","expected-probe-sha256"):
        p.add_argument("--"+name,required=True)
    args=p.parse_args()
    own=Path(__file__).read_bytes()
    assert hashlib.sha256(own).hexdigest()==args.expected_probe_sha256
    raw=MAIN.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==MAIN_SHA==args.expected_qualifier_sha256
    spec=importlib.util.spec_from_file_location("softplus_failed_source_admission",MAIN)
    gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate
    exec(compile(raw,str(MAIN),"exec",dont_inherit=True,optimize=0),gate.__dict__)
    state=gate.admit(args)
    q=state["strict"]
    own_path=str(Path(__file__).resolve())
    q.need(own_path in state["sources"] and state["sources"][own_path]["sha256"]==q.sha(own),
           "complete diagnostic source bound before measurement")
    # Only independent reference observation is concurrent; full qualification gates retain their lock.
    with nullcontext():
        torch=q.start_oracle(state,args.output)
        words=list(range(8192))
        for center in (0x007fffff,0x00800000,0x00ffffff,0x01000000,0x01800000,0x02000000):
            words.extend(range(center-32,center+33))
        words.extend(1<<i for i in range(1,25))
        while len(words)%16:words.append(0)
        input_raw=packed(words)
        log_input=q.tensor(torch,input_raw)
        observed=q.logical_raw(torch.log1p(log_input))
        predicted=packed(u32(2.0*f32(u32(f32(word)*0.5))) for word in words)
        differing=[i for i in range(len(words)) if observed[i*4:(i+1)*4]!=predicted[i*4:(i+1)*4]]
        q.dump(args.output/"log1p-probe.json",dict(input_hex=input_raw.hex(),observed_hex=observed.hex(),
            half_round_double_hypothesis_hex=predicted.hex(),differing_indices=differing,
            last_scalar_tail_hex=q.logical_raw(torch.log1p(q.tensor(torch,input_raw+packed([1]))))[-4:].hex()))
        values=list(range(0xc2cff1a8,0xc2cff1c1))
        values.extend(u32(x) for x in (-110.,-104.,-103.,-102.,-100.,-90.,-88.,-1.,0.,1.,80.,88.5,88.72283,88.75,89.,100.))
        values.extend((0x42b17217,0x42b17218,0x42b17219,0x7f800000,0xff800000))
        rows=[]
        for word in values:
            for n in (1,7,8,15,16,17,31,32,33):
                for stride in (1,2):
                    backing=packed([word]*(1+(n-1)*stride))
                    root=q.tensor(torch,backing).requires_grad_()
                    value=torch.as_strided(root,(n,),(stride,),0)
                    exponential=torch.exp(value)
                    logarithm=torch.log1p(exponential)
                    output=torch.nn.functional.softplus(value,beta=1.0,threshold=float("inf"))
                    gradient,=torch.autograd.grad(output,value,torch.ones_like(output))
                    rows.append(dict(input_word=word,n=n,stride=stride,
                        exp_hex=q.logical_raw(exponential).hex(),log1p_exp_hex=q.logical_raw(logarithm).hex(),
                        softplus_hex=q.logical_raw(output).hex(),gradient_hex=q.logical_raw(gradient).hex()))
        q.dump(args.output/"intermediate-probe.json",rows)
        custody=q.finish_oracle(state,args.output)
        report=dict(status="PINNED_REFERENCE_DIAGNOSTIC_ONLY",rows=len(rows),
            log1p_words=len(words),tiny_log1p_hypothesis_differences=len(differing),
            tiny_log1p_hypothesis_differences_below_2FLT_MIN=sum(words[i]<0x01000000 for i in differing),
            shared_oracle_lock_held=False,independent_reference_observation_only=True,
            original_probe_sha256="b395bf33c286d47e7fd60e965be678fa093414f448368ae18651f96aa315793d",
            reference_custody=custody,source_sha256=gate.SOURCE,native_sha256=gate.IMAGE,
            native_executed=False,Torch_executed=True,numerical_qualification_transferred=False,
            evidence_files=q.evidence_manifest(args.output))
        q.dump(args.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","rows","log1p_words","tiny_log1p_hypothesis_differences","tiny_log1p_hypothesis_differences_below_2FLT_MIN")}),flush=True)

if __name__=="__main__":main()
