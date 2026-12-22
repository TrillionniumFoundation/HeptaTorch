#!/usr/bin/env python3
"""Execute the twelve original softmax checks without changing comparisons."""
import argparse
import hashlib
import json
from pathlib import Path
import types


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--bindings',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    root=Path(__file__).resolve().parents[3]
    source=root/'tests/python_softmax_v1/run.py';raw=source.read_text()
    previous='sys.path.insert(0, str(ROOT / "bindings/python"))'
    replacement='sys.path.insert(0, '+repr(str(args.bindings.resolve()))+')'
    assert raw.count(previous)==1
    module=types.ModuleType('original_softmax_checks');module.__file__=str(source)
    exec(compile(raw.replace(previous,replacement),str(source),'exec'),module.__dict__)
    module.torch.set_num_threads(1);module.torch.set_num_interop_threads(1)
    lock=json.loads((root/'compatibility/pytorch-oracle-lock.json').read_text())['oracle']
    assert module.torch.__version__==lock['version'] and module.torch.version.git_version==lock['git_commit']
    assert module.torch.backends.cpu.get_cpu_capability()=='AVX2'
    rows=[]
    for shape,layout in [((2,4),'offset'),((1,3),'expand')]:
        for op in ('softmax','log_softmax','softmin'):
            for dim in (0,-1):
                name=layout+'-'+op+'-'+str(dim)
                result=module.numerical(args.binary,args.output/name,op,shape,layout,dim,True,None,False)
                rows.append({'case':name,'status':'PASS','result':result})
    assert source.read_text()==raw
    report={'schema':'heptatorch.view-family-original-softmax.v1','status':'PASS','passed':len(rows),
            'binary_sha256':hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            'original_runner_sha256':hashlib.sha256(raw.encode()).hexdigest(),
            'adapter_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'only_runner_change':'isolated proposed client import path','comparison_functions_unchanged':True,
            'cases':rows,'frames':sum(row['result']['frames'] for row in rows)}
    (args.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','frames','binary_sha256')}))


if __name__=='__main__':main()
