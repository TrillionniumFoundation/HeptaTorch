#!/usr/bin/env python3
"""Execute the frozen complete finite matrix against a native HIA math fixture.

Every next step uses the previous actual native state. Python supplies only
initial zero state, raw option/gradient words and observation/transport logic.
The ordinary process supervisor owns the enclosing timeout and descendants.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import time
import traceback

HERE=Path(__file__).resolve().parent
CASES={'bytes':18594,'sha256':'0921907c416db77e70e2ecb23f974db9160cc0b0fbc8646cb1789854e289b18f'}
REFERENCE={'bytes':110229,'sha256':'0a8feb76f225e47f1a20fd9c1d99319e53d338ccb31f172da44d25ba7cb3f058'}
CUSTODY={'bytes':2842,'sha256':'ac990aa4a07d2161f1b63ac886a65adf386f3d603e5eba834bcf190e8c665037'}
REQUEST_MAGIC=3688527548797375560
REPLY_MAGIC=3688536413609874504


def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def f32(value):return struct.unpack('<I',struct.pack('<f',value))[0]
def f64(value):return struct.unpack('<Q',struct.pack('<d',value))[0]
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('native','build-report','fixture-proof','reference','reference-custody','output'):
        ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.rmsprop-math.native-finite.v1',status='FAIL_RETAINED',
        fixture_only=True,whole_3487_runtime_qualified=False,public_RMSprop_API_qualified=False,
        full_PyTorch_rewrite_complete=False,Torch_executed_here=False)
    inputs={};child=None;native_terminal=None;frames=0;rows=[];differences=[]
    comparisons=none_skips=gradient_unchanged=optional_unchanged=0
    try:
        def admit(path,want=None):
            raw=path.read_bytes();actual=pin(raw)
            if want is not None:need(actual==want,'complete fixed input '+str(path))
            inputs[str(path.resolve())]=actual;return raw
        admit(Path(__file__))
        cases=json.loads(admit(HERE/'cases.json',CASES))
        reference=json.loads(admit(a.reference,REFERENCE));custody=json.loads(admit(a.reference_custody,CUSTODY))
        need(custody['status']=='PASS_FIXED_REFERENCE_CUSTODY_AND_FINITE_OBSERVATION' and
             custody['entire_before_after_custody_equal'] and custody['lock_released'] and custody['reference']==REFERENCE,
             'complete original fixed reference custody')
        need(reference['case_source']==CASES and reference['torch_version']=='2.15.0+cpu' and
             reference['torch_git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and
             reference['cpu_capability']=='AVX2','same frozen reference arithmetic profile')
        build=json.loads(admit(a.build_report));proof=json.loads(admit(a.fixture_proof))
        native_pin=pin(admit(a.native))
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged'] and not build['objects_reused'] and
             build['source_sha256']==proof['fixture_source']['sha256'] and build['functions']==proof['functions'] and
             build['native_sha256']==native_pin['sha256'] and build['native_bytes']==native_pin['bytes'],
             'same source-qualified fresh native fixture')
        need(proof['status']=='PASS_FINITE_FIXTURE_SOURCE_ONLY' and proof['unchanged_math_function_count']==32 and
             proof['unchanged_new_math_helper_count']==16,'complete frozen mathematical body closure')
        need(len(cases['cases'])==26 and len(reference['rows'])==26,'all frozen cases')
        started=time.monotonic()
        with (a.output/'native.stderr').open('xb') as err, (a.output/'native.stdin.bin').open('xb') as sent, (a.output/'native.stdout.bin').open('xb') as received:
            child=subprocess.Popen([str(a.native.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                stderr=err,cwd=a.output,env={'PATH':''},bufsize=0)
            native_pid=child.pid
            def exact(count):
                parts=[];left=count
                while left:
                    part=child.stdout.read(left)
                    need(bool(part),'complete native output frame before EOF')
                    received.write(part);parts.append(part);left-=len(part)
                return b''.join(parts)
            def exchange(memory,case,operation,present):
                nonlocal frames
                options=case['options'];n=len(case['initial']);header=bytearray(160)
                struct.pack_into('<4Q',header,0,REQUEST_MAGIC,0,len(header)+len(memory),0)
                struct.pack_into('<4Q',header,32,len(memory),n,present,operation)
                struct.pack_into('<9Q',header,64,
                    *[f64(options[k]) for k in ('lr','alpha','eps','weight_decay','momentum')],
                    int(options['centered']),int(options['maximize']),cases['lerp_vector_width'],int(case['step_f64']))
                struct.pack_into('<Q',header,136,frames)
                payload=bytes(header)+bytes(memory)
                packet=b'HTOWNR01'+struct.pack('<Q',len(payload))+payload
                sent.write(packet);sent.flush()
                child.stdin.write(packet);child.stdin.flush()
                outer=exact(16)
                need(outer[:8]==b'HTOWNS01','normal complete fixture output framing')
                count=struct.unpack_from('<Q',outer,8)[0]
                need(count==64+len(memory),'exact complete mathematical payload size')
                response=exact(count);fields=struct.unpack_from('<8Q',response,0)
                expected_result=2 if operation==0 else 3 if operation==2 else present
                need(fields==(REPLY_MAGIC,3,1,0,len(memory),expected_result,frames,n),'normal fixture reply fields')
                frames+=1
                return bytearray(response[64:])
            for case_index,case in enumerate(cases['cases']):
                target=reference['rows'][case_index]
                need(target['spec']==case,'whole frozen reference case correspondence')
                n=len(case['initial']);span=max(n,1)*4+64
                p,g,v,avg,buf=[256+i*span for i in range(5)]
                memory=bytearray(256+5*span)
                for i,value in enumerate(case['initial']):struct.pack_into('<I',memory,p+4*i,f32(value))
                initial=bytes(memory);memory=exchange(memory,case,0,0)
                options=case['options']
                expected_config=[f32(options['lr']),f32(options['alpha']),f32(1.0-options['alpha']),
                    f32(options['eps']),f32(options['weight_decay']),f32(options['momentum']),
                    int(options['centered']),int(options['maximize']),int(options['weight_decay']!=0),
                    int(options['momentum']>0),cases['lerp_vector_width'],int(case['step_f64'])]
                need(list(struct.unpack_from('<12Q',memory,0))==expected_config,'native F64-to-F32 configuration')
                need(memory[96:]==initial[96:],'configuration touches only the declared record')
                initialized=False;active_steps=0;cycles=[]
                for index,gradient in enumerate(case['gradients']):
                    if gradient is not None:
                        for i,value in enumerate(gradient):struct.pack_into('<I',memory,g+4*i,f32(value))
                    before=bytes(memory)
                    memory=exchange(memory,case,1,int(gradient is not None))
                    if gradient is None:
                        need(bytes(memory)==before,'native grad=None complete mathematical buffer unchanged')
                        none_skips+=1
                    else:initialized=True;active_steps+=1
                    need(memory[g:g+4*n]==before[g:g+4*n],'native input gradient unchanged')
                    gradient_unchanged+=1
                    for enabled,address in ((options['centered'],avg),(options['momentum']>0,buf)):
                        if not enabled:
                            need(memory[address:address+4*n]==before[address:address+4*n],
                                 'native disabled mathematical state unchanged')
                            optional_unchanged+=1
                    words=lambda address:list(struct.unpack_from('<'+'I'*n,memory,address))
                    state={}
                    if initialized:
                        word=struct.unpack_from('<Q' if case['step_f64'] else '<I',memory,128)[0]
                        need(word==(f64(float(active_steps)) if case['step_f64'] else f32(float(active_steps))),
                             'native scalar step increments once per present parameter gradient')
                        state=dict(step=[word],square_avg=words(v))
                        if options['momentum']>0:state['momentum_buffer']=words(buf)
                        if options['centered']:state['grad_avg']=words(avg)
                    observed=dict(index=index,gradient_is_none=gradient is None,parameter=words(p),
                        gradient=None if gradient is None else words(g),state=state,
                        step_dtype=None if not initialized else ('torch.float64' if case['step_f64'] else 'torch.float32'))
                    cycles.append(observed);want=target['cycles'][index]
                    for field in ('index','gradient_is_none','step_dtype'):
                        if observed[field]!=want[field]:differences.append(dict(case=case['name'],cycle=index,field=field,actual=observed[field],expected=want[field]))
                    wanted={'parameter':want['parameter'],**{'state.'+k:x for k,x in want['state'].items()}}
                    actual={'parameter':observed['parameter'],**{'state.'+k:x for k,x in observed['state'].items()}}
                    if want['gradient'] is not None:wanted['gradient']=want['gradient'];actual['gradient']=observed['gradient']
                    need(set(wanted)==set(actual),'entire allocated mathematical state inventory')
                    for field,expected in wanted.items():
                        need(len(actual[field])==len(expected),'whole finite tensor value count')
                        for lane,(got,expected_word) in enumerate(zip(actual[field],expected)):
                            comparisons+=1
                            if got!=expected_word:differences.append(dict(case=case['name'],cycle=index,field=field,lane=lane,actual_bits=got,expected_bits=expected_word))
                rows.append(dict(name=case['name'],cycles=cycles))
            control=exchange(bytearray(256),cases['cases'][0],2,0)
            control_words=list(struct.unpack_from('<6Q',control,0))
            expected_controls=[f32(-0.5),f32(1.0-0.99),f32(16777216.0),f64(16777217.0),f32(16777216.0),f64(16777216.0)]
            need(control_words==expected_controls,'native independent scalar recurrence controls')
            epsilon=next(row for row in rows if row['name']=='epsilon_after_sqrt')['cycles'][0]
            need(epsilon['parameter']==[f32(0.6)] and epsilon['state']['square_avg']==[f32(4.0)],
                 'native epsilon-after-sqrt independent closed form')
            child.stdin.close()
            tail=child.stdout.read();received.write(tail)
            need(not tail,'native complete output has no trailing bytes')
            code=child.wait(timeout=15)
            native_terminal=dict(pid=native_pid,exit_code=code,stdout_EOF=True,stderr_EOF=True,
                                 elapsed_seconds=time.monotonic()-started)
            need(code==0,'normal native fixture termination')
        need((a.output/'native.stderr').stat().st_size==0,'native finite execution has no stderr')
        need(frames==151 and len(rows)==26 and sum(len(r['cycles']) for r in rows)==124 and
             comparisons==1931 and none_skips==41,'unreduced frozen matrix and all native state words')
        for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,'unchanged complete input '+path)
        report.update(status='FAIL_NATIVE_FINITE_RMSPROP_MATH_ONLY' if differences else 'PASS_NATIVE_FINITE_RMSPROP_MATH_ONLY',
            source=proof['fixture_source'],production_math_helpers=proof['helpers'],math_closure=proof['complete_math_closure'],
            native=native_pin,fixture_functions=proof['functions'],HIA_native_compiled=True,HIA_native_executed=True,
            cases=26,snapshots=124,exact_word_comparisons=comparisons,differences=differences,
            grad_none_whole_buffer_unchanged=none_skips,input_gradient_unchanged_snapshots=gradient_unchanged,
            disabled_state_unchanged_snapshots=optional_unchanged,native_configurations=26,native_frames=frames,
            native_controls=control_words,closed_form_control_frame_count=1,
            next_step_uses_previous_actual_native_state=True,state_initialized_by_test_caller=True,
            public_optimizer_lifecycle_tested=False,inputs_unchanged=True,inputs=inputs,rows=rows)
    except BaseException:
        report['error']=traceback.format_exc()
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try:child.wait(timeout=5)
            except subprocess.TimeoutExpired:child.kill();child.wait(timeout=5)
        report['native_terminal']=native_terminal
        report['transport_files']={name:pin((a.output/name).read_bytes()) for name in
            ('native.stdin.bin','native.stdout.bin','native.stderr') if (a.output/name).exists()}
        save(a.output/'math-report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','cases','snapshots','exact_word_comparisons','native_frames','error')}),flush=True)
    return int(report['status']!='PASS_NATIVE_FINITE_RMSPROP_MATH_ONLY')


if __name__=='__main__':raise SystemExit(main())
