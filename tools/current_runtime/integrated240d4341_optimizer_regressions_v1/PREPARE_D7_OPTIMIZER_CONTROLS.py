#!/usr/bin/env python3
"""Bind five unchanged finite optimizer algorithms to the actual D7 machine and client16.

Read-only with respect to every old input. No native, VM, Torch or compiler execution.
All new files are create-only. Complete original/new source texts remain reversible.
"""
import ast,copy,hashlib,json,os,resource,signal,stat,time,traceback
from pathlib import Path

B=Path('/workspace/library-files/heptatorch-execution-cp175')
O=B/'precision/d7-optimizer-regressions-v1'
A=B/'precision/final-metadata-image-regressions-v1/e157e693'
BASE=B/'precision/final-metadata-image-regressions-v1/basis-v1/basis'
L=B/'owner/adam-lowprecision-rankn-v1'
H=B/'root-lowp-highrank-native-v1/controls-e157-v3'
C=B/'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'
NATIVE_BINDING=B/'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json'
MACHINE=Path('/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/result/REPORT.json')
MACHINE_TERMINAL=B/'root-integrated-runtime-v7/machine-process-v1/TERMINAL.json'
IMAGE=Path('/tmp/heptatorch-root-integrated-runtime-v7/native65/cold/heptatorch')
RAW_ROOT=Path('/tmp/heptatorch-precision-d7-optimizer-regressions-v1')
EXPECTED_IMAGE=(16384000,'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
EXPECTED_RUNTIME=(16237479,'240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
EXPECTED_PROFILE=(86249,'c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314')
EXPECTED_CLIENT=(3088,'b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d')
SCHEMA='heptatorch.integrated240d4341.optimizers.machine64-image-binding.v1'
ORIGINAL14=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
COHORTS={
 'lowp12':dict(request=L/'native12-prepared-rebind-v1/REQUEST.json',worker=L/'native12-active-rebind-v1/CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py',outer=L/'native12-active-rebind-v1/RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py',worker_pin=(25227,'4bf38c14b2806d03bcb92520c2a47ccaa7812c4b35591fdff126ae8352a52b5b')),
 'layout12':dict(request=H/'REQUEST.json',worker=H/'CHECK_LAYOUT12_NATIVE.py',outer=H/'RUN_LAYOUT12_NATIVE_ONCE.py',worker_pin=(25303,'badfcee39bb4dc3a3deee5a52fe830226fdb6e6d9bfc42eb19555d2a5dd2b64d')),
 'rmsprop20':dict(request=A/'rmsprop/APPLICATION_REQUEST.v1.json',worker=A/'rmsprop/controls/CHECK_NATIVE_RMSPROP20.e157.v1.py',outer=A/'rmsprop/controls/RUN_NATIVE_RMSPROP20_ONCE.v2.py',worker_pin=(22158,'3fe1ea5176dca4f62b767b2ac47f1e32478a178ffc16fb1d55797b667124adc4')),
 'adagrad20':dict(request=A/'adagrad/APPLICATION_REQUEST.v1.json',worker=A/'prepared-v1/controls/CHECK_NATIVE_ADAGRAD20.py',outer=A/'prepared-v1/controls/RUN_NATIVE_ADAGRAD20_ONCE.v2.py',worker_pin=(22326,'1ac760c0e6fd97de7c57d430a3ed49976af08a3ca8ec25fc7d07d393dd64f695')),
 'sgd20':dict(request=A/'sgd/machine-binding-v1/APPLICATION_REQUEST.v1.json',worker=A/'prepared-v1/controls/CHECK_NATIVE_SGD20.py',outer=A/'prepared-v1/controls/RUN_NATIVE_SGD20_ONCE.v3.py',worker_pin=(43717,'775054c30bcbd0f4a68a69d38a491abaa05ca7ca830355f6ee550109fad626dc')),
}
def need(x,m):
 if not x:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'ordinary input '+str(p));return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,wanted=None):
 p=Path(p);before=physical(p);b=p.read_bytes();need(before==physical(p)and len(b)==before[3],'stable complete read '+str(p))
 if wanted:need((len(b),pin(b)['sha256'])==tuple(wanted),'fixed bytes '+str(p))
 return b,dict(path=str(p),content=pin(b),physical=before)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete new write')
 need(p.read_bytes()==b,'complete new readback');return dict(path=str(p),content=pin(b))
def definitions(s):
 return {n.name:(ast.dump(n,include_attributes=False),ast.get_source_segment(s,n))for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def checked_manifest(directory,manifest_path,wanted=None):
 raw,row=read(manifest_path,wanted);v=json.loads(raw);need({str(p.relative_to(directory))for p in directory.rglob('*.py')}==set(v),'complete recursive client population')
 files={}
 for name,want in v.items():
  body,item=read(directory/name,(want['bytes'],want['sha256']));need(all(item['content'][k]==x for k,x in want.items()),'all declared client hashes');files[name]=(body,item)
 return raw,row,v,files
def client_relations(out):
 newraw,newrow,manifest,new=checked_manifest(C/'client/heptatorch',C/'MANIFEST.json',EXPECTED_CLIENT);need(len(new)==16,'actual unified client16')
 relations=[]
 for label,directory,mpath in [('adam-lowp14',L/'client-v1/client/heptatorch',L/'client-v1/CLIENT14_MANIFEST.json'),('rmsprop-adagrad-sgd14',BASE/'client/heptatorch',BASE/'client/CLIENT14_MANIFEST.json')]:
  oldraw,oldrow,oldmanifest,old=checked_manifest(directory,mpath);need(len(old)==14,'exact old14')
  rows=[]
  for name,(before,brow)in old.items():
   newname='optim/__init__.py'if name=='optim.py'else name;after,arow=new[newname];od,nd=definitions(before.decode()),definitions(after.decode())
   need(set(od)<=set(nd),'all existing named definitions retained')
   changed=[n for n in od if od[n][0]!=nd[n][0]]
   allowed={'__init__.py':set(),'_functional.py':set(),'_tensor.py':{'_native_owned_grad_node'},'nn.py':{'Module'},'optim.py':{'_real','_rate_bits','_rate64_bits','_options','SGD'}|({'Adam'}if label!='adam-lowp14'else set())}.get(name,set())
   need(set(changed)<=allowed,'only independently identified existing definition changes '+label+'/'+name)
   if name=='optim.py':
    for n in('RMSprop','Adagrad','AdamW'):need(od[n]==nd[n],'complete unchanged class text and AST '+n)
    if label=='adam-lowp14':need(od['Adam']==nd['Adam'],'complete unchanged lowp Adam class')
   rows.append(dict(old_name=name,new_name=newname,before=brow,after=arow,whole_equal=before==after,unchanged_definitions=[n for n in od if od[n]==nd[n]],changed_definitions=changed,added_definitions=sorted(set(nd)-set(od)),before_text=before.decode()if before!=after else None,after_text=after.decode()if before!=after else None))
  relations.append(dict(role=label,old_manifest=oldrow,old_manifest_text=oldraw.decode(),new_manifest=newrow,new_manifest_text=newraw.decode(),files=rows,added_files=[dict(name=n,content=new[n][1]['content'],text=new[n][0].decode())for n in sorted(set(new)-{r['new_name']for r in rows})]))
 relation=dict(schema='heptatorch.d7.optimizer-client14-to16.complete-source-relations.v1',status='PASS_COMPLETE_SOURCE_RELATIONS_ONLY',relations=relations,notes=['Existing Adam and AdamW full class bodies are identical to the exact original lowp12/layout12 client.','RMSprop and Adagrad full class bodies are identical in both old clients.','SGD and shared learning-rate helpers retain the already implemented scheduler type/signed-rate/initial_lr additions, explicitly shown in full.','The older general14 Adam lowp-rank gate differs and is irrelevant to its RMSprop/Adagrad/SGD cases; it is preserved as a complete explicit difference.','No numerical/application qualification is inferred from source relations.'])
 path=out/'COMPLETE_CLIENT_RELATIONS.json';put(path,enc(relation));return manifest,path
def machine_binding(out):
 raw,original=read(NATIVE_BINDING,(255914,'85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'));q=json.loads(raw)
 mr,mrow=read(MACHINE,(141349,'b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee'));m=json.loads(mr)
 tr,trow=read(MACHINE_TERMINAL,(886,'285e0374317e555e28517e5c4cf266b709699c4572f5b8df883260831aa89b92'));t=json.loads(tr)
 need(q['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'and q['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual original D7 native binding')
 need(q['original14_limits']==m['original14_limits']==ORIGINAL14 and q['source_units']==64 and q['completed_native_processes']==65 and q['objects_reused']is False and q['native_application_execution_inherited']is False,'original64+link/14bounds/no inheritance')
 for field,want in [('runtime',EXPECTED_RUNTIME),('profile',EXPECTED_PROFILE),('image',EXPECTED_IMAGE)]:need((q[field]['content']['bytes'],q[field]['content']['sha256'])==want,'exact D7 '+field)
 need(q['image']['path']==str(IMAGE)and m['native']==dict(path=str(IMAGE),bytes=EXPECTED_IMAGE[0],sha256=EXPECTED_IMAGE[1]),'same actual machine image')
 need(m['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and m['units_decoded']==64 and m['imported_call_occurrences']==27476 and m['stack']['required_stack_bytes']==471744,'exact actual complete machine64 census/stack')
 need(m['expected_source_counts']==dict(functions=4671,blocks=45335,instructions=215204,external_calls=27476,unit_count=64),'same whole-source machine population')
 for key in('all110_files_fully_read','all113_package_versions_rechecked','all14_limits_unchanged','all64_call_matrices_recomputed','all64_machine_frames_decoded','all65_products_fully_read','all_inputs_unchanged','all_new_metadata_versions_unchanged','complete_actual_header_HIA_model_replayed','original65_process_records_fully_verified','whole_stack_longest_path_recomputed'):need(m[key]is True,'actual original machine gate '+key)
 need(t['status']=='PASS'and t['exit_code']==0 and t['stdout_EOF']is True and t['stderr_EOF']is True and t['wait_returned']is True and t['timed_out']is False and t['actual_resources_pass']is True,'same original machine terminal')
 request_raw,_=read(MACHINE_TERMINAL.parent/'REQUEST.json',(557,'32fc6a515915218ced0a8b40d3c484b3764526fda504926496b158ffe89fe8ff'))
 need(t['request']=={k:pin(request_raw)[k]for k in('bytes','sha256')},'machine terminal joined to actual request')
 request=json.loads(request_raw);need(request['argv'][-1]==str(MACHINE.parent.parent/'RUN_MACHINE64_LOCAL.py')and request['RLIMIT_AS_bytes']==4294967296 and request['wall_seconds']==600 and request['nice']==19,'same original machine command and resource contract')
 for stream in('stdout','stderr'):
  body,_=read(MACHINE_TERMINAL.parent/stream);need(t[stream]=={k:pin(body)[k]for k in('bytes','sha256')},'machine terminal exact '+stream)
 need(m['original65']['sha256']==q['original_build_report']['content']['sha256']and m['actual_local65_report']['sha256']==q['original_native_outer_report']['content']['sha256'],'same actual native process reports')
 inputs={}
 def add(path,wanted=None):
  b,row=read(Path(path),wanted)
  if str(path)in inputs:need(inputs[str(path)]==row,'same repeated actual input')
  inputs[str(path)]=row;return b,row
 for row in q['checked_inputs']:add(row['path'],(row['content']['bytes'],row['content']['sha256']))
 for path,row in m['watched_inputs'].items():add(path,(row['bytes'],row['sha256']))
 for row in(original,mrow,trow):add(row['path'],(row['content']['bytes'],row['content']['sha256']))
 for name in('source_index','complete_current_image_startup_stack'):
  row=m[name];add(row['path'],(row['bytes'],row['sha256']))
 row=m['complete_machine_proof']['compressed'];add(row['path'],(row['bytes'],row['sha256']))
 for filename in('REQUEST.json','stdout','stderr'):
  p=MACHINE_TERMINAL.parent/filename
  if p.is_file():add(p)
 rb,rrow=add(q['runtime']['path'],EXPECTED_RUNTIME)
 need(rb.count(b'fn r57_sgd_lowp_element_v5(')==1 and rb.count(b'fn r57_sgd_lowp_loop_v5(')==1,'complete actual lowp v5 provider present')
 q=copy.deepcopy(q);q.update(schema=SCHEMA,checked_inputs=list(inputs.values()),whole_machine_readback_claimed=True,complete_machine64_actual_admission=True,machine64_source_and_image_bound=True,machine64_units=64,machine64_imported_calls=27476,machine64_stack=m['stack'],actual_machine_report=mrow,actual_machine_terminal=trow,source_native_binding_original=original,runtime_has_lowp_v5_provider=True,aggregate_cgroup_qualification=False,full_Owner_qualification=False)
 for row in inputs.values():need(read(row['path'])[1]==row,'all machine-join inputs unchanged')
 p=out/'NATIVE_MACHINE_IMAGE_BINDING.json';put(p,enc(q));return p,q
def change(s,old,new,edits):
 need(s.count(old)==1,'unique exact source edit '+old[:90]);r=s.replace(old,new);need(r.count(new)==1 and r.replace(new,old)==s,'complete exact source inverse');edits.append(dict(before=old,after=new));return r
def source_relation(before,after,edits,allowed):
 s=before
 for e in edits:s=s.replace(e['before'],e['after'])
 need(s==after,'whole forward text')
 for e in reversed(edits):s=s.replace(e['after'],e['before'])
 need(s==before,'whole inverse text')
 od,nd=definitions(before),definitions(after);need(od.keys()==nd.keys(),'all original function population unchanged')
 changed=[n for n in od if od[n]!=nd[n]];need(set(changed)<=set(allowed),'only source identity/population admission changed')
 need('run_case'not in changed,'entire real application algorithm unchanged')
 compile(after,'<new bounded control>','exec')
 return dict(before=pin(before.encode()),after=pin(after.encode()),before_text=before,after_text=after,edits=edits,changed_functions=changed,all_other_complete_function_bodies_unchanged=True,all_other_AST_unchanged=True)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();out=O/'prepared-v1';out.mkdir(exist_ok=False)
 report=dict(status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,old_executions_changed=False)
 try:
  manifest,client_relation_path=client_relations(out);binding_path,binding=machine_binding(out)
  control_relations=[];requests=[]
  for name,config in COHORTS.items():
   target=out/name;target.mkdir();before,_=read(config['worker'],config['worker_pin']);before=before.decode();after=before;edits=[]
   if name=='sgd20':
    od=ast.parse(after)
    for node in od.body:
     if isinstance(node,ast.Assign)and any(isinstance(v,ast.Name)and v.id=='CLIENT_PINS'for v in node.targets):old=ast.get_source_segment(after,node);break
    after=change(after,old,'CLIENT_PINS = '+json.dumps({k:[v['bytes'],v['sha256']]for k,v in manifest.items()},indent=4),edits)
    after=change(after,"OPTIM = (77788, '821a8bbe14f31c730d0312972ca4844ebe7356ed5ee9bb68209f664414aaa3c8')","OPTIM = (78633, '5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8')",edits)
    after=change(after,"'heptatorch.native-lowprecision-public20.image-binding.v1'",repr(SCHEMA),edits)
    after=change(after,"'PASS_READONLY_NEW_NATIVE65_SOURCE_IMAGE_BINDING'","'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'",edits)
    after=change(after,"    return record, (image['content']['bytes'], image['content']['sha256'])","    need((image['content']['bytes'], image['content']['sha256']) == "+repr(EXPECTED_IMAGE)+" and (record['runtime']['content']['bytes'], record['runtime']['content']['sha256']) == "+repr(EXPECTED_RUNTIME)+" and (record['profile']['content']['bytes'], record['profile']['content']['sha256']) == "+repr(EXPECTED_PROFILE)+", 'exact actual D7 image/source/profile')\n    need(record['machine64_units'] == 64 and record['machine64_imported_calls'] == 27476 and record['machine64_stack']['required_stack_bytes'] == 471744, 'actual D7 whole machine census and stack')\n    return record, (image['content']['bytes'], image['content']['sha256'])",edits)
    after=change(after,"paths = sorted((a.client / 'heptatorch').glob('*.py'))","paths = sorted((a.client / 'heptatorch').rglob('*.py'))",edits)
    after=change(after,"{p.name for p in paths} == set(CLIENT_PINS), 'exact unchanged complete current14 client'","{str(p.relative_to(a.client / 'heptatorch')) for p in paths} == set(CLIENT_PINS), 'exact unified complete client16'",edits)
    after=change(after,"initial = [binding(p, tuple(CLIENT_PINS[p.name])) for p in paths]","initial = [binding(p, tuple(CLIENT_PINS[str(p.relative_to(a.client / 'heptatorch'))])) for p in paths]",edits)
    after=change(after,"        report['whole_inputs_before'] = initial","        initial += [binding(Path(row['path']), (row['content']['bytes'], row['content']['sha256'])) for row in proof['checked_inputs']]\n        report['whole_inputs_before'] = initial",edits)
    allowed=('main','validate_image_binding')
   else:
    for old,new in[("(2683,\"37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987\")",repr(EXPECTED_CLIENT)),("(1787,\"dedcd7368ab0e491a3316a6f9480beeff2bf854973c918a70d94758ca5ab25b7\")",repr(EXPECTED_CLIENT)),("(16666624,\"186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6\")",repr(EXPECTED_IMAGE)),("(16666624, '186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6')",repr(EXPECTED_IMAGE)),("(38681,\"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8\")",repr(EXPECTED_PROFILE)),("(38681, '7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8')",repr(EXPECTED_PROFILE)),("(16107085, 'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719')",repr(EXPECTED_RUNTIME))]:
     if old in after:after=change(after,old,new,edits)
    oldschema='heptatorch.adam-lowprecision.native65-image-binding.v1'if name in('lowp12','layout12')else'heptatorch.adagrad-f32.native65-image-binding.v1'
    after=change(after,oldschema,SCHEMA,edits)
    if name in('lowp12','layout12'):
     after=change(after,'"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719" and binding["runtime"]["content"]["bytes"]==16107085',repr(EXPECTED_RUNTIME[1])+' and binding["runtime"]["content"]["bytes"]=='+str(EXPECTED_RUNTIME[0]),edits)
     after=change(after,'len(manifest)==14 and {x.name for x in(a.client/"heptatorch").glob("*.py")}==set(manifest),"whole candidate client14"','len(manifest)==16 and {str(x.relative_to(a.client/"heptatorch"))for x in(a.client/"heptatorch").rglob("*.py")}==set(manifest),"whole unified client16"',edits)
     after=change(after,'  initial.append(P.binding(a.image,image_pin))','  need(binding["complete_machine64_actual_admission"]is True and binding["machine64_source_and_image_bound"]is True and binding["machine64_units"]==64 and binding["machine64_imported_calls"]==27476 and binding["machine64_stack"]["required_stack_bytes"]==471744,"same actual complete D7 machine64")\n  initial.append(P.binding(a.image,image_pin))',edits)
    else:
     after=change(after,'len(manifest)==14 and {p.name for p in(a.client/"heptatorch").glob("*.py")}==set(manifest),"complete14 client"','len(manifest)==16 and {str(p.relative_to(a.client/"heptatorch"))for p in(a.client/"heptatorch").rglob("*.py")}==set(manifest),"complete unified16 client"',edits)
     if name=='rmsprop20':
      after=change(after,'binding["machine64_imported_calls"]==27263 and binding["machine64_stack"]["required_stack_bytes"]==471696','binding["machine64_imported_calls"]==27476 and binding["machine64_stack"]["required_stack_bytes"]==471744',edits)
    allowed=('main',)
   rel=source_relation(before,after,edits,allowed);rel.update(cohort=name,original_path=str(config['worker']),new_path=str(target/config['worker'].name));control_relations.append(rel)
   newworker=target/config['worker'].name;put(newworker,after.encode());newouter=target/config['outer'].name;outerraw,outerrow=read(config['outer']);put(newouter,outerraw);compile(outerraw,str(newouter),'exec')
   helperpaths=[]
   for filename,pin_expected in [('PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')),('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'))]:
    oldpath=L/'native12-active-rebind-v1'/filename;raw,_=read(oldpath,pin_expected);p=target/filename;put(p,raw);helperpaths.append(p)
   oldraw,oldrequestrow=read(config['request']);q=json.loads(oldraw);args=q['arguments'];pairs=dict(zip(args[::2],args[1::2]));need(len(pairs)*2==len(args),'exact option pairs')
   replacements={'--client':str(C/'client'),'--client-manifest':str(C/'MANIFEST.json'),'--image':str(IMAGE),'--binding':str(binding_path),'--binding-sha256':pin(binding_path.read_bytes())['sha256'],'--image-binding':str(binding_path),'--image-binding-sha256':pin(binding_path.read_bytes())['sha256'],'--image-bytes':str(EXPECTED_IMAGE[0]),'--image-sha256':EXPECTED_IMAGE[1],'--output':str(RAW_ROOT/name/'result')}
   for k,v in replacements.items():
    if k in pairs:pairs[k]=v
   q['arguments']=[v for k in args[::2]for v in(k,pairs[k])];q['worker']=dict(path=str(newworker),content=pin(newworker.read_bytes()));q['worker_report_path']=str(RAW_ROOT/name/'result/REPORT.json')
   q.update(actual_D7_runtime=dict(bytes=EXPECTED_RUNTIME[0],sha256=EXPECTED_RUNTIME[1]),actual_D7_image=dict(bytes=EXPECTED_IMAGE[0],sha256=EXPECTED_IMAGE[1]),current_client_manifest=dict(path=str(C/'MANIFEST.json'),content=pin((C/'MANIFEST.json').read_bytes())),original_request=oldrequestrow,reference_reexecution=False,retry_count=0,prior_application_qualification_inherited=False)
   for stale in('actual_image','actual_machine_report','source_profile','source_runtime','runtime','image','outer'):q.pop(stale,None)
   if name=='sgd20':q['image_binding']=dict(path=str(binding_path),content=pin(binding_path.read_bytes()));q['outer']=dict(path=str(newouter),content=pin(outerraw))
   else:
    cp=[newworker,newouter,*helperpaths,binding_path,client_relation_path,Path(__file__),C/'MANIFEST.json']
    cp += [Path(pairs[k])for k in('--plan','--reference','--scenarios')if k in pairs]
    q['control_inputs']=[dict(path=str(p),content=pin(p.read_bytes()))for p in cp]
   need(q['limits']==dict(AS_bytes=2147483648,CPU_seconds=90,aggregate_cgroup_enforced=False,alarm_seconds=120,nice=19,outer_seconds=150),'original exact app limits')
   for k in('--plan','--reference','--cases','--scenarios'):
    if k in pairs:need(pairs[k]==dict(zip(args[::2],args[1::2]))[k],'original fixed scenario/reference untouched');read(Path(pairs[k]))
   qp=out/(name+'.REQUEST.json');put(qp,enc(q));requests.append(dict(cohort=name,request=dict(path=str(qp),content=pin(qp.read_bytes())),outer=dict(path=str(newouter),content=pin(outerraw)),original_outer=outerrow,outer_whole_unchanged=True,original_request_text=oldraw.decode(),new_request_text=qp.read_text(),output= pairs['--output'],process_directory=str(O/('actual-'+name+'-v1')/'process')))
  put(out/'COMPLETE_CONTROL_RELATIONS.json',enc(dict(schema='heptatorch.d7.optimizer-five.complete-control-inverses.v1',control_relations=control_relations,requests=requests,all_original_cases_references_observers_numeric_comparators_and_cleanup_bodies_unchanged=True)))
  report.update(status='PASS_PREPARED_FIVE_FIXED_COHORTS_ONLY',requests=requests,source_native_machine_binding=dict(path=str(binding_path),content=pin(binding_path.read_bytes())),complete_client_relations=dict(path=str(client_relation_path),content=pin(client_relation_path.read_bytes())),observed_models=0,application_execution_requested_now=False,original14_limits=ORIGINAL14)
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
  if report['CPU_seconds']>10 or report['wall_seconds']>15:report['status']='FAIL_ORIGINAL_PREPARATION_RESOURCE_BOUND'
  put(O/'PREPARATION_REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_PREPARED_FIVE_FIXED_COHORTS_ONLY'else 1
if __name__=='__main__':raise SystemExit(main())
