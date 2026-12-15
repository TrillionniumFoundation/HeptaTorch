#!/usr/bin/env python3
"""Actual fixed CPU Torch observations; Tensor.backward determines every gradient."""
import argparse, json, os, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import scenarios as S

def make(torch,dtype,desc):
    raw=S.packed(desc['words'])
    root=torch.frombuffer(bytearray(raw),dtype={5:torch.float16,6:torch.bfloat16}[dtype])
    return torch.as_strided(root,desc['shape'],desc['strides'],desc['offset']).detach()

def snapshot(torch,gradient,dtype):
    assert gradient.storage_offset()==0 and gradient.untyped_storage().nbytes()==gradient.numel()*2
    byte_view=torch.empty(0,dtype=torch.uint8).set_(gradient.untyped_storage(),0,(gradient.numel()*2,),(1,))
    raw=bytes(byte_view.tolist())
    words=struct.unpack('<'+'H'*(len(raw)//2),raw)
    return dict(version=gradient._version,raw_hex=raw.hex(),classes=S.classification(words,dtype))

def observe(torch,case):
    dtype=case['dtype'];fixture=S.fixture(case)
    values={'base':make(torch,dtype,fixture['base']).requires_grad_(True),
            'seed_a':make(torch,dtype,fixture['seeds'][0]),
            'seed_b':make(torch,dtype,fixture['seeds'][1])}
    parent='base';intermediates=[]
    for index,g in enumerate(fixture['views']):
        name='view' if index==len(fixture['views'])-1 else 'v'+str(index)
        values[name]=torch.as_strided(values[parent],g['shape'],g['strides'],g['offset'])
        if name!='view':intermediates.append(name)
        parent=name
    events=[]
    for seed in ('seed_a','seed_b','seed_a'):
        values['view'].backward(values[seed],retain_graph=True)
        if 'gradient' not in values:values['gradient']=values['base'].grad
        assert values['base'].grad is values['gradient']
        events.append(snapshot(torch,values['gradient'],dtype))
    for name in intermediates:del values[name]
    del values['base']
    values['view'].backward(values['seed_b'],retain_graph=True)
    assert values['view']._base.grad is values['gradient']
    events.append(snapshot(torch,values['gradient'],dtype))
    del values['view']
    events.append(snapshot(torch,values['gradient'],dtype))
    return dict(name=case['name'],gradients=events)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12)
    assert os.environ.get('ATEN_CPU_CAPABILITY')=='avx2'
    import torch
    assert torch.__version__=='2.15.0+cpu' and torch.version.cuda is None, 'fixed official CPU Torch required'
    assert torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e', 'fixed Torch source revision required'
    assert torch.backends.cpu.get_cpu_capability()=='AVX2', 'actual AVX2 dispatch required'
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    observations=[observe(torch,case)for case in S.rows()]
    report=dict(status='PASS_ACTUAL_TORCH_IEEE_REFERENCE',actual_torch_executed=True,
                torch_version=torch.__version__,torch_git=torch.version.git_version,
                cpu_capability=torch.backends.cpu.get_cpu_capability(),python=sys.executable,
                observations=observations)
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=report['status'],cases=len(observations)),sort_keys=True))
if __name__=='__main__':main()
