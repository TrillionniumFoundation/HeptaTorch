"""Compile one changed support unit and relink original64 for diagnostics only.

This deliberately reuses63 pinned original objects. It cannot grant a fresh65,
SOURCE, numerical or original3043 qualification.
"""
from pathlib import Path
import hashlib, json, os, resource, signal, struct, subprocess, time, traceback, types, zipfile

BASE=Path('/dev/shm/heptatorch-numeric-v9-archive-recovery-v1')
CAND=Path('/dev/shm/heptatorch-view-sync-read-cache-source-v1/candidate')
V10=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build')
BUILDER=Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/candidate/build.py')
OUT=Path('/dev/shm/heptatorch-view-sync-read-cache-native-v1')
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
        with ZIP.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e','full original archive')
        with zipfile.ZipFile(ZIP) as z:
            builder=read(BUILDER);need(pin(builder)=={'bytes':18797,'sha256':'96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'},'whole actual v10 builder');ns={'__name__':'diagnostic_builder','__file__':'/pure/tools/current_runtime/build.py'}
            exec(compile(builder,ns['__file__'],'exec'),ns)
            manifest_raw=read(CAND/'manifest.json');m=json.loads(manifest_raw)
            owner=read(V10/'compiler.input');owner_obj=read(V10/'compiler.stdout')
            baseline_raw=read(V10/'REPORT.json')
            need(pin(baseline_raw)=={'bytes':248184,'sha256':'05723d2bb0f53a01aa6d8bb72e24b1e2919ef5dc1b66588ff15f59c7146e1c39'},'whole actual baseline report')
            baseline=json.loads(baseline_raw);need(baseline['status']=='PASS_DIAGNOSTIC_BUILD_ONLY','actual baseline outcome')
            need(pin(owner)=={'bytes':47552,'sha256':'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'},'complete actual v10 owners source')
            need(pin(owner_obj)=={'bytes':57656,'sha256':'231a8d87731b513a6591626cfb2e908dfd104e4a2262eb7035ca42c27a67f277'},'complete actual v10 owners object')
            baseline_image=read(V10/'heptatorch')
            need(pin(baseline_image)=={k:baseline['native'][k] for k in ('bytes','sha256')},'whole actual v10 baseline image')
            after_runtime=read(CAND/'runtime.hepta');after_unit=read(CAND/'units/scan3920v1_25.hepta')
            relation_raw=read(CAND.parent/'COMPLETE_FUNCTION_INVERSE.json');relation=json.loads(relation_raw)
            need(pin(relation_raw)=={'bytes': 8003, 'sha256': '7af88d8902999f9908a345769bd5ff93490af22f07da482d327a4cbae275f149'},'exact full to_view_sync_requires inverse')
            old_body=relation['before']['whole_utf8'].encode();new_body=relation['after']['whole_utf8'].encode()
            old_runtime=z.read('restored/source82/tools/current_runtime/source/runtime.hepta')
            old_unit=z.read('restored/source82/tools/current_runtime/source/units/scan3920v1_25.hepta')
            need(old_runtime.count(old_body)==1 and old_unit.count(old_body)==1,'unique actual original function')
            need(old_runtime.replace(old_body,new_body)==after_runtime and old_unit.replace(old_body,new_body)==after_unit,'complete one-body full-file relationship')
            m['name']='heptatorch-v10-view-sync-read-cache-diagnostic-v1'
            owner_rows=[row for row in m['units'] if row['name']=='owners'];need(len(owner_rows)==1,'one exact support unit')
            owner_rows[0]['sha256']=pin(owner)['sha256']
            (OUT/'manifest.json').write_bytes(enc(m))
            result['baseline_report']=pin(baseline_raw);result['baseline_native']=pin(baseline_image)
            result['function_inverse']=pin(relation_raw)
            baseline_units={row['name']:row for row in baseline['complete64_objects']}
            need(len(baseline_units)==64,'complete actual v10 object population')
            seen=[]
            def bind(p,expected):
                logical=str(p.relative_to(Path('/pure')))
                raw={'units/owners.hepta':owner,'runtime.hepta':after_runtime,'units/scan3920v1_25.hepta':after_unit}.get(logical)
                if raw is None:raw=z.read('restored/source82/tools/current_runtime/source/'+logical)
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
                if name=='scan3920v1_25':
                    need(baseline_units[name]['source']==pin(old_unit),'old provider bound to actual v10 object')
                    obj=run('compiler',source)
                elif name=='owners':
                    obj=owner_obj
                    need(pin(source)==baseline_units[name]['source'] and pin(obj)==baseline_units[name]['object'],'whole actual v10 support source/object')
                else:
                    obj=z.read('native/result/cold/'+name+'.o')
                    need(pin(obj)=={'bytes':prior['object_bytes'],'sha256':prior['object_sha256']},'fixed original object '+name)
                    need(pin(source)==baseline_units[name]['source'] and pin(obj)==baseline_units[name]['object'],'whole unchanged v10 source/object '+name)
                need(len(obj)<=ns['LIMITS']['object_bytes'],'object cap')
                view=inspector.inspect(source,obj);views.append(view);objects.append(obj)
                actuals.append({'name':name,'source':pin(source),'object':pin(obj),'fresh_compilation':name=='scan3920v1_25'})
            longest=inspector.longest(views)
            need(longest['maximum_path_bytes']<=ns['LIMITS']['stack_path_bytes'],'complete64 original stack bound')
            result['complete64_objects']=actuals;result['complete64_stack']=longest
            request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
            need(len(request)<=ns['LIMITS']['link_bytes'],'whole link byte cap')
            image=run('linker',request)
            need(len(image)<=ns['LIMITS']['image_bytes'] and image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',image,16)[0]==2,'original image cap and type')
            (OUT/'heptatorch').write_bytes(image);(OUT/'heptatorch').chmod(0o500)
            for p,b in watched:need(p.read_bytes()==b,'all source inputs unchanged')
            with ZIP.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e','whole actual archive final read')
            result['watched_inputs']=[{'path':str(p),**pin(b)} for p,b in watched]
            result.update(status='PASS_DIAGNOSTIC_BUILD_ONLY',native={'path':str(OUT/'heptatorch'),**pin(image)},all_inputs_unchanged=True)
    except BaseException as e:
        result.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);result['elapsed_seconds']=time.monotonic()-start
        raw=enc(result);(OUT/'REPORT.json').write_bytes(raw)
        print(json.dumps({'status':result['status'],'report':pin(raw),'native':result.get('native'),'error':result.get('error')},sort_keys=True))
    return int(result['status']!='PASS_DIAGNOSTIC_BUILD_ONLY')

if __name__=='__main__':raise SystemExit(main())
