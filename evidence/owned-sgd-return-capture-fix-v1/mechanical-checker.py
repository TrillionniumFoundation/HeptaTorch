#!/usr/bin/env python3
"""Exercise only the runpy return/file bridge with a synthetic stdlib fixture.

This does not import Torch, execute any numerical recipe, or claim provenance
qualification. The actual frozen nested function is compiled from its AST.
"""
import argparse
import ast
import json
from pathlib import Path
import runpy
import sys
import types

def main():
    p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    package=a.repository/'tests/successor2044_owned_sgd_reference_v1'
    sys.path.insert(0,str(package))
    from common import need,pin,write
    from record_io import Inputs
    raw=(package/'reference_runner.py').read_bytes();tree=ast.parse(raw)
    body=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main')
    capture=next(x for x in body.body if isinstance(x,ast.FunctionDef)and x.name=='capture_support')
    module=ast.Module(body=[capture],type_ignores=[]);ast.fix_missing_locations(module)
    need(not a.output.exists(),'fresh synthetic bridge result directory');a.output.mkdir()
    fixture=a.output/'fixture';(fixture/'tests').mkdir(parents=True)
    (fixture/'compatibility').mkdir()
    support=fixture/'tests/pytorch_oracle.py'
    support.write_text("PROVENANCE={'status':'PASS','checks':{str(i):True for i in range(11)}}\ntorch=object()\n")
    (fixture/'compatibility/pytorch-oracle-lock.json').write_text('{}\n')
    old_argv=sys.argv;old_orig=list(sys.orig_argv);old_cwd=Path.cwd()
    import os
    proofs=[]
    try:
        os.chdir(fixture)
        for phase,run_name in [('original24','optimizer_object_probe_support'),
                               ('schedule5','owned_sgd_schedule5_original_support'),
                               ('compare5','owned_sgd_comparison_original_support')]:
            out=fixture/phase;out.mkdir();report=out/'observations.json'
            provenance=out/'observations-provenance.json'
            context={'support_import':dict(schema='heptatorch.owned-sgd.returned-support-provenance.v1',calls=0,returned=False)}
            returned=[];inputs=Inputs();calls=[]
            def delegate(source,*,run_name):
                need(not provenance.exists(),'the synthetic imported module does not write the success file')
                value=runpy.run_path(source,run_name=run_name)
                need(not provenance.exists(),'runpy has returned but no physical success file exists')
                calls.append(value);return value
            env=dict(ROOT=fixture,report_path=report,args=types.SimpleNamespace(phase=phase),context=context,
                sys=sys,Path=Path,old_orig_argv=old_orig,need=need,inputs=inputs,
                table={'repository_inputs':{'tests/pytorch_oracle.py':pin(support.read_bytes())}},pin=pin,
                original_runpy=types.SimpleNamespace(run_path=delegate),write=write,json=json,returned_support=returned)
            exec(compile(module,str(package/'reference_runner.py'),'exec',dont_inherit=True,optimize=0),env)
            sys.argv=[str(support),'/dev/null',str(provenance),str(fixture/'compatibility/pytorch-oracle-lock.json')]
            result=env['capture_support'](str(support),run_name=run_name)
            need(len(calls)==1 and result is calls[0]is returned[0],
                 'the exact real runpy dictionary and its object are returned without replacement')
            need(json.loads(provenance.read_bytes())==result['PROVENANCE'],
                 'the physical result copies the actual returned dictionary')
            duplicate_refused=False
            try:env['capture_support'](str(support),run_name=run_name)
            except AssertionError:duplicate_refused=True
            need(duplicate_refused and len(calls)==1,'a duplicate invocation is refused before delegation')
            need(sys.orig_argv==old_orig and inputs.recheck()==[],
                 'no OS invocation rewrite and all bound bytes/metadata are stable')
            proofs.append(dict(phase=phase,delegate_calls=1,same_return_identity=True,duplicate_refused=True,
                captured=context['support_import'],synthetic_support=True,Torch_imported=False))
    finally:
        sys.argv=old_argv;os.chdir(old_cwd)
    need(sys.orig_argv==old_orig,'real OS invocation preserved after the complete mechanical test')
    result=dict(status='PASS_MECHANICAL_RETURN_CAPTURE_ONLY',wrapper=pin(raw),proofs=proofs,
        original_source_function='main.capture_support',compiled_complete_actual_function_AST=True,
        fixture_is_not_official_provenance=True,Torch_executed=False,native_executed=False,
        official_reference_qualification=False)
    write(a.output/'report.json',result);print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
