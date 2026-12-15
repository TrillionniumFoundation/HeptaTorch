#!/usr/bin/env python3
"""Observe real owned SGD on the exact five retained original35 schedules.

No native executable, native result, HIA body, or expected numeric value is an
input. The original Torch generators, SGD options and arithmetic run here.
"""
import argparse
import hashlib
import gc
import json
import os
from pathlib import Path
import runpy
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, ROOT, PLAN_SHA, module, need, pin, plan, read, write
from reference_lifecycle import ReferenceStateLifetime
from lifecycle_fields import observation_contract

SUPPORT_SHA='ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae'
LOCK_SHA='ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944'
ORIGINAL_PROBE_SHA='f69340170dc2e55886bca73a8d37265ba2c95a8c793c7633c7e8a22234cfa386'
PIN='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457'


def execute(torch, specification, fields):
    info,snapshot=fields['info'],fields['snapshot']
    rows=[]
    with torch.autograd.set_multithreading_enabled(False):
        for number,recipe in enumerate(specification['schedules'],1):
            row=dict(index=number,case=recipe['case'],recipe=recipe,status='RUNNING',steps=[])
            try:
                parameter=torch.nn.Parameter(torch.tensor(recipe['initial_parameter'],dtype=torch.float32))
                optimizer=torch.optim.SGD([parameter],**recipe['config'])
                params={'p':parameter}
                generator=torch.Generator().manual_seed(recipe['generator_seed'])
                lifecycle=ReferenceStateLifetime(torch,info,parameter)
                row['state_lifecycle_initial']=lifecycle.initial
                row['initial']=snapshot(params,optimizer)
                for step in range(1,recipe['steps']+1):
                    gradient=torch.randn(parameter.shape,generator=generator)
                    current=dict(step=step,gradient_input=info(gradient),status='RUNNING')
                    row['steps'].append(current)
                    optimizer.zero_grad(set_to_none=False)
                    current['after_zero_grad']=snapshot(params,optimizer)
                    reference=(parameter*gradient).sum()
                    current['loss']=info(reference.detach())
                    current['growth_inputs']=[]
                    for growth in recipe['growth']:
                        if growth['step']==step:
                            current['growth_inputs'].append(dict(recipe=growth,
                                tail=info(torch.full((3,),growth['value'],dtype=torch.float32))))
                    reference.backward()
                    current['after_backward']=snapshot(params,optimizer)
                    optimizer.step()
                    current['after_step']=snapshot(params,optimizer)
                    if step==1:
                        lifecycle.bind_first_return(optimizer.state[parameter]['momentum_buffer'])
                    current['state_lifecycle_before_reset']=lifecycle.capture('before-reset-'+str(step),step)
                    del reference, gradient
                    gc.collect()
                    current['state_lifecycle_after_reset']=lifecycle.capture('after-reset-'+str(step),step)
                    current['status']='OBSERVED'
                row['state_lifecycle_before_destruction']=lifecycle.capture('before-final-destruction',recipe['steps'])
                del optimizer
                row['state_lifecycle_final']=lifecycle.finish_after_optimizer_drop()
                row['status']='OBSERVED'
            except BaseException as error:
                row.update(status='PROBE_ERROR',error=dict(type=type(error).__name__,message=str(error),
                                                         traceback=traceback.format_exc()))
            rows.append(row)
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','reference','lock','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--expected-plan-sha256',required=True)
    args=parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),'fixed unoptimized CPython3.12')
    need(args.repository.resolve(strict=True)==ROOT and args.repository.absolute()==ROOT,'explicit actual repository')
    need(args.reference.absolute()==ROOT/'tests/pytorch_oracle.py' and args.lock.absolute()==ROOT/'compatibility/pytorch-oracle-lock.json','original reference and lock roles')
    need(args.expected_plan_sha256==PLAN_SHA,'fixed independent five-schedule plan')
    specification=plan()
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists() and not output.is_symlink(),'fresh canonical reference output')
    sources={str(Path(__file__).resolve()):pin(read(Path(__file__).resolve())),
             str(args.reference):pin(read(args.reference,SUPPORT_SHA)),str(args.lock):pin(read(args.lock,LOCK_SHA)),
             str(HERE/'plan.json'):pin(read(HERE/'plan.json',PLAN_SHA)),
             str(HERE/'reference-original.py'):pin(read(HERE/'reference-original.py',ORIGINAL_PROBE_SHA)),
             str(HERE/'reference_lifecycle.py'):pin(read(HERE/'reference_lifecycle.py')),
             str(HERE/'lifecycle_fields.py'):pin(read(HERE/'lifecycle_fields.py')),
             str(HERE/'observation-contract.json'):pin(read(HERE/'observation-contract.json'))}
    derivation=json.loads(read(HERE/'reference-fields-derivation.json'))
    fields_module=module(HERE/'reference-fields.py','owned_sgd_original_reference_fields',derivation['output'])
    for path in (HERE/'reference-fields.py',HERE/'reference-fields-derivation.json',HERE/'common.py'):
        sources[str(path)]=pin(read(path))
    provenance_path=output.with_name(output.stem+'-provenance.json')
    old_argv,old_cwd=sys.argv,Path.cwd()
    result=dict(schema='heptatorch.owned-sgd.original-five-official-observations.v2',status='RUNNING',
        lifecycle_observation_contract=observation_contract(),
        plan_sha256=PLAN_SHA,reference_source_commit=PIN,reference_support_sha256=SUPPORT_SHA,
        lock_sha256=LOCK_SHA,expected_cases=5,expected_steps=288,cases=0,steps=0,rows=[],
        native_executed=False,native_values_compared=0,original_explicit_state_283_gap='OPEN_UNCHANGED',
        reference_encoding='Original12 fields; raw binary32 words and exact actual Version retained. Numeric tolerances belong only to the separate native comparison.',
        frozen_sources=sources)
    error=None
    try:
        os.chdir(ROOT)
        sys.argv=[str(args.reference),'/dev/null',str(provenance_path),str(args.lock)]
        try:
            support=runpy.run_path(str(args.reference),run_name='owned_sgd_schedule5_original_support')
        finally:
            sys.argv=old_argv
            os.chdir(old_cwd)
        provenance=support['PROVENANCE']
        need(provenance['status']=='PASS' and len(provenance['checks'])==11 and all(v is True for v in provenance['checks'].values()),'all eleven original official provenance predicates')
        result['oracle_provenance']=provenance
        fields=fields_module.reference_fields(support['torch'])
        rows=execute(support['torch'],specification['independent_groups']['original_schedule5'],fields)
        result.update(rows=rows,cases=len(rows),steps=sum(len(x['steps'])for x in rows))
        need(len(rows)==5 and result['steps']==288 and all(x['status']=='OBSERVED' and all(y['status']=='OBSERVED'for y in x['steps'])for x in rows),'all original schedules completely observed')
        result['status']='OBSERVED'
    except BaseException as caught:
        error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
        result.update(status='PROBE_ERROR',error=error)
    finally:
        sys.argv=old_argv
        os.chdir(old_cwd)
        changed=[]
        for path,expected in sources.items():
            try:
                read(path,expected)
            except BaseException as caught:
                changed.append(dict(path=path,error=repr(caught)))
        result['source_recheck_errors']=changed
        if changed:
            result['status']='PROBE_ERROR'
        result['probe_sha256']=sources[str(Path(__file__).resolve())]['sha256']
        result['error']=error
        identity=write(output,result)
        print(json.dumps(dict(status=result['status'],cases=result['cases'],steps=result['steps'],
                              plan_sha256=PLAN_SHA,observations=identity,native_executed=False)),flush=True)
    return 0 if result['status']=='OBSERVED' else 1


if __name__=='__main__':
    raise SystemExit(main())
