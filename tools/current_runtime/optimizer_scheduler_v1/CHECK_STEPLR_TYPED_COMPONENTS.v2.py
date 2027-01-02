#!/usr/bin/env python3
"""Execute fixed HIA scalar bodies in the unchanged source VM.
The oracle is this CPython process's scalar expressions, not an executed Torch
reference. No Owner, tensor fixture, malformed wire or native process is used.
"""
import argparse,hashlib,json,math,os,re,resource,signal,struct,sys,time,traceback,types,zlib
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta'
VM=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-admission-v1/prepared-source-v7-v1/frozen/ORIGINAL_SOURCE_VM.py')
SOURCE_PIN=(16159055,'e6e1a3cae38825eeb46d49898181852bc145e218b9e31afa8b37f76047d3c3b1')
VM_PIN=(7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c')
MASK=(1<<64)-1
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b);f.flush()
    assert p.read_bytes()==b
def scalar(x):
    if type(x)is float:return {'type':'float','hex':struct.pack('<d',x).hex()}
    if type(x)is bool:return {'type':'bool','value':x}
    assert type(x)is int
    return {'type':'int','decimal':str(x)}
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]if type(x)is float else int(x)&MASK
def kind(x):return 0 if type(x)is float else 2 if type(x)is bool else 1
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',required=True);a=ap.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
    start,cpu=time.monotonic(),time.process_time();report={'schema':'heptatorch.steplr.typed-scalar-component-vm.v1','status':'FAIL','Torch_executed':False,'native_executed':False,'source_VM_executed':False,'Owner_or_tensor_fixtures_used':False,'cases':[],'limits':{'CPU':90,'wall':120,'outer':150,'AS':2147483648,'VM_steps_per_case':20000000},'hard_cgroup_qualification':False}
    try:
        raw=SOURCE.read_bytes();vraw=VM.read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==SOURCE_PIN;assert(len(vraw),hashlib.sha256(vraw).hexdigest())==VM_PIN
        defs={m.group(1):m.group(0)for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n',raw.decode(),re.M|re.S)};assert len(defs)==4648
        names=set();pending=['steplr_value_v1'];call=re.compile(r'"function":"([A-Za-z_][A-Za-z_0-9]*)"')
        while pending:
            n=pending.pop()
            if n in names:continue
            assert n in defs,n;names.add(n);pending.extend(call.findall(defs[n]))
        texts={n:defs[n]for n in sorted(names)};write(out/'COMPLETE_HIA_CLOSURE.json',enc(texts));m=types.ModuleType('unchanged_original_source_VM');m.__file__=str(VM);exec(compile(vraw,str(VM),'exec'),m.__dict__);cache={n:m.parse(b)for n,b in texts.items()}
        # (mode, epoch, period, gamma, current, initial). All inputs are lawful
        # scalar arguments and the work buffer is an independent arithmetic area.
        tests=[(1,7,2,0.1,0.37,0.37),(1,-3,2,-0.5,0.37,0.37),(1,-1,2,0.0,0.37,0.37),(1,200,2,3,0.37,0.37),(1,2000,2,3,0.37,0.37),(1,34,2,-3,0.37,0.37),(1,10,2,2,2,2),(1,-6,2,2,2,2),(0,0,2,0.1,1,2),(0,4,2,-2,3,2),(0,4,2,False,True,True),(1,4,0,2,2,2),(0,0,0,2,1,1),(0,4,2,float('inf'),0.0,0.0),(1,3,-2,2,0.37,0.37),(1,0,2,0,2,2),(0,3,2,-0.5,True,True),(1,2,2,1e308,0.37,0.37)]
        plan=[{'case':i,'mode':v[0],'epoch':str(v[1]),'period':str(v[2]),'gamma':scalar(v[3]),'current':scalar(v[4]),'base':scalar(v[5])}for i,v in enumerate(tests)];write(out/'PREDECLARED_CASES.json',enc(plan));report.update(source=pin(raw),original_VM=pin(vraw),closure_functions=len(texts),planned_cases=len(tests),source_VM_executed=True,reference='Independent actual CPython scalar expressions, not Torch/LRScheduler execution')
        for i,(mode,epoch,period,gamma,current,base)in enumerate(tests):
            row={'case':i,'spec':plan[i],'status':'FAIL'};work=bytearray(4096);v=m.VM(texts);v.parsed=cache;exception=None
            try:
                expected=(current if epoch==0 or epoch%period!=0 else current*gamma)if mode==0 else base*gamma**(epoch//period);row['expected']=scalar(expected);expected_error=0
            except BaseException as e:
                row['expected_error']={'type':type(e).__name__,'message':str(e)};expected_error=1 if period==0 else 2 if isinstance(e,ZeroDivisionError)else 5 if type(gamma)is int and isinstance(e,OverflowError)else 3 if isinstance(e,OverflowError)else -1
            try:
                result=v.run('steplr_value_v1',[work,128,mode,epoch&MASK,period&MASK,word(gamma),kind(gamma),word(current),kind(current),word(base),kind(base)])
                error,tag=struct.unpack_from('<QQ',work,128);row['actual_error']=error;row['actual_kind']=tag;row['actual_word']=str(result)
                if error==0:
                    assert tag in(0,1,2)
                    actual=struct.unpack('<d',struct.pack('<Q',result))[0]if tag==0 else bool(result)if tag==2 else result-(1<<64)if result>>63 else result
                    row['actual']=scalar(actual)
                row['status']='PASS'if error==expected_error and(error!=0 or row['actual']==row['expected'])else'FAIL_SCALAR_DIFFERENCE'
            except BaseException as e:row['failure']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc(),'hia_stack':getattr(e,'hia_stack',None)}
            trace={'steps':v.steps,'calls':dict(v.calls),'blocks':[[list(k),n]for k,n in sorted(v.blocks.items())],'returns':v.returns,'stores':v.stores,'work_initial_hex':bytes(4096).hex(),'work_final_hex':bytes(work).hex()};tr=enc(trace);packed=zlib.compress(tr,6);write(out/('case-%02d.TRACE.json.zlib'%i),packed);row.update(trace={'encoded':pin(packed),'decoded':pin(tr)},steps=v.steps);report['cases'].append(row);write(out/('case-%02d.json'%i),enc(row));print(json.dumps({'case':i,'status':row['status'],'steps':v.steps}),flush=True)
            del v,trace,tr,packed
        special_path=ROOT/'CPYTHON_SCALAR_SPECIALS.v1.json';special_raw=special_path.read_bytes();assert(len(special_raw),hashlib.sha256(special_raw).hexdigest())==(12293,'58a2f2ffd75771edde0d1f5d090c69b371c70e0a9ac1e05ffe6eaedc623d6151')
        special=json.loads(special_raw);report['special_cases']=[]
        for index,sp in enumerate(special['rows']+special['powers']):
            buf=bytearray(4096);sv=m.VM(texts);sv.parsed=cache
            if index<len(special['rows']):
                result=sv.run('steplr_mul64_v1',[int(sp['left']),int(sp['right'])]);expected=sp['multiply_hex']
            else:
                result=sv.run('steplr_power_integer_v1',[buf,128,int(sp['base']),abs(sp['exponent']),int(sp['exponent']<0)]);expected=sp['result']
            actual=struct.pack('<Q',result).hex();row={'case':index,'spec':sp,'actual_hex':actual,'expected_hex':expected,'status':'PASS'if actual==expected else'FAIL_SCALAR_DIFFERENCE','steps':sv.steps}
            tr=enc({'calls':dict(sv.calls),'blocks':[[list(k),n]for k,n in sorted(sv.blocks.items())],'returns':sv.returns,'stores':sv.stores,'work_initial_hex':bytes(4096).hex(),'work_final_hex':bytes(buf).hex()});packed=zlib.compress(tr,6);write(out/('special-%03d.TRACE.json.zlib'%index),packed);row['trace']={'encoded':pin(packed),'decoded':pin(tr)};report['special_cases'].append(row)
        assert special_path.read_bytes()==special_raw
        report['completed_special_cases']=len(report['special_cases']);report['passed_special_cases']=sum(x['status']=='PASS'for x in report['special_cases']);assert report['completed_special_cases']==97
        assert SOURCE.read_bytes()==raw and VM.read_bytes()==vraw
        report['whole_source_VM_after_equal']=True;report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS'for x in report['cases']);report['status']='PASS_COMPLETE_TYPED_SCALAR_COMPONENTS'if report['passed_cases']==len(tests)and report['passed_special_cases']==97 else'FAIL_COMPLETE_TYPED_SCALAR_DIFFERENCES'
    except BaseException as e:report['failure']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}
    report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    if report['status'].startswith('PASS')and(report['CPU_seconds']>90 or report['wall_seconds']>120):report['status']='FAIL_OBSERVED_RESOURCE_BOUND'
    write(out/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ('status','completed_cases','passed_cases','CPU_seconds','wall_seconds','failure')}),flush=True);return 0 if report['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
