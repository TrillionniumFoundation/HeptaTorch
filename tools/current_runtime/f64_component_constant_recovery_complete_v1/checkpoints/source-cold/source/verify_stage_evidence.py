"""Read restored complete source/cold records; optional source rebuild, never native."""
import argparse, copy, gc, hashlib, json, os, stat, struct, subprocess, sys, time, types
from pathlib import Path

ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
SOURCE='cfad9bae14b823db1c0bc57b55b80a5729f13508f47c63c7f92b4f1f4a136cf0'
IMAGE='a35d8f5647928297b438d7c049b50dbb1c6d70ed053b98ebd54d320589c27767'
MANIFEST='93840d3ade3250224057315d2fdefffe7a78c369e1bc28e1d1747ac16454d684'
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value): return (json.dumps(value,indent=2,sort_keys=True)+'\n').encode()
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('originals','index','output'): p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--replay',action='store_true');a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False);seen={};registrations=[];children=[]
    def read(path,expected=None):
        q=Path(path).resolve(strict=True);s=q.lstat();assert stat.S_ISREG(s.st_mode) and not q.is_symlink()
        physical={k:getattr(s,k)for k in ATTRS};raw=q.read_bytes();assert physical=={k:getattr(q.lstat(),k)for k in ATTRS}
        if expected is not None: assert pin(raw)=={k:expected[k]for k in ('bytes','sha256')},str(q)
        row={**pin(raw),'physical':physical};assert str(q)not in seen or seen[str(q)]==row;seen[str(q)]=row;return raw
    def save(name,value):
        q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True)
        with q.open('xb')as f:f.write(enc(value));f.flush();os.fsync(f.fileno())
    def run(label,args):
        d=a.output/label;d.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)]
        save(label+'/request.json',dict(argv=argv,cwd='/tmp',timeout_seconds=180));start=time.monotonic()
        with (d/'stdout.bin').open('xb')as so,(d/'stderr.bin').open('xb')as se:
            child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=so,stderr=se)
            save(label+'/started.json',dict(pid=child.pid));timed_out=False
            try:code=child.wait(timeout=180)
            except subprocess.TimeoutExpired:child.kill();code=child.wait();timed_out=True
        result=dict(exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,stdout=pin(read(d/'stdout.bin')),stderr=pin(read(d/'stderr.bin')),stdout_EOF=True,stderr_EOF=True)
        save(label+'/terminal.json',result);children.append(dict(label=label,**result));assert code==0 and not timed_out,result
    index=json.loads(read(a.index));mapping={r['original']:r for r in index['files']};assert len(mapping)==index['count']
    def register(path,expected,label):
        row=mapping[path];assert all(row[k]==expected[k]for k in ('bytes','sha256')),(label,path)
        if 'physical'in expected:
            ph=expected['physical'];ph=dict(zip(ATTRS,ph,strict=True))if isinstance(ph,list)else ph
            assert ph==row['physical'],(label,path)
        read(a.originals/row['logical'],expected);registrations.append(dict(path=path,logical=row['logical'],label=label))
    D=a.originals/'reexecution';R=a.originals/'restored-source/restored';C=D/'materialized-v1/candidate';S=C/'tools/current_runtime/source';B=D/'cold-v1/native'
    report=json.loads(read(D/'materialized-v1/report.json'));assert report['runtime']['sha256']==SOURCE and report['manifest']['sha256']==MANIFEST
    assert report['functions']==3816 and report['external_calls']==32365 and report['inputs']==58
    assert all(report[k]for k in ('all_inputs_unchanged','whole_runtime_inverse','whole_unit_inverse','whole_manifest_inverse','call_graph_acyclic'))
    for row in json.loads(read(D/'materialized-v1/inputs.json')):register(row['path'],row,'source58')
    build=json.loads(read(B/'build.json'));assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged'] and not build['objects_reused']
    assert build['source_sha256']==SOURCE and build['native_sha256']==IMAGE
    assert len(build['inputs'])==37 and len(build['units'])==31 and len(build['processes'])==32
    for path,row in build['inputs'].items():register(path,row,'cold37')
    bpath=C/'tools/current_runtime/build.py';raw=read(bpath);assert pin(raw)['sha256']=='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
    builder=types.ModuleType('original_builder');builder.__file__=str(bpath);exec(compile(raw,str(bpath),'exec'),builder.__dict__)
    manifest=json.loads(read(S/'manifest.json'));assert pin(read(S/'manifest.json'))['sha256']==MANIFEST
    def source_read(path,expected=None):
        data=read(path)
        if expected is not None:assert pin(data)['sha256']==expected
        return data
    runtime,units,summary=builder.check_sources(manifest,S,source_read);assert pin(runtime)['sha256']==SOURCE
    assert build['limits']==builder.LIMITS and len(builder.LIMITS)==14
    iraw=read(C/'tools/stack_budget/inspect_stack.py');assert pin(iraw)['sha256']==builder.INSPECTOR
    inspector=types.ModuleType('original_inspector');exec(compile(iraw,'<original_inspector>','exec'),inspector.__dict__)
    objects=[];views=[]
    for (entry,source,parsed),record,proc in zip(units,build['units'],build['processes'][:-1],strict=True):
        name=entry['name'];assert name==record['name']==proc['name'] and record['source_sha256']==pin(source)['sha256']
        obj=read(B/(name+'.o'),dict(bytes=record['object_bytes'],sha256=record['object_sha256']))
        assert pin(source)==dict(bytes=proc['input_bytes'],sha256=proc['input_sha256'])
        assert pin(obj)==dict(bytes=proc['stdout_bytes'],sha256=proc['stdout_sha256'])
        assert proc['started'] and proc['exit_code']==0 and proc['stdout_EOF'] and proc['stderr_EOF'] and proc['stderr_bytes']==0
        assert read(B/(name+'.stderr'))==b'';objects.append(obj);views.append(inspector.inspect(source,obj))
    stack=inspector.longest(views);assert {k:v for k,v in stack.items()if k!='per_function_path_bytes'}==build['stack']
    link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
    assert read(B/'link.request.bin')==link;image=read(B/'heptatorch');assert pin(image)['sha256']==IMAGE and stat.S_IMODE((B/'heptatorch').stat().st_mode)==0o500
    proc=build['processes'][-1];assert proc['name']=='link' and proc['started'] and proc['exit_code']==0 and proc['stderr_bytes']==0 and proc['stdout_EOF'] and proc['stderr_EOF']
    assert pin(link)==dict(bytes=proc['input_bytes'],sha256=proc['input_sha256']) and pin(image)==dict(bytes=proc['stdout_bytes'],sha256=proc['stdout_sha256']) and read(B/'link.stderr')==b''
    save('cold-review.json',dict(status='PASS',source_summary=summary,limits=build['limits'],stack=build['stack'],tools=32,products=66,new_cold=False))
    del objects,views,link,image,runtime,units;gc.collect()
    if a.replay:
        old_raw=read(D/'request.json');old=json.loads(old_raw);new=copy.deepcopy(old)
        for group in ('modified','added'):
            for name,row in new[group].items():
                body=R/'hia/generated-v8'/('after'if group=='modified'else'added')/(name+'.hepta');read(body,row);row['path']=str(body)
        inverse=copy.deepcopy(new)
        for group in ('modified','added'):
            for name in inverse[group]:inverse[group][name]['path']=old[group][name]['path']
        assert enc(inverse)==old_raw;save('request-rebound.json',new);save('request-path-inverse.json',dict(whole_inverse=True,before=pin(old_raw),after=pin(enc(new))))
        target=a.output/'rebuilt';run('source-controller',[R/'source/materialize_v1.py','--basis',a.originals/'basis-candidate','--toolchain',a.originals/'basis-toolchain','--request',a.output/'request-rebound.json','--output',target])
        for name in ['runtime.hepta','manifest.json']+[r['path']for r in manifest['units']]:assert read(target/'candidate/tools/current_runtime/source'/name)==read(S/name),name
    for path,row in list(seen.items()):assert read(path)==Path(path).read_bytes() and seen[path]==row
    save('registered-original-inputs.json',registrations);save('read-inputs.json',seen)
    result=dict(status='PASS_SOURCE_COLD_RECOVERY_STAGE',runtime_sha256=SOURCE,image_sha256=IMAGE,source_rebuilt=a.replay,tools=32,products=66,new_native=False,new_Torch=False,historical_execution_custody_gap=True,source33=False,original35=False,default_changed=False,children=children)
    save('report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
