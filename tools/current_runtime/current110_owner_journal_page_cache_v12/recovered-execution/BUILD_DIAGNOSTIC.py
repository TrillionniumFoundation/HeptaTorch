"""Compile one changed support unit and relink original64 for diagnostics only.

This deliberately reuses63 pinned original objects. It cannot grant a fresh65,
SOURCE, numerical or original3043 qualification.
"""
from pathlib import Path
import hashlib, json, os, resource, signal, struct, subprocess, time, traceback, types, zipfile

BASE=Path('/workspace/heptatorch-precision-capacity-repaired-run-52901716347/durable-recovery')
CAND=Path('/tmp/heptatorch-root-owner-journal-page-cache-v12-recovery-v1/candidate')
OUT=Path('/tmp/heptatorch-root-owner-journal-page-cache-v12-recovery-v1/native-build')
ZIP=BASE/'complete.zip'

def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(a,b):raise TimeoutError('original600second wall bound')

def main():
    need(not OUT.exists(),'fresh output')
    OUT.mkdir()
    resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    os.nice(19);signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
    start=time.monotonic()
    result={'schema':'original3043.readonly-query.local-two-process-diagnostic-build.v1','status':'RUNNING','fresh65_qualification':None,'SOURCE_qualification':None,'original3043_qualification':None,'reused_original_objects':63,'limits':{'CPU_seconds':600,'wall_seconds':600,'address_space_bytes':4<<30,'maximum_children':2,'per_child_seconds':120,'nice':os.getpriority(os.PRIO_PROCESS,0)},'processes':[]}
    watched=[]
    def read(p):
        b=p.read_bytes();watched.append((p,b));return b
    try:
        with ZIP.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd','full original archive')
        with zipfile.ZipFile(ZIP) as z:
            builder=read(CAND/'build.py');ns={'__name__':'diagnostic_builder','__file__':'/pure/tools/current_runtime/build.py'}
            exec(compile(builder,ns['__file__'],'exec'),ns)
            m=json.loads(read(CAND/'manifest.json'));owner=read(CAND/'owners.hepta')
            seen=[]
            def bind(p,expected):
                logical=str(p.relative_to(Path('/pure')))
                raw=owner if logical=='units/owners.hepta' else z.read('restored/source82/tools/current_runtime/source/'+logical)
                need(hashlib.sha256(raw).hexdigest()==expected,'full actual source binding '+logical)
                seen.append({'logical':logical,**pin(raw)})
                return raw
            _,units,summary=ns['check_sources'](m,Path('/pure'),bind)
            need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'entire64/core population')
            result['source_summary']=summary;result['all14_original_limits']=ns['LIMITS'];result['complete_source_reads']=seen
            original=json.loads(z.read('native/result/cold/build.json'))
            inspector_raw=z.read('restored/source82/tools/stack_budget/inspect_stack.py')
            need(hashlib.sha256(inspector_raw).hexdigest()==ns['INSPECTOR'],'original stack inspector')
            inspector=types.ModuleType('original_stack_inspector');exec(compile(inspector_raw,'<original-inspector>','exec'),inspector.__dict__)
            toolrows=[('compiler','toolchain/build/inputs/stack-module-compiler',729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),('linker','toolchain/build/candidate-linker',450560,'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322')]
            for name,member,size,sha in toolrows:
                raw=z.read(member);need(pin(raw)=={'bytes':size,'sha256':sha},'fixed original tool')
                (OUT/name).write_bytes(raw);(OUT/name).chmod(0o500)
            launched=[]
            def audit(event,args):
                if event=='subprocess.Popen':
                    exe,argv,cwd,env=args
                    expect=OUT/('compiler' if not launched else 'linker')
                    need(len(launched)<2 and str(exe)==str(expect) and argv==[str(expect)] and cwd==OUT and env=={'PATH':''},'two exact native tools')
                    launched.append({'argv':argv,'cwd':str(cwd),'env':env})
                elif event in ('os.system','os.exec','os.posix_spawn') or event.startswith('socket.'):
                    raise RuntimeError('no other native processes or network')
            import sys
            sys.addaudithook(audit)
            def run(name,body):
                (OUT/(name+'.input')).write_bytes(body);t=time.monotonic()
                p=subprocess.run([str(OUT/name)],input=body,capture_output=True,cwd=OUT,env={'PATH':''},timeout=120)
                (OUT/(name+'.stdout')).write_bytes(p.stdout);(OUT/(name+'.stderr')).write_bytes(p.stderr)
                result['processes'].append({'name':name,**launched[-1],'elapsed_seconds':time.monotonic()-t,'exit_code':p.returncode,'input':pin(body),'stdout':pin(p.stdout),'stderr':pin(p.stderr),'stdout_EOF':True,'stderr_EOF':True})
                need(p.returncode==0 and not p.stderr,'complete native tool success '+name)
                return p.stdout
            objects=[];views=[];actuals=[]
            for (row,source,parsed),prior in zip(units,original['units']):
                name=row['name'];need(name==prior['name'],'complete original ordered64')
                if name=='owners':obj=run('compiler',source)
                else:
                    obj=z.read('native/result/cold/'+name+'.o')
                    need(pin(obj)=={'bytes':prior['object_bytes'],'sha256':prior['object_sha256']},'fixed original object '+name)
                need(len(obj)<=ns['LIMITS']['object_bytes'],'object cap')
                view=inspector.inspect(source,obj);views.append(view);objects.append(obj)
                actuals.append({'name':name,'source':pin(source),'object':pin(obj),'fresh_compilation':name=='owners'})
            longest=inspector.longest(views)
            need(longest['maximum_path_bytes']<=ns['LIMITS']['stack_path_bytes'],'complete64 original stack bound')
            result['complete64_objects']=actuals;result['complete64_stack']=longest
            request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
            need(len(request)<=ns['LIMITS']['link_bytes'],'whole link byte cap')
            image=run('linker',request)
            need(len(image)<=ns['LIMITS']['image_bytes'] and image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',image,16)[0]==2,'original image cap and type')
            (OUT/'heptatorch').write_bytes(image);(OUT/'heptatorch').chmod(0o500)
            for p,b in watched:need(p.read_bytes()==b,'all source inputs unchanged')
            result.update(status='PASS_DIAGNOSTIC_BUILD_ONLY',native={'path':str(OUT/'heptatorch'),**pin(image)},all_inputs_unchanged=True)
    except BaseException as e:
        result.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);result['elapsed_seconds']=time.monotonic()-start
        raw=enc(result);(OUT/'REPORT.json').write_bytes(raw)
        print(json.dumps({'status':result['status'],'report':pin(raw),'native':result.get('native'),'error':result.get('error')},sort_keys=True))
    return int(result['status']!='PASS_DIAGNOSTIC_BUILD_ONLY')

if __name__=='__main__':raise SystemExit(main())
