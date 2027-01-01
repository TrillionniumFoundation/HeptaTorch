#!/usr/bin/env python3
"""Bind unchanged legal12 observers to the completed d42b native build."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
OLD=H/'native12-active-planner-v1';OUT=H/'native12-active-metadata-v1';PREP=H/'native12-prepared-metadata-v1'
N=Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1/natived42bfcd2-lowp-adam-rankn-local-v1')
P=H/'metadata-transpose-first-refusal-v1/actual-source-v4/result/package'
OLD_PINS={
 'CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py':(25227,'0208cfa187fa07619d7650fb9d3cf0a2bfa772fee7539b3068ab8030eb5420d4'),
 'READ_COMPLETE_RANKN_NATIVE_BINDING.v1.py':(12181,'3886750167f76a35a759a28573005ad77445ab6256bd885105c565927354c4e9'),
 'RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py':(4595,'4b87c8b2070e7798070f08061aeba6f26cbeedb1fc7582db5bd17aa78ea0c369'),
 'PROC_EXIT_NATIVE_HELPERS.v2.py':(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
 'PROC_EXIT_PIPE_SUPERVISOR.v3.py':(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')}
RUNTIME=(16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')
PROFILE=(36380,'b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34')
IMAGE=(16662528,'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134')
BUILD=(112143,'b4f39976805fb27e63f72af7656da439154d5eb9baac0d2bdef86a04953aff3c')
REPORT=(235386,'ade3ff2d694115579209882c476426adb79e97193793b2c61a075b8a23b829da')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def read(p,want):
 a=p.stat();b=p.read_bytes();z=p.stat();assert not p.is_symlink()and all(getattr(a,k)==getattr(z,k)for k in('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'))and(len(b),pin(b)['sha256'])==want;return b
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic();inputs=[]
 data={}
 for n,want in OLD_PINS.items():data[n]=read(OLD/n,want);inputs.append(dict(path=str(OLD/n),content=pin(data[n])))
 source_inputs=[(P/'PROFILE.json',PROFILE),(P/'source82/tools/current_runtime/source/runtime.hepta',RUNTIME),(N/'REPORT.json',REPORT),(N/'cold/build.json',BUILD),(N/'cold/heptatorch',IMAGE)]
 for p,want in source_inputs:b=read(p,want);inputs.append(dict(path=str(p),content=pin(b)))
 report=json.loads(read(N/'REPORT.json',REPORT));build=json.loads(read(N/'cold/build.json',BUILD))
 assert report['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'and report['exit_code']==0 and report['stdout_EOF']and report['stderr_EOF']
 assert build['status']=='PASS_NATIVE_BUILD_ONLY'and build['objects_reused']is False and build['all_inputs_unchanged']is True and len(build['processes'])==65 and len(build['units'])==64
 assert build['complete_core_bodies_matched']==4633 and build['source_sha256']==RUNTIME[1]and build['native_sha256']==IMAGE[1]
 relations=[]
 def change(name,old,edits):
  before=old.decode();s=before;rows=[]
  for a,b,count in edits:
   assert s.count(a)==count;s=s.replace(a,b);rows.append(dict(before=a,after=b,occurrences=count))
  after=s
  for e in reversed(rows):assert s.count(e['after'])==e['occurrences'];s=s.replace(e['after'],e['before'])
  assert s==before;ast.parse(after);relations.append(dict(path=name,before=before,after=after,edits=rows,whole_inverse=True));return after.encode()
 def literal(n,h):return '('+str(n)+',"'+h+'")'
 worker='CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py'
 data[worker]=change(worker,data[worker],[(literal(16654336,'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb'),literal(*IMAGE),1),(literal(33807,'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0'),literal(*PROFILE),1)])
 reader='READ_COMPLETE_RANKN_NATIVE_BINDING.v1.py'
 edits=[('completed fb49ad9f','completed d42bfcd2',1),(literal(33807,'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0'),literal(*PROFILE),1),(literal(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'),literal(*RUNTIME),1),(literal(110171,'75d1073f80ddce11869cbe52dd297862d84a8f72c6a07ffaf7dfa9356d0317cc'),literal(*BUILD),1),(literal(16654336,'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb'),literal(*IMAGE),1),(literal(228963,'8bcaf0a8f5f833b0996d841a4a495b5f64a718df54c383fb9799b2c4172e637f'),literal(*REPORT),1),('COUNTS=dict(functions=4627,blocks=44985,instructions=212917,units_planned=64)','COUNTS=dict(functions=4633,blocks=45024,instructions=213059,units_planned=64)',1),('build["complete_core_bodies_matched"]==4627','build["complete_core_bodies_matched"]==4633',1),(literal(*OLD_PINS[worker]),literal(len(data[worker]),pin(data[worker])['sha256']),1)]
 data[reader]=change(reader,data[reader],edits)
 pp=H/'native12-prepared-planner-v1/PREPARE_NATIVE12_REQUEST.v2.py';pb=read(pp,(5795,'42f47efccb32d4db829b0ed5d514c1d26217a7184877b7a723a6e9ef741fd8fb'));inputs.append(dict(path=str(pp),content=pin(pb)))
 prepared=change('PREPARE_NATIVE12_REQUEST.v3.py',pb,[("RUNTIME=(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80')","RUNTIME=(16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')",1),("PROFILE=(33807,'b091ce37e32e48298bd6f0b3e92cdfaf766dfd2328bbe8d191d12951eb33bfa0')","PROFILE=(36380,'b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34')",1)])
 def bodies(b):
  tree=ast.parse(b);return {n.name:ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
 assert bodies(data[worker])==bodies(read(OLD/worker,OLD_PINS[worker]))
 for n in('RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py'):assert data[n]==read(OLD/n,OLD_PINS[n])
 actual={k:dict(bytes=v[0],sha256=v[1])for k,v in dict(runtime=RUNTIME,profile=PROFILE,image=IMAGE,build=BUILD,native_report=REPORT).items()};actual.update(actual_native65_status=report['status'],actual_native65_exit=0,source_units=64,actual_native_processes=65)
 data['ACTUAL_NATIVE_PINS.json']=enc(actual);data['COMPLETE_CONTROL_RELATIONS.json']=enc(dict(schema='heptatorch.metadata-native12.complete-control-relations.v1',relations=relations,all_worker_function_bodies_AST_equal=True,all_comparison_lifecycle_protocol_functions_byte_unchanged=True,original_limits_unchanged=True,oracle_unchanged=True,client14_unchanged=True,source_VM_or_native_or_Torch_executed=False))
 OUT.mkdir(exist_ok=False);PREP.mkdir(exist_ok=False)
 for n,b in data.items():put(OUT/n,b)
 put(PREP/'PREPARE_NATIVE12_REQUEST.v3.py',prepared)
 for p,want in source_inputs:read(p,want)
 for n,want in OLD_PINS.items():read(OLD/n,want)
 used=time.process_time()-cpu;elapsed=time.monotonic()-wall;assert used<=10 and elapsed<=15
 result=dict(schema='heptatorch.adam-lowp-rankn.native12-controls-prepared.v1',status='PREPARED_BOUND_TO_REPORTED_NATIVE65_FULL_READER_PENDING',files=[dict(path=n,**pin(b))for n,b in data.items()],inputs=inputs,actual_native_pins=actual,new_native_execution=False,Torch_execution=False,source_VM_execution=False,application_qualification=False,aggregate_cgroup_qualification=False,CPU_seconds=used,wall_seconds=elapsed)
 put(OUT/'REPORT.json',enc(result));put(PREP/'REPORT.json',enc(dict(status='PREPARED_NEW_NATIVE12_CONTROLS_NOT_EXECUTED',controls=pin(enc(result)),preparer=pin(prepared),actual_native_pins=actual,CPU_seconds=used,wall_seconds=elapsed)));print(json.dumps({k:result[k]for k in('status','actual_native_pins','CPU_seconds','wall_seconds')},sort_keys=True))
if __name__=='__main__':main()
