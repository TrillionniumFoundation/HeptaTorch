#!/usr/bin/env python3
"""Prepare one fixed20/180 RMSprop cohort on the separately built fb49 image."""
import argparse,ast,hashlib,json,os,resource,signal,time,traceback
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/rmsprop-fb49-native20-v1'
OLD=B/'precision/rmsprop-public-f32-v1/reconnected-prepared-v1'
AD=B/'precision/adagrad-bcf7293-native20-v1'
R=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1'
OWNER_BIND=B/'owner/adam-lowprecision-rankn-v1/native-bind-planner-v1/NATIVE_IMAGE_BINDING.json'
PINS={
 'old_worker':(21782,'b064d0ea58ad3d9865ec47f082ab34a0dfc963967999b9cefa904e6544b6da6d'),
 'base_binding':(295645,'8a0b2414db21d5903a9aea6b18389fe444ddbd28ee91d4c50a9e5c9309081376'),
 'reference':(1829080,'c388a0e1334c4b11c5e9820535297ca320f20c4e2ac0c6440057c0a925949bc9'),
 'plan':(43608,'56adc2be4e45539fcd837760ea39b9b2827f103e26ddebbdfd9dd5eddd1a4e7e'),
 'machine_report':(193493,'95a6af39c1ed9e39b362033a4094112ea939ed277ebbdcd097b27a40e1afe116'),
 'supervisor':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),
 'new_client_manifest':(1787,'dedcd7368ab0e491a3316a6f9480beeff2bf854973c918a70d94758ca5ab25b7'),
}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete exclusive new prepared file');f.flush()
 need(p.read_bytes()==b,'complete prepared readback')
def checked(p,want):
 b=p.read_bytes();need((len(b),pin(b)['sha256'])==want,'complete fixed input '+str(p));return b
def body(s,name):return ast.get_source_segment(s,next(n for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name))
def main():
 start,cpu=time.monotonic(),time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 out=D/'prepared-v1';out.mkdir(parents=True,exist_ok=False)
 report={'schema':'heptatorch.rmsprop.fb49.complete-control-preparation.v1','status':'FAIL','native_executed':False,'Torch_executed':False,'source_VM_executed':False}
 try:
  old_manifest=(OLD/'client-candidate-v1/CLIENT14_MANIFEST.json').read_bytes();new_manifest=checked(AD/'client-inputs-v1/CLIENT14_MANIFEST.json',PINS['new_client_manifest'])
  om=json.loads(old_manifest);nm=json.loads(new_manifest);need(set(om)==set(nm)and len(om)==14,'same complete14 client files')
  client_rows=[]
  for name,want in sorted(nm.items()):
   new=checked(AD/'client-inputs-v1/client/heptatorch'/name,(want['bytes'],want['sha256']));old=checked(OLD/'client-candidate-v1/client/heptatorch'/name,(om[name]['bytes'],om[name]['sha256']))
   if name!='optim.py':need(old==new,'all13 non-optim modules identical')
   else:
    old_optim,new_optim=old,new
    need(body(old.decode(),'RMSprop')==body(new.decode(),'RMSprop'),'whole RMSprop class byte-identical')
    need(not ({n.id for n in ast.walk(ast.parse(body(new.decode(),'RMSprop')))if isinstance(n,ast.Name)}&{'SGD','Adam','AdamW','Adagrad'}),'RMSprop does not delegate to changed optimizer classes')
    aa=[ast.dump(x,include_attributes=False)for x in ast.parse(old).body if not isinstance(x,ast.ClassDef)]
    bn=[x for x in ast.parse(new).body if not isinstance(x,ast.ClassDef)]
    need([ast.dump(x,include_attributes=False)for x in bn[:-1]]==aa and ast.get_source_segment(new.decode(),bn[-1])=='__all__ += ["Adagrad"]','all23 original module-level declarations same plus isolated export append')
   put(out/'client/heptatorch'/name,new);client_rows.append({'name':name,'before':pin(old),'after':pin(new),'whole_equal':old==new})
  put(out/'CLIENT14_MANIFEST.json',new_manifest);put(out/'frozen/CLIENT14_MANIFEST.original-rms.json',old_manifest)
  put(out/'frozen/optim.original-rms.py',old_optim)
  client_relation={'schema':'heptatorch.rmsprop.fb49.root-composed-client-complete-relation.v1','files':client_rows,'optim_before_text':old_optim.decode(),'optim_after_text':new_optim.decode(),'whole_RMSprop_class_identical':True,'other13_identical':True,'all23_original_nonclass_AST_identical':True,'only_extra_nonclass_statement':'__all__ += ["Adagrad"]','same_original_RMSprop_numerical_algorithm':True}
  put(out/'COMPLETE_CLIENT_RELATION.json',enc(client_relation))
  for source,dest,want in[(OLD/'frozen/PREDECLARED_RMSPROP20.json','fixed/PLAN.json',PINS['plan']),(OLD/'actual-reference20-v1/result/REPORT.json','fixed/FIXED_REFERENCE_REPORT.json',PINS['reference']),
                         (AD/'control-derivation-v1/controls/PROC_EXIT_PIPE_SUPERVISOR.v3.py','controls/PROC_EXIT_PIPE_SUPERVISOR.v3.py',PINS['supervisor'])]:put(out/dest,checked(source,want))
  for name,want in [('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')),('RMSPROP_SCENARIOS.py',(6216,'68115ddf941c0da5d3d75cc48e898243afcf183223715a72e135f1423c41a124'))]:put(out/'controls'/name,checked(OLD/'controls'/name,want))
  put(out/'fixed/FIXED_REFERENCE_TERMINAL.json',(OLD/'reference20-process-v1/TERMINAL.json').read_bytes())
  base=checked(OWNER_BIND,PINS['base_binding']);put(out/'basis/NATIVE_IMAGE_BINDING.json',base);bind=json.loads(base)
  mr=checked(R/'machine-v1/controls/result/REPORT.json',PINS['machine_report']);machine=json.loads(mr)
  put(out/'fixed/MACHINE_REPORT.json',mr)
  relations=[]
  def derive(label,before,edits,dest):
   text=before.decode();outtext=text;history=[]
   for a,b,count in edits:
    need(a!=b and outtext.count(a)==count,'exact original '+label+' edit occurrence '+a[:50]);outtext=outtext.replace(a,b);history.append({'before':a,'after':b,'occurrences':count})
   reverse=outtext
   for e in reversed(history):need(reverse.count(e['after'])==e['occurrences'],'whole exact inverse occurrence');reverse=reverse.replace(e['after'],e['before'])
   need(reverse==text,'whole '+label+' inverse');compile(outtext,str(dest),'exec');raw=outtext.encode();put(out/dest,raw)
   rel={'role':label,'before':pin(before),'after':pin(raw),'before_text':text,'after_text':outtext,'edits':history,'whole_inverse':True}
   relations.append(rel);return raw
  wb=checked(OLD/'controls/CHECK_NATIVE_RMSPROP20.v1.py',PINS['old_worker'])
  pairs=[]
  for name,oldval,newval in [('CLIENT_MANIFEST_PIN',(1787,'ab549fa4df5ff674add4cff0da5e52a0be12f920e16360f707505b2276e5965e'),PINS['new_client_manifest']),
                            ('IMAGE_PIN',(16465920,'b60e8f19e63104ed7a71bb6c277579aa9e294ec84fde282c0b4f51a960dda916'),(16654336,'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb')),
                            ('PROFILE_PIN',(134921,'a375e7359eaa3af694ba0c9383d970cfecb887746a300d60d6a365e47a8f3e09'),(33807,'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0')),
                            ('RUNTIME_PIN',(15889836,'1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873'),(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'))]:
   pairs.append((name+'=('+str(oldval[0])+',"'+oldval[1]+'")',name+'=('+str(newval[0])+',"'+newval[1]+'")',1))
  pairs.append(('"heptatorch.rmsprop-f32.native65-image-binding.v1"','"heptatorch.adam-lowprecision.native65-image-binding.v1"',1))
  anchor='  for item in binding["checked_inputs"]:initial.append(P.binding(Path(item["path"]),(item["content"]["bytes"],item["content"]["sha256"])))'
  add='  need(binding["complete_machine64_actual_admission"]is True and binding["machine64_source_and_image_bound"]is True and binding["whole_machine_readback_claimed"]is True and binding["machine64_units"]==64 and binding["machine64_imported_calls"]==27230 and binding["machine64_stack"]["required_stack_bytes"]==470704,"same newly observed complete MACHINE64 source/image gate")\n'+anchor
  pairs.append((anchor,add,1));worker=derive('worker',wb,pairs,Path('controls/CHECK_NATIVE_RMSPROP20.fb49.v1.py'))
  wf={n.name:ast.get_source_segment(wb.decode(),n)for n in ast.parse(wb).body if isinstance(n,ast.FunctionDef)}
  nf={n.name:ast.get_source_segment(worker.decode(),n)for n in ast.parse(worker).body if isinstance(n,ast.FunctionDef)}
  need(set(wf)==set(nf)and [n for n in wf if wf[n]!=nf[n]]==['main'],'all original scenario/numeric/trace/cleanup functions identical')
  ob=(OLD/'controls/RUN_NATIVE_RMSPROP20_ONCE.v1.py').read_bytes()
  need(pin(ob)['git_blob_sha']=='efdbc5a08930cffcd534f2f465696a1e9389a4e2','whole fixed original RMSprop outer')
  outer=derive('outer',ob,[('PROC_EXIT_PIPE_SUPERVISOR.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py',1),('(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")','(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0")',1)],Path('controls/RUN_NATIVE_RMSPROP20_ONCE.v2.py'))
  old_join=(AD/'ATTACH_COMPLETE_MACHINE64.v2.py').read_bytes();need(pin(old_join)['git_blob_sha']=='3aec59948081247558329edd7bba99aa30c46bc4'and len(old_join)==12935,'complete fixed original MACHINE join')
  s=old_join.decode();tree=ast.parse(s);fixed_node=next(n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='FIXED');old_fixed=ast.get_source_segment(s,fixed_node)
  fixed={}
  for rel in ast.literal_eval(fixed_node.value):
   raw=(R/rel).read_bytes();fixed[rel]=(len(raw),pin(raw)['sha256'])
  edits=[("D=B/'precision/adagrad-bcf7293-native20-v1'","D=B/'precision/rmsprop-fb49-native20-v1/prepared-v1'",1),
         ("R=B/'source/adam-lowp-rankn-bcf7293-native65-machine64-v1'","R=B/'source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1'",1),
         (old_fixed,'FIXED='+repr(fixed),1),
         ("BASE_PIN=(294062,'69a211ffa869b37c0cce1308d19f7d957d4910f2c79e58f855b10e8aab2f2e0d')","BASE_PIN=(295645,'8a0b2414db21d5903a9aea6b18389fe444ddbd28ee91d4c50a9e5c9309081376')",1),
         ("DECODED=(4171762,'30fbbbb185633c8cf1e5c33cbcf67165ab948b9036281cc492c358209d31a69c')","DECODED=(4173616,'eb10dd91625e92cc784433609a484363dc2b77ef4b64336f93073592c53ef511')",1),
         ('COUNTS=dict(functions=4626,blocks=44972,instructions=212856,units_planned=64)','COUNTS=dict(functions=4627,blocks=44985,instructions=212917,units_planned=64)',1),
         ("D/'control-derivation-v1/controls/PROC_EXIT_NATIVE_HELPERS.v2.py'","D/'controls/PROC_EXIT_NATIVE_HELPERS.v2.py'",1),
         ("D/'native-binding-v1/NATIVE_IMAGE_BINDING.json'","D/'basis/NATIVE_IMAGE_BINDING.json'",1),
         ('dict(functions=4626,blocks=44972,instructions=212856,unit_count=64,external_calls=27227)','dict(functions=4627,blocks=44985,instructions=212917,unit_count=64,external_calls=27230)',1),
         ("q['imported_call_occurrences']==27227","q['imported_call_occurrences']==27230",1),('total_calls==27227','total_calls==27230',1),
         ('470272','470704',s.count('470272')),('heptatorch.adagrad.bcf7293.complete-machine-admission.v1','heptatorch.rmsprop.fb49.complete-machine-admission.v1',1)]
  join=derive('complete_machine_join',old_join,edits,Path('controls/ATTACH_COMPLETE_MACHINE64.fb49.v1.py'))
  put(out/'frozen/CHECK_NATIVE_RMSPROP20.original.py',wb);put(out/'frozen/RUN_NATIVE_RMSPROP20_ONCE.original.py',ob);put(out/'frozen/ATTACH_COMPLETE_MACHINE64.original.py',old_join)
  put(out/'COMPLETE_CONTROL_INVERSES.json',enc({'schema':'heptatorch.rmsprop.fb49.complete-control-inverses.v1','relations':relations,'all_original_worker_functions_except_main_identical':True,'scenario_and_reference_unchanged':True,'no_application_execution':True}))
  report.update(status='PASS_COMPLETE_CLIENT_CONTROLS_AND_FIXED20_REFERENCE_ONLY',client14=json.loads(new_manifest),worker=pin(worker),outer=pin(outer),machine_join=pin(join),base_binding=pin(base),whole_original_RMSprop_body_identical=True,original_worker_numerical_trace_cleanup_functions_identical=True,counts=bind['source_counts'],expected_machine_counts=machine['expected_source_counts'],original65_and_MACHINE_not_reexecuted=True)
 except BaseException as e:report['failure']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits={'CPU':10,'wall':15,'outer':20,'AS':268435456,'nice':19})
 if report['status'].startswith('PASS_')and(report['CPU_seconds']>10 or report['wall_seconds']>15):report['semantic_status']=report['status'];report['status']='FAIL_ORIGINAL_PREPARATION_RESOURCE_BOUND'
 put(out/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:report.get(k)for k in('status','CPU_seconds','wall_seconds','worker','outer','machine_join','failure')},sort_keys=True));return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
