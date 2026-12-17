#!/usr/bin/env python3
"""Fresh fixed-Torch diagnostics for outer-vector NaN operand order only."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path

IDENTITY = Path('/workspace/scratch/c10d27f434b9/strided-validation-v3/fixture48/source/reference_identity.py')

def pin(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    source_before={str(p):pin(p) for p in [Path(__file__).resolve(),IDENTITY]}
    spec=importlib.util.spec_from_file_location('outer_nan_original_reference_identity',IDENTITY)
    identity=importlib.util.module_from_spec(spec);spec.loader.exec_module(identity)
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    wheel={'members':{k:dict(bytes=v[0],sha256=v[1]) for k,v in identity.MEMBERS.items()}}
    loaded_before=identity.loaded_members(torch,wheel)
    rows=[]
    for extent,positions,tails in [(69,[0,1,4,64,65,68],[17,33]),(257,[0,1,4,16,64,65,128,255,256],[17,33]),(4097,[0,16,256,4095,4096],[17,33]),(8192,[0,16,256,4095,4096,8191],[32])]:
        for tail in tails:
            for pos0,pos1 in itertools.combinations(positions,2):
                for nan0,nan1 in [(0x7e01,0xfe02),(0xfe02,0x7e01)]:
                    bits=[0]*(3+extent*tail)
                    for col in range(tail):
                        bits[3+pos0*tail+col]=nan0
                        bits[3+pos1*tail+col]=nan1
                    storage=torch.tensor(bits,dtype=torch.uint16).view(torch.float16)
                    value=storage.as_strided((extent,tail),(tail,1),3)
                    result=value.sum(dim=0)
                    result_bits=result.view(torch.uint16).tolist()
                    rows.append(dict(extent=extent,tail=tail,positions=[pos0,pos1],input_bits=[nan0,nan1],
                                     source_stride=list(value.stride()),source_offset=value.storage_offset(),
                                     result_bits=result_bits))
    loaded_after=identity.loaded_members(torch,wheel)
    source_after={str(p):pin(p) for p in [Path(__file__).resolve(),IDENTITY]}
    assert loaded_before==loaded_after and source_before==source_after
    report=dict(status='PASS_FRESH_FIXED_TORCH_OUTER_NAN_ORDER_DIAGNOSTICS',cases=len(rows),rows=rows,
                sources_before=source_before,sources_after=source_after,
                loaded_members_before=loaded_before,loaded_members_after=loaded_after,
                torch_version=str(torch.__version__),torch_git=torch.version.git_version,
                threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
                cpu_capability=torch.backends.cpu.get_cpu_capability(),affinity=sorted(os.sched_getaffinity(0)),
                actual_Torch_executed=True,native_executed=False,
                complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','cases','threads','interop_threads','cpu_capability']}))

if __name__=='__main__':main()
