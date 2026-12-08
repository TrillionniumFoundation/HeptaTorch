#!/usr/bin/env python3
"""Observe the exact sixteen new successful old-wire controls using actual Torch."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import runpy
import sys
import traceback
import weakref

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from numeric_predicates.reference import identity,tensor
import pinned_reference_custody as custody
spec=importlib.util.spec_from_file_location('canonical933_semantic_cases',HERE/'semantic_cases.py')
cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
STATUS='OBSERVED_CANONICAL933_SEMANTIC16'
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def observe(torch,spec,out,index):
    raw=cases.raw_input(spec)
    source=torch.frombuffer(bytearray(raw),dtype=getattr(torch,cases.DTYPES[spec['dtype']])).clone()
    original=tensor(torch,source,out)
    if spec['kind']=='view':
        result=torch.as_strided(source,spec['shape'],spec['strides'],spec['offset'])
    else:
        result=getattr(torch,spec['torch_operation'])(source)
    after=tensor(torch,source,out)
    assert original==after,'every source byte, metadata and version unchanged'
    observed=tensor(torch,result,out)
    isview=spec['kind']=='view'
    aliases=dict(fresh_tensor=result._cdata!=source._cdata,
        shared_storage=result.untyped_storage()._cdata==source.untyped_storage()._cdata,
        original_root_base=result._base is source if isview else result._base is None)
    assert aliases==dict(fresh_tensor=True,shared_storage=isview,original_root_base=True)
    weak=weakref.ref(source)
    del source
    released=tensor(torch,result,out)
    assert released==observed
    root_alive=weak() is not None
    assert root_alive is isview
    del result
    assert weak() is None
    return dict(index=index,spec=spec,input=original,result=observed,
        result_after_public_root_release=released,aliases=aliases,
        source_unchanged=True,root_alive_after_public_root_release=root_alive,
        root_dead_after_final_result_release=True,actual_Torch_success=True,
        host_expected_values_computed=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);(out/'blobs').mkdir()
    assert Path.cwd().resolve()==ROOT and not sys.flags.optimize
    files=[Path(__file__),HERE/'semantic_cases.py',ROOT/'tests/numeric_predicates/reference.py',
        ROOT/'tests/numeric_predicates/cases.py',ROOT/'tests/numeric_predicates/__init__.py',
        ROOT/'tests/pytorch_oracle.py',ROOT/'compatibility/pytorch-oracle-lock.json',
        ROOT/'compatibility/upstream-lock.json',ROOT/'build/pytorch-install.json',
        ROOT/'build/pytorch-reference-support-install.json',ROOT/'tests/pinned_reference_custody.py',
        ROOT/'compatibility/pytorch-reference-requirements.txt',Path(sys.executable).resolve()]
    files+=custody.source_files(ROOT)
    inputs={str(p.resolve()):identity(p) for p in files}
    report=dict(schema='heptatorch.canonical933.semantic-reference.v1',status='RUNNING',expected_cases=16,
        case_sha256=cases.CASE_SHA256,counts=cases.COUNTS,rows=[],failures=[],inputs=inputs,
        Torch_executed=False,native_executed=False,compiler_executed=False,host_expected_values_computed=False,
        production_oracle_qualified=False,allow_unverified_local=False,requested_cpu_capability='avx2',
        inherited_cpu_capability=os.environ.get('ATEN_CPU_CAPABILITY'),
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),python=identity(sys.executable)),
        full_project_status='HOLD',full_pytorch_rewrite_complete=False)
    capture=None
    try:
        capture=custody.begin(ROOT,out,__file__,False);report['cpu_environment']=os.environ['ATEN_CPU_CAPABILITY']
        previous=sys.argv
        try:
            sys.argv=[str(ROOT/'tests/pytorch_oracle.py'),str(out/'NO_NATIVE_EXECUTION'),str(out/'oracle-provenance.json'),str(ROOT/'compatibility/pytorch-oracle-lock.json')]
            context=runpy.run_path(str(ROOT/'tests/pytorch_oracle.py'),run_name='canonical933_semantic_strict_reference')
        finally:sys.argv=previous
        torch,provenance=context['torch'],context['PROVENANCE']
        assert provenance['status']=='PASS' and len(provenance['checks'])==11 and all(provenance['checks'].values())
        assert torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==1
        custody.finish_capture(capture)
        report['reference_custody']=custody.capture(ROOT,out,__file__,torch,provenance,False,capture)
        report.update(Torch_executed=True,production_oracle_qualified=True,oracle_provenance=provenance,cpu_capability='AVX2',torch_threads=1)
        rng=bytes(torch.get_rng_state().tolist())
        for index,spec in enumerate(cases.CASES):
            row=observe(torch,spec,out,index);report['rows'].append(row)
            (out/('case-%03d.json'%index)).write_text(json.dumps(row,indent=2,sort_keys=True)+'\n')
            assert bytes(torch.get_rng_state().tolist())==rng
        custody.finish_reference(capture)
        assert all(identity(p)==inputs[str(p.resolve())] for p in files)
        report.update(status=STATUS,cases=16,inputs_unchanged=True,rng_unchanged=True,rng_sha256=sha(rng))
    except BaseException:
        if capture is not None:custody.finish_capture(capture)
        report.update(status='FAIL',production_oracle_qualified=False,error=traceback.format_exc())
    (out/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({key:report.get(key) for key in ('status','cases','error')}),flush=True)
    return 0 if report['status']==STATUS else 1


if __name__=='__main__':
    raise SystemExit(main())
