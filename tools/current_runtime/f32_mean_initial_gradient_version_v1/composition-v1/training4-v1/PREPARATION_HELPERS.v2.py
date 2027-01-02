#!/usr/bin/env python3
"""Bind original training4 to the single D5 source/image and completed MACHINE."""
import ast,hashlib,json,os
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D4=B/'root-integrated-runtime-v4';D5=B/'root-integrated-runtime-v5'
OLD='42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb'
NEW='e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
COPIES={'RUN_TRAINING4_ONCE.py':(4554,'683012aaec10f1a0269c82c126745f739e1fe04f962a3b12e067d2812f26a4ce'),'JOIN_COMMON.py':(4270,'e2aadb77d56011fa43dd4576b50244df389bebc7daac610d818a11b7e10e6f63'),'PROC_EXIT_NATIVE_HELPERS.v2.py':(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),'PROC_EXIT_PIPE_SUPERVISOR.v3.py':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),'LEGAL_TRAINING4_PLAN.json':(3077,'4dd75d2b36305292b70936d8f2772f590978a39a9cb13c7841c9d181092c1137')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 need(p.is_file()and not p.is_symlink(),'regular input');s=p.stat();raw=p.read_bytes();end=p.stat();need(all(getattr(s,k)==getattr(end,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')),'unchanged input')
 if w is not None:need({k:pin(raw)[k]for k in w}==w,'whole fixed input '+str(p))
 return raw
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete write');f.flush();os.fsync(f.fileno())
 need(read(p)==b,'whole readback');return dict(path=str(p),content=pin(b))
def main():
 out=D5/'training4-controls-v1';need(not out.exists(),'fresh controls');out.mkdir()
 p=D4/'training4-audit-v3-controls/CHECK_TRAINING4_AUDIT.v3.py';old=read(p,dict(bytes=27624,sha256='e367f26075f420ba1bb80ed26e1f0a63ca6c28cbd92571ef78cf01e095b19cca'))
 need(old.count(OLD.encode())==1 and NEW.encode()not in old,'one exact source literal');new=old.replace(OLD.encode(),NEW.encode());need(new.replace(NEW.encode(),OLD.encode())==old,'whole worker inverse')
 text_old,text_new=old.decode(),new.decode();unchanged={}
 for a,b in zip(ast.parse(text_old).body,ast.parse(text_new).body,strict=True):
  if isinstance(a,ast.FunctionDef):
   need(isinstance(b,ast.FunctionDef)and a.name==b.name,'whole function order')
   if a.name!='main':
    aa=ast.get_source_segment(text_old,a);bb=ast.get_source_segment(text_new,b);need(aa==bb,'complete original '+a.name);unchanged[a.name]=pin(aa.encode())
 need({'run_case','audit_wire','graph_observation','apply_views','module'}<=set(unchanged),'all complete application observers');compile(new,str(out/'CHECK_TRAINING4_D5.v1.py'),'exec');worker=put(out/'CHECK_TRAINING4_D5.v1.py',new)
 copied=[]
 for name,(size,sha)in COPIES.items():
  raw=read(D4/'training4-controls-v1'/name,dict(bytes=size,sha256=sha))
  if name.endswith('.py'):compile(raw,str(out/name),'exec')
  copied.append(put(out/name,raw))
 relation=dict(schema='heptatorch.d5.training4.complete-source-rebinding.v1',before=dict(path=str(p),**pin(old),source=text_old),after=dict(**worker,source=text_new),edits=[dict(before=OLD,after=NEW)],whole_inverse=True,complete_unchanged_functions=unchanged,unchanged_helpers_outer_and_plan=copied,limits=LIMITS,native_executed=False,Torch_executed=False)
 put(out/'COMPLETE_WORKER_RELATION.json',enc(relation))
 bp=D5/'native-binding-v1/NATIVE_IMAGE_BINDING.json';br=read(bp,dict(bytes=255912,sha256='7f6af99bbfca6fa74e7d9f21e48eb28eb31163c904400b279bbfd81fed078311'));bind=json.loads(br)
 need(bind['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and bind['runtime']['content']['sha256']==NEW,'complete new source/image binding')
 need(bind['source_counts']==dict(functions=4668,blocks=45290,instructions=215006,units_planned=64),'fixed new source population')
 need(bind['image']['content']['bytes']==16359424 and bind['image']['content']['sha256']=='f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4','exact real D5 image');read(Path(bind['image']['path']),bind['image']['content'])
 mp=D5/'machine-v2/controls/result/REPORT.json';mr=read(mp,dict(bytes=141843,sha256='5f70bc7bf8915173aafc1fbe101a97fe1e22ec78c1a1a1d330e4ee09edd26dfa'));machine=json.loads(mr)
 tp=D5/'machine-process-v2/TERMINAL.json';tr=read(tp);terminal=json.loads(tr)
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['units_decoded']==64 and machine['imported_call_occurrences']==27456,'complete actual MACHINE64')
 need(machine['native']==dict(path=bind['image']['path'],**{k:bind['image']['content'][k]for k in('bytes','sha256')})and machine['original14_limits']==bind['original14_limits'],'same image and original14 limits')
 need(machine['expected_source_counts']==dict(functions=4668,blocks=45290,instructions=215006,unit_count=64,external_calls=27456),'same source and actual import census')
 for k in('all110_files_fully_read','all113_package_versions_rechecked','all64_call_matrices_recomputed','all64_machine_frames_decoded','all65_products_fully_read','all_inputs_unchanged','whole_stack_longest_path_recomputed'):need(machine[k]is True,'original machine gate '+k)
 need(terminal['status']=='PASS'and terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['timed_out']is False and terminal['wait_returned']is True,'actual new MACHINE terminal')
 op=D4/'training4-controls-v1/NATIVE_REQUEST.json';oldq=read(op,dict(bytes=6827,sha256='34086aefe3b338143db12be3f905a989065626787c7b74220a1349fa571c0592'));original=json.loads(oldq);q=json.loads(oldq)
 need(q['kind']=='candidate-native'and q['limits']==LIMITS and q['cohort']==dict(cases=4,stages=52),'original4/52 resources')
 q['worker']=worker;q['image']={k:bind['image'][k]for k in('path','content')};q['image_binding']=dict(path=str(bp),content=pin(br))
 for row in q['control_inputs']:
  p=Path(row['path'])
  if p.parent==D4/'training4-controls-v1':p=out/('CHECK_TRAINING4_D5.v1.py'if p.name=='CHECK_TRAINING4.py'else p.name)
  elif 'durable-machine-core'in p.parts and p.name=='REPORT.json':p=mp
  row.update(path=str(p),content=pin(read(p)))
 for p in(tp,out/'COMPLETE_WORKER_RELATION.json'):q['control_inputs'].append(dict(path=str(p),content=pin(read(p))))
 q['plan']=dict(path=str(out/'LEGAL_TRAINING4_PLAN.json'),content=pin(read(out/'LEGAL_TRAINING4_PLAN.json')))
 q['output']=str(D5/'actual-training-native4-v1/result');q['worker_report_path']=str(Path(q['output'])/'REPORT.json');need(not Path(q['output']).parent.exists(),'new application identity')
 for k in('reference','client_manifest'):read(Path(q[k]['path']),q[k]['content'])
 need(q['reference']['content']['sha256']=='ef15dd4f7f45f3ecd45a62db22d19ebb92749c4cf0a716cde2e613a285bbedf7','same original19258 reference')
 cm=json.loads(read(Path(q['client_manifest']['path'])));client=Path(q['client'])/'heptatorch';need(len(cm)==16 and set(cm)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'complete unchanged D4 client16')
 for name,wanted in cm.items():read(client/name,wanted)
 allowed={'worker','control_inputs','image','image_binding','output','plan','worker_report_path'};need({k:original[k]for k in original if k not in allowed}=={k:q[k]for k in q if k not in allowed},'original reference/client/options/limits retained')
 newq=enc(q);qr=dict(schema='heptatorch.d5.training4.complete-request-rebinding.v1',before=dict(path=str(op),**pin(oldq),source=oldq.decode()),after=dict(**pin(newq),source=newq.decode()),changed_fields=sorted(k for k in q if q[k]!=original[k]),allowed_fields=sorted(allowed),all_other_fields_equal=True,limits=LIMITS,original86442_FAIL_preserved=True,reference19258_reexecuted=False,machine_report=dict(path=str(mp),content=pin(mr)),machine_terminal=dict(path=str(tp),content=pin(tr)))
 put(out/'COMPLETE_REQUEST_RELATION.json',enc(qr));request=put(out/'NATIVE_REQUEST.json',newq)
 report=dict(status='PASS_PREPARED_NEW_D5_APPLICATION_ONLY',worker=worker,request=request,machine_report=qr['machine_report'],machine_terminal=qr['machine_terminal'],complete_functions_unchanged=unchanged,complete_client16_unchanged=q['client_manifest'],native_executed=False,Torch_executed=False)
 put(out/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
