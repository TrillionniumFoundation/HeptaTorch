#!/usr/bin/env python3
"""Compare every complete HIA body used by the independent source controls with actual2929."""
import argparse,hashlib,json,re
from pathlib import Path
EXPECTED_SOURCE=dict(bytes=9679306,sha256='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5')
EXPECTED_CLOSURE={"bytes":36037,"sha256":"0408c887676778d0a20d7496a8f5a22c251cdd2a0edfab0ec9a1d409fea32c9b"}
NAMES=["interleaf2876_gcd","interleaf2876_inverse","leafmap2912_domain","leafmap2912_geometry","leafpure2925_difference","leafpure2925_radices","leafpure2925_unique","quadleaf2895_pair_collision"]
FUNCTION=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
def need(ok,message):
    if not ok:raise AssertionError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ['aggregate','closure','output']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();source=a.aggregate.read_bytes();closure=a.closure.read_bytes()
    need(ident(source)==EXPECTED_SOURCE and ident(closure)==EXPECTED_CLOSURE,'entire fixed source and exact HIA control closure')
    parsed=list(FUNCTION.finditer(source.decode('ascii')));current={m[1]:m[0]for m in parsed}
    selected=list(FUNCTION.finditer(closure.decode('ascii')));expected={m[1]:m[0]for m in selected}
    need(len(parsed)==len(current)==2929 and len(selected)==len(expected)==8 and sorted(expected)==NAMES,'all complete unique declarations')
    need(FUNCTION.sub('',closure.decode('ascii'))=='','every closure byte belongs to a complete body')
    for name,body in expected.items():need(current[name].encode('ascii')==body.encode('ascii'),'entire actual function body '+name)
    need(a.aggregate.read_bytes()==source and a.closure.read_bytes()==closure,'all source bytes unchanged')
    report=dict(status='PASS_ALL_EIGHT_COMPLETE_CONTROL_FUNCTION_BODIES_BOUND_TO_ACTUAL2929_SOURCE_ONLY',
        source=ident(source),closure=ident(closure),functions={n:ident(expected[n].encode('ascii'))for n in NAMES},
        complete_body_bytes_compared=True,actual_HIA_interpreter_rerun=False,native_executed=False,Torch_executed=False,
        synthetic_allocator_is_not_real_Owner_qualification=True,full_pytorch_rewrite_complete=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x')as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps(dict(status=report['status'],functions=8,source=report['source'])),flush=True)
if __name__=='__main__':main()
