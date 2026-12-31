"""Compile both actual providers and link the complete64 retained v10 objects.

This is a separate actual three-process combination build.
Its 62 reused objects are read completely
from the already-custodied v10 linker input, not synthesized or refetched.
"""
from pathlib import Path
import hashlib,json,os,resource,signal,struct,subprocess,sys,time,traceback,types

ROOT=Path(__file__).resolve().parent
BASE=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build')
CANON=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source')
PACKAGE=Path('/dev/shm/heptatorch-souget-view-formal-v1/formal-combined/package')
CAND=PACKAGE/'runtime/current110_souget_view_cache/source82/tools/current_runtime/source'
OUT=Path('/dev/shm/heptatorch-souget-view-formal-v1/native-build')
PROVIDERS={'scan3920v1_00':PACKAGE/'tools/current_runtime/current110_souget_view_cache/SOUGET_COMPLETE_FUNCTION_INVERSE.json','scan3920v1_25':PACKAGE/'tools/current_runtime/current110_souget_view_cache/VIEW_COMPLETE_FUNCTION_INVERSE.json'}
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(a,b):raise TimeoutError('original600second build wall limit')
def main():
    need(not OUT.exists(),'fresh recovered actual native attempt');OUT.mkdir();start=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
    signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
    report=dict(schema='heptatorch.souget-view-cache.actual-three-process-build.v1',status='RUNNING',fresh65_qualification=None,SOURCE_qualification=None,original3043_qualification=None,reused_original_objects=62,
                limits=dict(CPU_seconds=600,wall_seconds=600,address_space_bytes=4<<30,maximum_children=3,per_child_seconds=120,nice=os.getpriority(os.PRIO_PROCESS,0)),processes=[])
    watched=[]
    def read(p):
        b=p.read_bytes();watched.append((p,b));return b
    def put(name,b):
        p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(b)
        need(p.read_bytes()==b,'complete own actual output '+name);return p
    try:
        br=read(BASE/'REPORT.json');need(pin(br)==dict(bytes=248184,sha256='05723d2bb0f53a01aa6d8bb72e24b1e2919ef5dc1b66588ff15f59c7146e1c39'),'complete original actual v10 report');baseline=json.loads(br)
        need(baseline['status']=='PASS_DIAGNOSTIC_BUILD_ONLY','original observed diagnostic status')
        image=read(BASE/'heptatorch');need(pin(image)=={k:baseline['native'][k]for k in('bytes','sha256')},'whole existing native baseline')
        link=read(BASE/'linker.input');need(pin(link)==baseline['processes'][1]['input'],'complete existing64 linker input')
        need(link[:8]==b'HIACGS01'and struct.unpack_from('<3Q',link,8)==(64,4,0)and link[32:36]==b'step','original whole link envelope and entry')
        objects=[];at=36
        for row in baseline['complete64_objects']:
            need(at+8<=len(link),'whole object prefix');n=struct.unpack_from('<Q',link,at)[0];at+=8;obj=link[at:at+n];at+=n
            need(pin(obj)==row['object'],'every whole original64 object '+row['name']);objects.append(obj)
        need(len(objects)==64 and at==len(link),'entire original link object population and EOF')
        owner=read(BASE/'compiler.input');need(pin(owner)==dict(bytes=47552,sha256='fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'),'exact v10 Owner implementation')
        builder=read(Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/candidate/build.py'));need(pin(builder)==dict(bytes=18797,sha256='96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'),'unchanged v10 full source checker')
        B={'__name__':'view_sync_recovered_builder','__file__':str(CANON.parent/'build.py')};exec(compile(builder,B['__file__'],'exec'),B)
        m=json.loads(read(CAND/'manifest.json'));m['name']='heptatorch-v10-souget-view-cache-diagnostic-v1'
        for row in m['units']:
            if row['name']=='owners':row['sha256']=pin(owner)['sha256']
        put('manifest.json',enc(m));reads=[]
        def bind(p,expected):
            name=p.relative_to(CANON).as_posix()
            if name=='units/owners.hepta':b=owner
            elif name=='runtime.hepta'or name in['units/'+x+'.hepta'for x in PROVIDERS]:b=read(CAND/name)
            else:b=read(CANON/name)
            need(pin(b)['sha256']==expected,'whole64 candidate source '+name);reads.append(dict(logical=name,**pin(b)));return b
        _,units,summary=B['check_sources'](m,CANON,bind);need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'all64 units and4470 core bodies')
        inspector_raw=read(Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/inspect_stack.py'));need(pin(inspector_raw)['sha256']==B['INSPECTOR'],'unchanged original stack inspector')
        inspector=types.ModuleType('original_view_sync_stack_inspector');exec(compile(inspector_raw,'<original-inspector>','exec'),inspector.__dict__)
        for name,size,sha in [('compiler',729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),('linker',450560,'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322')]:
            tool=read(BASE/name);need(pin(tool)==dict(bytes=size,sha256=sha),'whole original native tool '+name);put(name,tool).chmod(0o500)
        launched=[]
        def audit(event,args):
            if event=='subprocess.Popen':
                exe,argv,cwd,env=args;expected=OUT/('compiler'if len(launched)<2 else'linker')
                need(len(launched)<3 and str(exe)==str(expected)and argv==[str(expected)]and cwd==OUT and env=={'PATH':''},'three exact own original native tools')
                launched.append(dict(argv=argv,cwd=str(cwd),env=env))
            elif event in('os.system','os.exec','os.posix_spawn')or event.startswith('socket.'):raise RuntimeError('no extra native children or network')
        sys.addaudithook(audit)
        def run(name,body,tool=None):
            put(name+'.input',body);before=time.monotonic();p=subprocess.run([str(OUT/(tool or name))],input=body,capture_output=True,cwd=OUT,env={'PATH':''},timeout=120)
            put(name+'.stdout',p.stdout);put(name+'.stderr',p.stderr)
            report['processes'].append(dict(name=name,**launched[-1],elapsed_seconds=time.monotonic()-before,exit_code=p.returncode,input=pin(body),stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True))
            need(p.returncode==0 and not p.stderr,'actual compiler/linker clean success '+name);return p.stdout
        actuals=[];views=[]
        for i,((row,source,parsed),prior)in enumerate(zip(units,baseline['complete64_objects'])):
            name=row['name'];need(name==prior['name'],'original ordered64')
            if name in PROVIDERS:
                old_unit=read(CANON/('units/'+name+'.hepta'));need(pin(old_unit)==prior['source'],'old provider exactly bound to actual v10 object')
                relation=json.loads(read(PROVIDERS[name]));old=relation['before']['whole_utf8'].encode();new=relation['after']['whole_utf8'].encode()
                need(old_unit.count(old)==1 and old_unit.replace(old,new)==source,'whole provider one-body replacement');objects[i]=run('compiler_'+name,source,'compiler')
            else:need(pin(source)==prior['source'],'every other full source remains exact original v10 '+name)
            need(len(objects[i])<=B['LIMITS']['object_bytes'],'unchanged original object cap')
            views.append(inspector.inspect(source,objects[i]));actuals.append(dict(name=name,source=pin(source),object=pin(objects[i]),fresh_compilation=name in PROVIDERS))
        longest=inspector.longest(views);need(longest['maximum_path_bytes']<=B['LIMITS']['stack_path_bytes'],'original complete stack path cap')
        request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
        need(len(request)<=B['LIMITS']['link_bytes'],'unchanged whole link byte cap');new_image=run('linker',request)
        need(len(new_image)<=B['LIMITS']['image_bytes']and new_image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',new_image,16)[0]==2,'unchanged original16MiB image cap and type')
        put('heptatorch',new_image).chmod(0o500)
        for p,b in watched:need(p.read_bytes()==b,'whole original input remains unchanged '+str(p))
        report.update(status='PASS_DIAGNOSTIC_BUILD_ONLY',native=dict(path=str(OUT/'heptatorch'),**pin(new_image)),baseline_native=pin(image),baseline_report=pin(br),original_complete_link_input=pin(link),
                      source_summary=summary,all14_original_limits=B['LIMITS'],complete64_objects=actuals,complete64_stack=longest,complete_source_reads=reads,
                      watched_inputs=[dict(path=str(p),**pin(b))for p,b in watched],all_inputs_unchanged=True)
    except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);put('REPORT.json',raw);(ROOT/'NATIVE_BUILD_REPORT.json').write_bytes(raw)
        print(json.dumps(dict(status=report['status'],report=pin(raw),native=report.get('native'),error=report.get('error')),sort_keys=True))
    return int(report['status']!='PASS_DIAGNOSTIC_BUILD_ONLY')
if __name__=='__main__':raise SystemExit(main())
