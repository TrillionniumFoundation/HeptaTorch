#!/usr/bin/env python3
"""Bind three original scheduler cohorts to exact D7; prepare only, never execute a cohort."""
import argparse, ast, copy, hashlib, importlib.util, json, os, resource, signal, time, traceback
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
W = B / 'owner/optimizer-scheduler-v1'
CLIENT = W / 'constant-lr-v1/d5-composition-v1/client16-v1'
BINDING = B / 'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json'
MACHINE = Path('/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/result/REPORT.json')
MACHINE_TERMINAL = B / 'root-integrated-runtime-v7/machine-process-v1/TERMINAL.json'
IMAGE = Path('/tmp/heptatorch-root-integrated-runtime-v7/native65/cold/heptatorch')
IMAGE_PIN = (16384000, 'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
RUNTIME_PIN = (16237479, '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
# The authoritative manifest below is fixed independently, not inferred from the client.
CLIENT_SHA256 = 'b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'
SCHEDULER_PIN = (20406, '62180b5640d1b019ff25f629d6e27392afc7a2a984728443dd86932a45441e6a')
OPTIM_PIN = (78633, '5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8')
HELPERS = {'PROC_EXIT_NATIVE_HELPERS.v2.py': (43508, '1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'), 'PROC_EXIT_PIPE_SUPERVISOR.v3.py': (15445, '26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')}
SPECS = [
 dict(name='multistep24', directory=B/'root-integrated-runtime-v5/multistep-controls-v2', worker='CHECK_NATIVE_MULTISTEP24_D5.v1.py', worker_pin=(24833,'48d25750ce3171eb3e2bb5fc0c66f6f1fce0dc988ded0a629bb3bd45b42b122f'), request='REQUEST.v1.json', request_pin=(6421,'2ee0e56e9c1532dfe1c5e52b384e450fa706dafdc47492180c4b9d95032cd384'), outer='RUN_NATIVE_MULTISTEP24_ONCE.v1.py', outer_pin=(4558,'d690740654d3b36cde5d8a593b066d4df795e682316c9f305a20835f2a28f841'), old_imports=27456, old_schema='heptatorch.integratede5b9115d.native65-image-binding.v1', old_population=16, cohort=dict(cases=24,stages=204)),
 dict(name='linear24', directory=W/'linear-lr-v1/native-controls-v1', worker='CHECK_NATIVE_LINEAR24.v1.py', worker_pin=(23950,'c47968790a28bcdf1a5e5a9fdb1d8129aacf23c0cc0dcc7d8ac4acc4785f143e'), request='REQUEST.v1.json', request_pin=(5225,'75cec73370571dd206cb898aa347e2aa258848e4703ce1214bbdb68cf66bd424'), outer='RUN_NATIVE_LINEAR24_ONCE.v1.py', outer_pin=(4555,'4ea0eed5f95c1f4380fb06bf3b5cfba85211d18f81e10ad5b004c05eec412323'), old_imports=27453, old_schema='heptatorch.steplr.native65-image-binding.v1', old_population=15, cohort=dict(cases=24,stages=166)),
 dict(name='exponential12', directory=W/'exponential-lr-v1/native-controls-v2', worker='CHECK_NATIVE_EXPONENTIAL12.v2.py', worker_pin=(21984,'8fe5b4d079832dc30e73fbf3b77bb2bafdb21a67643c8000a8a50b339ff1f6cc'), request='REQUEST.v2.json', request_pin=(5672,'753c3148cec6ca2d9f842ab5b1b81a328e1c7d4addb5bddb2a177a4315529941'), outer='RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py', outer_pin=(4555,'9a65feee465fc34de84c4a9cfedd98adee8304fdb5f6f29afbe9056bdde69294'), old_imports=27388, old_schema='heptatorch.steplr.native65-image-binding.v1', old_population=15, cohort=dict(cases=12,stages=105)),
]
LIMITS = dict(CPU_seconds=10, alarm_seconds=15, AS_bytes=268435456, nice=19)
def need(x,m):
 if not x: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,expected=None):
 p=Path(p); s=p.stat(); b=p.read_bytes(); t=p.stat(); keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
 need(tuple(getattr(s,k)for k in keys)==tuple(getattr(t,k)for k in keys),'whole stable input '+str(p))
 if expected is not None: need((len(b),pin(b)['sha256'])==tuple(expected),'fixed input '+str(p))
 return b
def put(p,b):
 with p.open('xb')as f: need(f.write(b)==len(b),'whole create-only write')
 need(p.read_bytes()==b,'whole output readback')
def definitions(s):
 return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def assignments(s):
 return {n.targets[0].id:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
def row(p): return dict(path=str(p),content=pin(read(p)))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--execution-root',type=Path,required=True);a=ap.parse_args()
 need(a.output.is_absolute()and a.execution_root.is_absolute()and not a.output.exists()and not a.execution_root.exists(),'fresh independent controls/execution roots')
 a.output.mkdir(parents=True);start=time.monotonic();cpu=time.process_time()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original 15-second preparation bound')));signal.setitimer(signal.ITIMER_REAL,15)
 report=dict(schema='heptatorch.d7.three-scheduler-native-preparation.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,limits=LIMITS,cohorts=[])
 try:
  bindraw=read(BINDING,(255914,'85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'));br=json.loads(bindraw)
  need(br['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','exact new D7 binding')
  need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==RUNTIME_PIN and br['image']['path']==str(IMAGE)and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE_PIN,'new source and image')
  hp=SPECS[0]['directory']/'PROC_EXIT_NATIVE_HELPERS.v2.py';read(hp,HELPERS[hp.name]);sp=importlib.util.spec_from_file_location('original_scheduler_process_helpers',hp);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
  need(P.strict_equal(br['original14_limits'],P.ORIGINAL14)and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'unchanged original full build/caps')
  for x in br['checked_inputs']:
   got=P.binding(Path(x['path']),(x['content']['bytes'],x['content']['sha256']));need(got['content']==x['content']and list(got['physical'])==x['physical'],'all real source/native bound identities')
  mr=read(MACHINE,(141349,'b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee'));machine=json.loads(mr)
  need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE_PIN[1]and machine['imported_call_occurrences']==27476 and machine['all64_machine_frames_decoded']is True,'new same-image independent all64 machine')
  mt=read(MACHINE_TERMINAL,(886,'285e0374317e555e28517e5c4cf266b709699c4572f5b8df883260831aa89b92'));terminal=json.loads(mt)
  need(terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True,'actual machine wait and streams')
  manifestpath=CLIENT/'MANIFEST.json';manifestraw=read(manifestpath,(3088,CLIENT_SHA256));manifest=json.loads(manifestraw);newclient=CLIENT/'client/heptatorch'
  need(len(manifest)==16 and set(manifest)=={p.relative_to(newclient).as_posix()for p in newclient.rglob('*.py')},'complete current client16')
  newfiles={name:read(newclient/name,(v['bytes'],v['sha256']))for name,v in manifest.items()}
  need(all(pin(newfiles[k])==manifest[k]for k in manifest),'complete client three hashes')
  need((len(newfiles['optim/__init__.py']),pin(newfiles['optim/__init__.py'])['sha256'])==OPTIM_PIN and(len(newfiles['optim/lr_scheduler.py']),pin(newfiles['optim/lr_scheduler.py'])['sha256'])==SCHEDULER_PIN,'exact unified scheduler and optimizer')
  for spec in SPECS:
   old=spec['directory'];oldcode=read(old/spec['worker'],spec['worker_pin']).decode();oldrequest=read(old/spec['request'],spec['request_pin']);oq=json.loads(oldrequest);args=dict(zip(oq['arguments'][::2],oq['arguments'][1::2]));need(len(args)*2==len(oq['arguments'])and oq['cohort']==spec['cohort'],'unchanged fixed cohort')
   need(oq['worker']['content']==pin(oldcode.encode()),'original whole worker binding')
   for name in ('--plan','--reference'):
    r=next(x for x in oq['control_inputs']if x['path']==args[name]);need(pin(read(Path(r['path'])))==r['content'],'unchanged original '+name)
   oc=Path(args['--client'])/'heptatorch';omraw=read(Path(args['--client-manifest']));need(pin(omraw)['sha256']==args['--client-manifest-sha256'],'old exact client manifest');om=json.loads(omraw)
   oldfiles={n:read(oc/n,(v['bytes'],v['sha256']))for n,v in om.items()};need(all(pin(oldfiles[k])==om[k]for k in om),'old complete client pins')
   od=definitions(oldfiles['optim/lr_scheduler.py'].decode());nd=definitions(newfiles['optim/lr_scheduler.py'].decode());need(all(k in nd and nd[k]==v for k,v in od.items()),'all old scheduler complete definitions preserved')
   need(oldfiles['optim/__init__.py']==newfiles['optim/__init__.py'],'whole optimizer same')
   dest=a.output/spec['name'];dest.mkdir();newworker=dest/spec['worker'];code=oldcode;edits=[]
   def replace(before,after):
    nonlocal code
    need(code.count(before)==1 and before!=after,'unique precise binding edit');code=code.replace(before,after);edits.append(dict(before=before,after=after))
   ass=assignments(code)
   for k,val in [('IMAGE',IMAGE_PIN),('RUNTIME',RUNTIME_PIN),('SCHEDULER',SCHEDULER_PIN)]:replace(ass[k],k+'='+repr(val))
   replace("br['schema']=='"+spec['old_schema']+"'","br['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'")
   replace("machine['imported_call_occurrences']=="+str(spec['old_imports']),"machine['imported_call_occurrences']==27476")
   if spec['old_population']!=16:
    replace('len(manifest)==15','len(manifest)==16');replace('exact genuine optim package15','exact genuine optim package16')
   reverse=code
   for edit in reversed(edits):need(reverse.count(edit['after'])==1,'unique exact inverse');reverse=reverse.replace(edit['after'],edit['before'])
   need(reverse==oldcode,'whole module inverse');beforedefs=definitions(oldcode);afterdefs=definitions(code);need(set(beforedefs)==set(afterdefs)and all(v==afterdefs[k]for k,v in beforedefs.items()if k!='main'),'every original non-main function unchanged')
   ast.parse(code);put(newworker,code.encode())
   for n,expected in HELPERS.items():put(dest/n,read(old/n,expected))
   put(dest/spec['outer'],read(old/spec['outer'],spec['outer_pin']))
   workerrelation=dict(schema='heptatorch.d7.scheduler-worker-full-inverse.v1',original=dict(path=str(old/spec['worker']),content=pin(oldcode.encode()),text=oldcode),candidate=dict(path=str(newworker),content=pin(code.encode()),text=code),edits=edits,whole_forward_and_inverse_equal=True,unchanged_complete_functions=[k for k in beforedefs if k!='main'],original_limits_and_cohort_preserved=True)
   put(dest/'COMPLETE_WORKER_RELATION.json',enc(workerrelation))
   changed=[]
   for n in sorted(set(oldfiles)|set(newfiles)):
    ob=oldfiles.get(n);nb=newfiles.get(n)
    if ob!=nb:changed.append(dict(path=n,before=None if ob is None else ob.decode(),after=None if nb is None else nb.decode(),before_pin=None if ob is None else pin(ob),after_pin=None if nb is None else pin(nb)))
   cr=dict(schema='heptatorch.d7.scheduler-client-full-relation.v1',original_manifest=om,candidate_manifest=manifest,changed_complete_files=changed,all_old_scheduler_definitions_unchanged=list(od),added_scheduler_definitions=sorted(set(nd)-set(od)),whole_optimizer_unchanged=True,unchanged_files=[n for n in oldfiles if oldfiles[n]==newfiles.get(n)])
   put(dest/'COMPLETE_CLIENT_RELATION.json',enc(cr))
   q=copy.deepcopy(oq);newargs=dict(args)
   newargs.update({'--client':str(CLIENT/'client'),'--client-manifest':str(manifestpath),'--client-manifest-sha256':CLIENT_SHA256,'--image':str(IMAGE),'--binding':str(BINDING),'--binding-sha256':pin(bindraw)['sha256'],'--machine-report':str(MACHINE),'--machine-sha256':pin(mr)['sha256'],'--output':str(a.execution_root/spec['name']/'result')})
   q['arguments']=[v for key in args for v in (key,newargs[key])];q['worker']=row(newworker);q['worker_report_path']=str(a.execution_root/spec['name']/'result/REPORT.json')
   fixed=[dest/spec['outer'],dest/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',dest/'PROC_EXIT_NATIVE_HELPERS.v2.py',Path(args['--plan']),Path(args['--reference']),BINDING,MACHINE,manifestpath,MACHINE_TERMINAL,dest/'COMPLETE_WORKER_RELATION.json',dest/'COMPLETE_CLIENT_RELATION.json',old/spec['worker'],old/spec['request']]
   q['control_inputs']=[row(p)for p in fixed]
   need(all(q[k]==oq[k]for k in oq if k not in ('arguments','worker','worker_report_path','control_inputs')),'all other original request metadata and caps unchanged')
   qr=enc(q);put(dest/'REQUEST.json',qr);put(dest/'COMPLETE_REQUEST_RELATION.json',enc(dict(before_text=oldrequest.decode(),after_text=qr.decode(),before_pin=pin(oldrequest),after_pin=pin(qr),changed_keys=['arguments','worker','worker_report_path','control_inputs'],original_reference_and_plan_unchanged=True,original_schema_cohort_expected_status_limits_unchanged=True)))
   report['cohorts'].append(dict(name=spec['name'],cohort=spec['cohort'],worker=row(newworker),outer=row(dest/spec['outer']),request=row(dest/'REQUEST.json'),execution_directory=str(a.execution_root/spec['name']),changed_worker_bindings=len(edits),original_nonmain_functions_unchanged=len(beforedefs)-1,reference=row(Path(args['--reference'])),plan=row(Path(args['--plan']))))
  need(read(BINDING)==bindraw and read(MACHINE)==mr and read(MACHINE_TERMINAL)==mt and read(manifestpath)==manifestraw,'immutable final whole observation')
  report.update(status='PASS_SOURCE_ONLY_THREE_ORIGINAL_COHORTS_EXACT_D7_BINDING',checked_new_source_native_inputs=len(br['checked_inputs']),image=pin(read(IMAGE,IMAGE_PIN)),binding=row(BINDING),machine=row(MACHINE),client_manifest=row(manifestpath))
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  report['observed_original_resource_bounds']=report['CPU_seconds']<=10 and report['wall_seconds']<=15 and report['configured_CPU']==[10,10]and report['configured_AS']==[268435456,268435456]and report['nice']==19
  if not report['observed_original_resource_bounds']:report['functional_status_before_resource_check']=report['status'];report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
  put(a.output/'PREPARATION_REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ('status','CPU_seconds','wall_seconds','checked_new_source_native_inputs','failure')}),flush=True)
 return 0 if report['status']=='PASS_SOURCE_ONLY_THREE_ORIGINAL_COHORTS_EXACT_D7_BINDING'else 1
if __name__=='__main__':raise SystemExit(main())
