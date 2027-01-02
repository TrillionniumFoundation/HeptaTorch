#!/usr/bin/env python3
"""Bind four fixed cohorts to newly recovered D7 entities, retaining all observers."""
import ast,copy,hashlib,json,os,re,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
W=B/'owner/optimizer-scheduler-v1'
S=B/'owner/f32-mean-initial-gradient-version-v1/composition-v1/schedulers3-v1'
ROOT=Path(__file__).resolve().parent
BINDING=B/'root-integrated-runtime-v7/recovery-v1/RECOVERED_NATIVE_IMAGE_BINDING.json'
BINDING_SHA='054ab713de9615bc7b31e8bc091b8ac9938d289e699901aaa9dc6904ea386a06'
CLIENT=Path('/tmp/heptatorch-root-240d-recovery-v1/installed/client')
MANIFEST=W/'constant-lr-v1/d5-composition-v1/client16-v1/MANIFEST.json'
IMAGE=(16384000,'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
RUNTIME=(16237479,'240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
SCHEMA='heptatorch.integrated240d4341.restored-native-image-binding.v1'
STATUS='PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK'
SPECS={
 'exponential12':(S/'controls-v1/exponential12','CHECK_NATIVE_EXPONENTIAL12.v2.py','REQUEST.json','RUN_NATIVE_EXPONENTIAL12_ONCE.v1.py',12,105,'c7f3b643ce8bb229c89c3898a324944e660b1617'),
 'steplr6':(W/'native-signed6-controls-v1','CHECK_NATIVE_STEPLR6.v1.py','REQUEST.v1.json','RUN_NATIVE_STEPLR6_ONCE.v1.py',6,47,'2bbaa6660123a4729348070d3a48af08ec810427'),
 'steplr8':(W/'float-gamma-multigroup-v1/native-controls-v1','CHECK_NATIVE_STEPLR8.v2.py','REQUEST.v1.json','RUN_NATIVE_STEPLR8_ONCE.v1.py',8,81,'b5cb24be475264ecd74f18236b48075c4c14104f'),
 'rrelu18':(B/'root-rrelu-public-v1','CHECK_RRELU.v2.py','NATIVE_REQUEST.v2.json','RUN_RRELU_ONCE.py',18,52,'0bf69bb3423b9710793db847b29a83fcb82ffa3e')}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'full create-only write')
 need(p.read_bytes()==b,'full output readback')
def bound(p):return dict(path=str(p),content=pin(p.read_bytes()))
FUNCTION_TEXT_CACHE={}
def funcs(text):
 if text in FUNCTION_TEXT_CACHE:return FUNCTION_TEXT_CACHE[text]
 ls=text.splitlines(keepends=True);tr=ast.parse(text);result={n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in tr.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
 FUNCTION_TEXT_CACHE[text]=result
 return result
def edit(text,changes,old,new):
 need(text.count(old)==1,'unique whole-source edit '+old[:96]);changes.append(dict(before=old,after=new));return text.replace(old,new)
def constants(text,changes,manifest):
 for name,value in [('IMAGE',IMAGE),('RUNTIME',RUNTIME),('OPTIM',(manifest['optim/__init__.py']['bytes'],manifest['optim/__init__.py']['sha256'])),('SCHEDULER',(manifest['optim/lr_scheduler.py']['bytes'],manifest['optim/lr_scheduler.py']['sha256']))]:
  old=re.findall('^'+name+'=[^\n]+$',text,re.M);need(len(old)==1,'one immutable identity constant');new=name+'='+repr(value)
  if old[0]!=new:text=edit(text,changes,old[0],new)
 return text
def relation(before,after,changes):
 f=before
 for e in changes:need(f.count(e['before'])==1,'forward unique');f=f.replace(e['before'],e['after'])
 need(f==after,'complete forward');r=after
 for e in reversed(changes):need(r.count(e['after'])==1,'inverse unique');r=r.replace(e['after'],e['before'])
 need(r==before,'complete inverse');a,z=funcs(before),funcs(after);need(set(a)==set(z)and [n for n in a if a[n]!=z[n]]==['main'],'all nonmain numeric/lifetime/stream observers unchanged')
 return dict(original=dict(content=pin(before.encode()),text=before),candidate=dict(content=pin(after.encode()),text=after),edits=changes,whole_inverse_equal=True,all_nonmain_definitions_unchanged=True,unchanged_nonmain_names=[n for n in a if n!='main'])
def client_relation(oldroot,newroot):
 old={p.relative_to(oldroot).as_posix():p.read_bytes()for p in oldroot.rglob('*.py')};new={p.relative_to(newroot).as_posix():p.read_bytes()for p in newroot.rglob('*.py')};need(len(new)==16,'exact current client16')
 changed=[]
 for n,b in old.items():
  target='optim/__init__.py'if n=='optim.py'else n;need(target in new,'explicit old-to-package pathname');nb=new[target]
  if b!=nb:
   olddefs,newdefs=funcs(b.decode()),funcs(nb.decode())
   if n=='optim/lr_scheduler.py':need(all(newdefs.get(k)==v for k,v in olddefs.items()),'all original scheduler/helper complete definitions retained')
   if n=='_activation_rrelu.py':need(False,'original RReLU body must remain byte identical')
   changed.append(dict(path=n,new_path=target,before_pin=pin(b),after_pin=pin(nb),complete_before=b.decode(),complete_after=nb.decode(),changed_existing_defs=[k for k,v in olddefs.items()if newdefs.get(k)!=v],new_defs=sorted(set(newdefs)-set(olddefs))))
 added={n:dict(content=pin(b),text=b.decode())for n,b in new.items()if n not in old and not(n=='optim/__init__.py'and'optim.py'in old)}
 forward=dict(old)
 for row in changed:need(forward.pop(row['path'])==row['complete_before'].encode(),'whole original client member');forward[row['new_path']]=row['complete_after'].encode()
 for n,row in added.items():need(n not in forward,'unique added client member');forward[n]=row['text'].encode()
 need(forward==new,'complete client forward map');inverse=dict(forward)
 for n in added:inverse.pop(n)
 for row in reversed(changed):need(inverse.pop(row['new_path'])==row['complete_after'].encode(),'whole new client member');inverse[row['path']]=row['complete_before'].encode()
 need(inverse==old,'complete client inverse map')
 return dict(original={n:pin(b)for n,b in old.items()},candidate={n:pin(b)for n,b in new.items()},complete_changed_files=changed,added_files=added,whole_file_forward_inverse_by_exact_bodies=True,no_client_code_written=True)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 brraw=BINDING.read_bytes();need(pin(brraw)['sha256']==BINDING_SHA,'exact newly observed root recovery binding');br=json.loads(brraw);need(br['schema']==SCHEMA and br['status']==STATUS,'new physical recovery role')
 need(br['completed_native_processes_this_recovery']==0 and br['machine_execution_this_recovery']is False and br['original_physical_identity_inherited']is False and br['native_application_execution_inherited']is False,'no historical execution or physical inheritance')
 need(br['source_counts']==dict(functions=4671,blocks=45335,instructions=215204,units_planned=64)and len(br['whole64_objects'])==64 and len(br['checked_inputs'])==348,'exact complete recovery population')
 for row in br['checked_inputs']:
  p=Path(row['path']);st=p.stat();got=[getattr(st,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')];need(got==row['physical']and pin(p.read_bytes())==row['content'],'whole actual recovery input '+str(p))
 machine=Path(br['historical_machine_report']['path']);manifest=json.loads(MANIFEST.read_bytes());need(str(CLIENT/'heptatorch')==br['client_root']and len(manifest)==16,'same recovered client16')
 for name,want in manifest.items():need(pin((CLIENT/'heptatorch'/name).read_bytes())==want,'whole current client member')
 need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==RUNTIME and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE,'immutable D7 image/runtime')
 out=ROOT/'controls-v3';need(not out.exists(),'fresh preparation identity');out.mkdir();results={}
 for name,(parent,wn,qn,on,cases,stages,git)in SPECS.items():
  target=out/name;target.mkdir();before=(parent/wn).read_text();need(pin(before.encode())['git_blob_sha']==git,'fixed original complete worker');changes=[];text=before
  if name!='rrelu18':
   text=constants(text,changes,manifest)
   oldschema='heptatorch.integrated240d4341.native65-image-binding.v1'if name=='exponential12'else'heptatorch.steplr.native65-image-binding.v1'
   text=edit(text,changes,oldschema,SCHEMA);text=edit(text,changes,"br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'","br['status']=='"+STATUS+"'")
   text=edit(text,changes,"br['completed_native_processes']==65 and br['objects_reused']is False","br['historical_native_build']['completed_native_processes']==65 and br['historical_native_build']['objects_reused']is False and br['completed_native_processes_this_recovery']==0 and br['machine_execution_this_recovery']is False and br['original_physical_identity_inherited']is False")
   if name!='exponential12':
    text=edit(text,changes,'machine[\'imported_call_occurrences\']==27388','machine[\'imported_call_occurrences\']==27476');text=edit(text,changes,'len(manifest)==15','len(manifest)==16');text=edit(text,changes,"'exact genuine optim package15'","'exact recovered D7 optim package16'")
   insertion="  need(br['source_counts']==dict(functions=4671,blocks=45335,instructions=215204,units_planned=64) and br['installed_source_members']==113 and br['installed_client_members']==16 and br['restored_original_native_members']==204 and len(br['checked_inputs'])==348 and len(br['whole64_objects'])==64,'complete restored source/client/native population')\n"
   text=edit(text,changes,"  for x in br['checked_inputs']:\n",insertion+"  for x in br['checked_inputs']:\n")
  else:
   text=edit(text,changes,'78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b',RUNTIME[1]);text=edit(text,changes,"source['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'","source['status'] == '"+STATUS+"'")
   old="            C.need(len(manifest) == 15 and set(manifest) == {p.name for p in (client / 'heptatorch').glob('*.py')},\n                   'complete isolated15 client')"
   new="            C.need(len(manifest) == 16 and set(manifest) == {p.relative_to(client / 'heptatorch').as_posix() for p in (client / 'heptatorch').rglob('*.py')},\n                   'complete recovered D7 client16')";text=edit(text,changes,old,new)
   old="            for item in source['checked_inputs']:\n                initial.append(C.binding(Path(item['path']), item['content']))"
   new="""            C.need(source['schema'] == 'heptatorch.integrated240d4341.restored-native-image-binding.v1' and
                   source['source_units'] == 64 and source['installed_source_members'] == 113 and
                   source['installed_client_members'] == 16 and source['restored_original_native_members'] == 204 and
                   source['completed_native_processes_this_recovery'] == 0 and source['machine_execution_this_recovery'] is False and
                   source['original_physical_identity_inherited'] is False and source['native_application_execution_inherited'] is False and
                   source['historical_native_build']['completed_native_processes'] == 65 and source['historical_native_build']['objects_reused'] is False and
                   source['source_counts'] == dict(functions=4671, blocks=45335, instructions=215204, units_planned=64) and
                   len(source['checked_inputs']) == 348 and len(source['whole64_objects']) == 64,
                   'new recovered physical identity; historical compile and MACHINE only')
            for item in source['checked_inputs']:
                observed = P.binding(Path(item['path']), (item['content']['bytes'], item['content']['sha256']))
                C.need(observed['content'] == item['content'] and list(observed['physical']) == item['physical'], 'same recovered full bytes and physical identity')
                initial.append(C.binding(Path(item['path']), item['content']))""";text=edit(text,changes,old,new)
  rel=relation(before,text,changes);rel['original']['path']=str(parent/wn);put(target/wn,text.encode());put(target/'COMPLETE_WORKER_RELATION.json',enc(rel));put(target/'ORIGINAL_WORKER.py',before.encode())
  qr=(parent/qn).read_bytes();q=json.loads(qr);newq=copy.deepcopy(q);need(q['cohort']==dict(cases=cases,stages=stages),'fixed entire original cohort');put(target/'ORIGINAL_REQUEST.json',qr)
  if name=='rrelu18':
   oldclient=Path(q['client'])/'heptatorch';newq.update(client=str(CLIENT),client_manifest=bound(MANIFEST),image_binding=bound(BINDING),image={k:br['image'][k]for k in('path','content')},output=str(ROOT/'executions'/name/'result'))
   pathmap={q['worker']['path']:target/wn}
  else:
   args=list(q['arguments']);flags=dict(zip(args[::2],args[1::2]));oldclient=Path(flags['--client'])/'heptatorch';replace={'--client':str(CLIENT),'--client-manifest':str(MANIFEST),'--client-manifest-sha256':pin(MANIFEST.read_bytes())['sha256'],'--binding':str(BINDING),'--binding-sha256':BINDING_SHA,'--image':br['image']['path'],'--machine-report':str(machine),'--machine-sha256':pin(machine.read_bytes())['sha256'],'--output':str(ROOT/'executions'/name/'result')}
   for k,v in replace.items():need(args.count(k)==1,'exact old option');args[args.index(k)+1]=v
   newq['arguments']=args;pathmap={flags['--binding']:BINDING,flags['--client-manifest']:MANIFEST,flags['--machine-report']:machine,q['worker']['path']:target/wn}
  cr=client_relation(oldclient,CLIENT/'heptatorch');put(target/'COMPLETE_CLIENT_RELATION.json',enc(cr));newq['control_inputs']=[]
  for row in q['control_inputs']:
   p=Path(row['path'])
   if str(p)in pathmap:newq['control_inputs'].append(bound(pathmap[str(p)]))
   elif p.parent==parent:
    raw=p.read_bytes();need(pin(raw)==row['content'],'exact original sibling control');dest=target/p.name
    if dest.exists() and dest.read_bytes()!=raw:dest=target/'parent-controls'/p.name
    if dest.exists():need(dest.read_bytes()==raw,'same copied original control')
    else:put(dest,raw)
    newq['control_inputs'].append(bound(dest))
   else:need(pin(p.read_bytes())==row['content'],'unchanged fixed reference/input');newq['control_inputs'].append(row)
  for key in('limits','cohort','expected_worker_status','kind'):need(newq[key]==q[key],'original bounds and population unchanged')
  newq['worker']=bound(target/wn);newq['worker_report_path']=str(ROOT/'executions'/name/'result/REPORT.json');newq['recovered_D7_identity']=dict(binding=bound(BINDING),new_native_compilation_claimed=False,historical_physical_inherited=False,prior_cohort_rerun=False)
  for p in (target/'COMPLETE_WORKER_RELATION.json',target/'COMPLETE_CLIENT_RELATION.json',target/'ORIGINAL_WORKER.py',target/'ORIGINAL_REQUEST.json'):newq['control_inputs'].append(bound(p))
  put(target/'REQUEST.json',enc(newq));put(target/'COMPLETE_REQUEST_RELATION.json',enc(dict(original=qr.decode(),candidate=enc(newq).decode(),all_original_reference_cases_limits_preserved=True,original_worker_request_identity_difference_explicit=pin(before.encode())!=q['worker']['content'],actual_new_image_and_source_bytes_unchanged=True)))
  extra=[]
  for path,label in [(BINDING,'RECOVERY_BINDING.json'),(Path(br['current_source_gate']['report']['path']),'RECOVERED_SOURCE_REPORT.json'),(Path(br['current_source_gate']['terminal']['path']),'RECOVERED_SOURCE_TERMINAL.json'),(Path(br['historical_native_build']['original_binding']['path']),'HISTORICAL_NATIVE_BINDING.json'),(machine,'HISTORICAL_MACHINE_REPORT.json'),(Path(__file__).resolve(),'PREPARE_COMPONENTS.v1.py')]:extra.append(dict(name='provenance/'+label,**bound(path)))
  put(target/'CUSTODY_EXTRA.json',enc(dict(schema='heptatorch.d7.recovered-cohort-custody-extra.v1',files=extra)))
  need((target/on).read_bytes()==(parent/on).read_bytes(),'whole original outer unchanged');results[name]=dict(worker=bound(target/wn),request=bound(target/'REQUEST.json'),outer=bound(target/on),extra=bound(target/'CUSTODY_EXTRA.json'),cases=cases,stages=stages,worker_nonmain_defs_unchanged=rel['unchanged_nonmain_names'])
 need(pin(BINDING.read_bytes())['sha256']==BINDING_SHA,'recovery binding stable');report=dict(status='PASS_SOURCE_ONLY_FIXED_FOUR_COHORTS_PREPARED',binding=bound(BINDING),results=results,model_native_Torch_executed=False,old_executions_not_repeated=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=256<<20));need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original preparation resources');put(out/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:report[k]for k in('status','CPU_seconds','wall_seconds','limits')}))
if __name__=='__main__':main()
