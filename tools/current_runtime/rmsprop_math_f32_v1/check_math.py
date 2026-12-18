#!/usr/bin/env python3
"""Compare actual interpreted HIA arithmetic with fixed Torch finite trajectories.

The harness supplies already allocated zero state, disjoint packed buffers and
raw option words. It does not simulate public optimizer ownership or claim
native execution. All floating recurrence operations execute inherited HIA.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

import compose
from source_model import Model, functions

HERE=Path(__file__).resolve().parent


def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def f32(value):return struct.unpack('<I',struct.pack('<f',value))[0]
def f64(value):return struct.unpack('<Q',struct.pack('<d',value))[0]


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent',type=Path,required=True)
    parser.add_argument('--reference',type=Path)
    parser.add_argument('--reference-custody',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    candidate,closure,source_report=compose.compose(args.parent)
    engine=Model(functions(closure.decode()))
    case_raw=(HERE/'cases.json').read_bytes()
    spec=json.loads(case_raw)
    reference=None
    if args.reference:
        if not args.reference_custody:raise ValueError('fixed reference custody report required')
        custody=json.loads(args.reference_custody.read_bytes())
        reference_raw=args.reference.read_bytes()
        if custody['status']!='PASS_FIXED_REFERENCE_CUSTODY_AND_FINITE_OBSERVATION' or not custody['entire_before_after_custody_equal'] or not custody['lock_released']:
            raise ValueError('actual completed fixed reference custody')
        if pin(reference_raw)!=custody['reference']:raise ValueError('whole fixed observation bytes')
        reference=json.loads(reference_raw)
        if reference['case_source']!=pin(case_raw) or reference['reference_source']!=pin((HERE/'reference.py').read_bytes()):
            raise ValueError('entire unchanged reference producer and cases')
        if reference['torch_version']!='2.15.0+cpu' or reference['torch_git_version']!='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' or reference['cpu_capability']!='AVX2':
            raise ValueError('fixed actual wheel and arithmetic profile')
    rows=[];differences=[];comparisons=0;none_skips=0;gradient_unchanged=0;optional_unchanged=0
    for case_index,case in enumerate(spec['cases']):
        n=len(case['initial']);span=max(n,1)*4+64
        addresses=[256+i*span for i in range(5)]
        p,g,v,a,b=addresses;cfg=0;step=128
        engine.memory=bytearray(256+5*span)
        for i,value in enumerate(case['initial']):struct.pack_into('<I',engine.memory,p+4*i,f32(value))
        options=case['options']
        config_arguments=[1,cfg,*[f64(options[key]) for key in ('lr','alpha','eps','weight_decay','momentum')],
                          int(options['centered']),int(options['maximize']),spec['lerp_vector_width'],int(case['step_f64'])]
        engine.invoke('rmsprop_math_config',config_arguments)
        words=struct.unpack_from('<12Q',engine.memory,cfg)
        expected=[*[f32(options[key]) for key in ('lr','alpha')],f32(1.0-options['alpha']),
                  *[f32(options[key]) for key in ('eps','weight_decay','momentum')],
                  int(options['centered']),int(options['maximize']),int(options['weight_decay']!=0),
                  int(options['momentum']>0),spec['lerp_vector_width'],int(case['step_f64'])]
        if list(words)!=expected:raise ValueError(('F64 options and complement conversions',case['name']))
        cycles=[];initialized=False;active_steps=0
        for index,gradient in enumerate(case['gradients']):
            if gradient is not None:
                for i,value in enumerate(gradient):struct.pack_into('<I',engine.memory,g+4*i,f32(value))
            before=bytes(engine.memory)
            gradient_bytes=before[g:g+4*n]
            returned=engine.invoke('rmsprop_math_contiguous',[1,p,g,v,a,b,step,n,cfg,int(gradient is not None)])
            if returned!=int(gradient is not None):raise ValueError('math apply/skipped return contract')
            if gradient is None:
                if bytes(engine.memory)!=before:raise ValueError('grad=None changes mathematical state')
                none_skips+=1
            else:
                initialized=True;active_steps+=1
            if bytes(engine.memory[g:g+4*n])!=gradient_bytes:raise ValueError('mathematical input gradient mutated')
            gradient_unchanged+=1
            for enabled,addr in ((options['centered'],a),(options['momentum']>0,b)):
                if not enabled:
                    if bytes(engine.memory[addr:addr+4*n])!=before[addr:addr+4*n]:
                        raise ValueError('disabled optional mathematical state changed')
                    optional_unchanged+=1
            read=lambda addr:list(struct.unpack_from('<'+'I'*n,engine.memory,addr))
            state={}
            if initialized:
                step_kind='<Q' if case['step_f64'] else '<I'
                step_word=struct.unpack_from(step_kind,engine.memory,step)[0]
                expected_step=f64(float(active_steps)) if case['step_f64'] else f32(float(active_steps))
                if step_word!=expected_step:raise ValueError('one scalar step increment per parameter with a gradient')
                state=dict(step=[step_word],square_avg=read(v))
                if options['momentum']>0:state['momentum_buffer']=read(b)
                if options['centered']:state['grad_avg']=read(a)
            observed=dict(index=index,gradient_is_none=gradient is None,parameter=read(p),
                          gradient=None if gradient is None else read(g),state=state,
                          step_dtype=None if not initialized else ('torch.float64' if case['step_f64'] else 'torch.float32'))
            cycles.append(observed)
            if reference:
                target=reference['rows'][case_index]
                if target['spec']!=case:raise ValueError('entire reference case correspondence')
                want=target['cycles'][index]
                for field in ('index','gradient_is_none','step_dtype'):
                    if observed[field]!=want[field]:differences.append(dict(case=case['name'],cycle=index,field=field,actual=observed[field],expected=want[field]))
                want_lists={'parameter':want['parameter'],**{'state.'+k:x for k,x in want['state'].items()}}
                got_lists={'parameter':observed['parameter'],**{'state.'+k:x for k,x in observed['state'].items()}}
                if want['gradient'] is not None:want_lists['gradient']=want['gradient'];got_lists['gradient']=observed['gradient']
                if set(want_lists)!=set(got_lists):raise ValueError('caller-supplied mathematical state inventory')
                for field,wanted in want_lists.items():
                    got=got_lists[field]
                    if len(wanted)!=len(got):raise ValueError('complete logical finite value count')
                    for lane,(actual,expected_word) in enumerate(zip(got,wanted)):
                        comparisons+=1
                        if actual!=expected_word:differences.append(dict(case=case['name'],cycle=index,field=field,lane=lane,actual_bits=actual,expected_bits=expected_word))
        rows.append(dict(name=case['name'],cycles=cycles))
    by_name={row['name']:row for row in rows}
    epsilon=by_name['epsilon_after_sqrt']['cycles'][0]
    if epsilon['parameter']!=[f32(0.6)] or epsilon['state']['square_avg']!=[f32(4.0)]:
        raise ValueError('independent epsilon-outside-sqrt closed form')
    if engine.invoke('rmsprop_math_gradient',[f32(2.0),f32(1.0),f32(0.25),1,1])!=f32(-0.5):
        raise ValueError('independent maximize-before-coupled-decay closed form')
    actual_weight=engine.invoke('rmsprop_math_alpha_weight',[f64(0.99)])
    rounded_alpha=struct.unpack('<f',struct.pack('<I',f32(0.99)))[0]
    if actual_weight!=f32(1.0-0.99) or actual_weight==f32(1.0-rounded_alpha):
        raise ValueError('independent F64 complement control')
    if engine.invoke('rmsprop_math_step_word',[f32(16777216.0),1,0])!=f32(16777216.0):
        raise ValueError('F32 scalar step rounding, not an integer counter')
    if engine.invoke('rmsprop_math_step_word',[f64(16777216.0),1,1])!=f64(16777217.0):
        raise ValueError('F64 scalar step recurrence')
    status=('FAIL_EXACT_FINITE_MATH_REFERENCE' if differences else
            'PASS_EXACT_FINITE_MATH_REFERENCE' if reference else 'PASS_FINITE_SOURCE_MODEL_INVARIANTS_ONLY')
    report=dict(schema='heptatorch.rmsprop-math.source-model-check.v1',status=status,
        source=source_report['source'],helpers=source_report['helpers'],math_closure=source_report['math_closure'],
        case_source=pin(case_raw),cases=len(rows),snapshots=sum(len(row['cycles']) for row in rows),
        exact_word_comparisons=comparisons,differences=differences,grad_none_whole_buffer_unchanged=none_skips,
        input_gradient_unchanged_snapshots=gradient_unchanged,disabled_state_unchanged_snapshots=optional_unchanged,
        closed_form_controls=['epsilon_after_sqrt','maximize_before_weight_decay','F64_alpha_complement','F32_step_rounding','F64_step_rounding'],
        source_model_operations=engine.operations,source_model_calls=dict(sorted(engine.calls.items())),
        interpreter_source=pin((HERE/'source_model.py').read_bytes()),checker_source=pin(Path(__file__).read_bytes()),
        state_storage_allocated_by_test_caller=True,public_optimizer_lifecycle_tested=False,
        HIA_source_interpreted=True,HIA_native_compiled=False,HIA_native_executed=False,
        torch_executed_here=False,reference=None if not reference else pin(args.reference.read_bytes()),
        reference_custody=None if not reference else pin(args.reference_custody.read_bytes()),rows=rows,
        full_PyTorch_rewrite_complete=False)
    args.output.mkdir(exist_ok=False,parents=True)
    (args.output/'math-report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({key:report[key] for key in ('status','cases','snapshots','exact_word_comparisons','grad_none_whole_buffer_unchanged','source_model_operations')}))
    if differences:
        print(json.dumps(differences[:12]))
        return 1
    return 0


if __name__=='__main__':raise SystemExit(main())
