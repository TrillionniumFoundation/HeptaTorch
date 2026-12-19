#!/usr/bin/env python3
"""Complete public Storage layout and response-boundary component qualification."""
import argparse,hashlib,importlib.util,json,re,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with path.open('xb')as f:f.write(raw)
    return pin(raw)
def source_admission(source,inputs):
    inverse_proof=validate_successor(inputs)
    bodies={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',source,re.M)}
    route=inputs.bind(HERE/'basis/public-binary-route.hepta')
    need(bodies['softmin_protocol_previous_command']==route,'complete actual public binary dispatcher matches the frozen opcode2 route')
    expected=json.loads(inputs.bind(HERE/'storage/added-functions.json'))
    need(len(expected)==11 and all(bodies[n]==b.encode()for n,b in expected.items()),'all eleven complete frozen Storage functions')
    spec=importlib.util.spec_from_file_location('storage_header_interpreter',HERE/'storage/packet_interpreter.py')
    I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
    import struct
    raw=b'HTSTOR01'+struct.pack('<3Q',1,96,1)+struct.pack('<8Q',96,1,3,0,0,0,0,0)
    need(I.interpret('frame_valid',(raw,),bodies)==0,'actual outer frame route accepts the selected Storage version')
    trace=[];opaque=(object(),object(),object());result=I.interpret('entry',(raw,*opaque),bodies,trace)
    need(result==173 and len(trace)==1 and trace[0][0]=='publicstorage_entry_v1'and
         all(a is b for a,b in zip(trace[0][1],(raw,*opaque))),'actual outer entry reaches Storage with the original arguments')
    return dict(source=pin(source),functions=len(bodies),complete_storage_bodies={n:pin(b.encode())for n,b in expected.items()},
                actual_frame_and_entry_source_routes_checked=True,public_binary_dispatcher=pin(route),whole_source_inverses=inverse_proof)

def validate_successor(inputs):
    proofs={}
    for name in ('observer.py','qualify.py'):
        original=inputs.bind(HERE/'basis'/('v1-'+name))
        current=inputs.bind(HERE/name)
        recipe=json.loads(inputs.bind(HERE/'inverses'/(name+'.json')))
        need(pin(original)==recipe['original'] and pin(current)==recipe['current'],'complete source inverse pins: '+name)
        forward=original
        for edit in recipe['edits']:
            before=edit['before'].encode();after=edit['after'].encode()
            need(forward.count(before)==1,'unique complete forward source edit: '+name)
            forward=forward.replace(before,after,1)
        need(forward==current,'whole successor source derived: '+name)
        reverse=current
        for edit in reversed(recipe['edits']):
            before=edit['before'].encode();after=edit['after'].encode()
            need(reverse.count(after)==1,'unique complete reverse source edit: '+name)
            reverse=reverse.replace(after,before,1)
        need(reverse==original,'whole original source restored: '+name)
        proofs[name]=dict(original=pin(original),current=pin(current),edits=len(recipe['edits']))
    return proofs

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('binary','source','output'):ap.add_argument('--'+name,type=Path,required=True)
    for name in ('binary-sha256','source-sha256','source-lock-sha256'):ap.add_argument('--'+name,required=True)
    ap.add_argument('--phase',choices=('source','native','pure'),required=True);ap.add_argument('--native-directory',type=Path)
    a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated public component checker')
    for value in (a.binary_sha256,a.source_sha256,a.source_lock_sha256):need(re.fullmatch('[0-9a-f]{64}',value),'complete explicit input SHA')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    sys.path[:0]=[str(HERE),str(HERE/'basis')]
    import common
    inputs=common.Inputs();lockraw=inputs.bind(HERE/'source-lock.json',a.source_lock_sha256);lock=json.loads(lockraw)
    need(lock['schema']=='heptatorch.public-storage-layout164.source.v1'and
         set(lock['files'])=={p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()and p.name!='source-lock.json'}and
         all(not p.is_symlink()for p in HERE.rglob('*')),'complete closed ordinary public source package')
    for name,wanted in lock['files'].items():
        raw=inputs.bind(HERE/name,wanted)
        if name.endswith('.py'):compile(raw,str(HERE/name),'exec',dont_inherit=True,optimize=0)
    basis=json.loads(inputs.bind(HERE/'basis-lock.json'))
    for row in basis:inputs.bind(HERE/row['path'],{k:row[k]for k in ('bytes','sha256')})
    rawsource=inputs.bind(a.source.resolve(),a.source_sha256);rawnative=inputs.bind(a.binary.resolve(),a.binary_sha256)
    need(0<len(rawnative)<=16777216,'original whole image capacity')
    common.NATIVE=a.binary_sha256;common.NATIVE_BYTES=len(rawnative)
    from transport import Live,Replay
    from population import population
    from observer import Observer
    source_proof=source_admission(rawsource,inputs);save(out/'source-admission.json',source_proof)
    plans=population();save(out/'cases.json',plans)
    if a.phase=='source':
        report=dict(status='PASS_PUBLIC_STORAGE164_SOURCE_ONLY',cases=164,source_admission=source_proof,
                    source=pin(rawsource),native=pin(rawnative),inputs_rechecked=inputs.recheck(),inputs=inputs.records,
                    native_executed=False,Torch_executed=False,original14_qualified=False,original35_qualified=False)
        save(out/'report.json',report);print(json.dumps({k:report[k]for k in ('status','cases')}),flush=True);return 0
    need(a.phase!='pure'or a.native_directory is not None,'complete original native raw for pure replay')
    root=a.native_directory.resolve(strict=True)if a.phase=='pure'else out
    deadline=time.monotonic()+1200;results=[]
    for index,p in enumerate(plans):
        need(time.monotonic()<deadline,'original1200-second public component group limit');folder=root/('case-%03d'%index)
        row=dict(index=index,status='FAIL',plan=p);session=observer=None
        try:
            session=Replay(folder,inputs)if a.phase=='pure'else Live(a.binary.resolve(),folder,inputs,deadline)
            observer=Observer(session);row['observed']=observer.layout(p['case'])if p['kind']=='layout'else observer.capacity(p)
            row['status']='PASS'
        except BaseException:row['error']=traceback.format_exc()
        finally:
            if session:
                try:row['process']=session.finish()
                except BaseException:row.update(status='FAIL',finish_error=traceback.format_exc())
            row['frames']=session.frames if session else 0;row['checks']=observer.checks if observer else 0
        if a.phase=='pure':need(json.loads(inputs.bind(folder/'result.json'))==row,'entire native result reproduced from every raw public request/response')
        else:save(folder/'result.json',row)
        results.append(row)
        if row['status']=='FAIL'or index%20==0:print(json.dumps({k:row.get(k)for k in ('index','status','frames','error')}),flush=True)
    unchanged=inputs.recheck();ok=all(r['status']=='PASS'for r in results)
    report=dict(schema='heptatorch.public-storage-layout164.component.v1',status='PASS'if ok else'FAIL',phase=a.phase,
                cases=164,passed=sum(r['status']=='PASS'for r in results),failed=sum(r['status']!='PASS'for r in results),
                frames=sum(r['frames']for r in results),checks=sum(r['checks']for r in results),rows=results,
                source=pin(rawsource),native=pin(rawnative),source_admission=source_proof,inputs_rechecked=unchanged,inputs=inputs.records,
                normal_public_stdio_only=True,process_memory_accessed=False,Torch_executed=False,
                original14_qualified=False,original35_qualified=False,original_cold_custody_admission_run=False,
                reduction_Storage_Torch_qualification='separate pending fixed-reference8 matrix')
    save(out/'report.json',report);print(json.dumps({k:report[k]for k in ('status','phase','cases','passed','failed','frames','checks')},sort_keys=True),flush=True)
    return int(not ok)
if __name__=='__main__':raise SystemExit(main())
