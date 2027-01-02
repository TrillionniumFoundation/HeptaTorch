#!/usr/bin/env python3
"""Prepare original F64 leaf seed12 on one complete new4068 image; never execute HIA."""
import argparse,ast,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
SOURCE=(16461501,'4068b9b01742bc0b66ac4f953c6939e297da92361b0bac781c4e80d8f5704f20')
PROFILE=(50139,'450a63c499d726a136925bc8df5550693461fcc96dd525b9e5e2373ad9eecd80')
COUNTS=dict(blocks=45882,functions=4736,instructions=217891,units_planned=64)
IMPORTED_CALLS=28040
EXPECTED={
 "ORIGINAL_BASELINE_WORKER.v1.py":(22328,"e41487eb28500db1337386059df6a4f5eb5314b25737fa8bd8057c6b49855348"),
 "CHECK_NATIVE_LEAF_SEED12.4068.v1.py":(22328,"b434476a71f80516f5c01ddf5425c87cf3b53cd46d808516d0fd628cd590b8ff"),
 "COMPLETE_WORKER_INVERSE.json":(46801,"0d99b7fd09cccb63e7b938b3768be11d32de671523a1c618a2271b10cfa0ec9a"),
 "ORIGINAL_REQUEST.json":(6262,"380230f8077aab474819600170ef1a7b1c43b6d1c6395094692ff81ee404d678"),
 "RUN_NATIVE_LEAF_SEED12_ONCE.v1.py":(4603,"ec5e4e2f47b5837f63380a3c2e3ac198a19509586e70d55d9384a003815aef1a"),
 "SUM_COMMON.py":(5118,"262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c"),
 "PROC_EXIT_NATIVE_HELPERS.v2.py":(43508,"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13"),
 "PROC_EXIT_PIPE_SUPERVISOR.v3.py":(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0"),
 "PLAN_LEAF_SEED12.v1.json":(30718,"439a97ad629aa107a442ef55fedfca743e19572f8eaaf621f48cfecaef8c273e"),
 "FIXED_REFERENCE12_REPORT.json":(291101,"9d3f0f8af70bd8c1f03d695c2e432ff5756d5d7d9164cad44e65539a0e1d53cf")}
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def pair(r):return r['bytes'],r['sha256']
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
def binding(p):
 before=p.stat();raw=p.read_bytes();after=p.stat()
 need(before==after,'unchanged complete physical read '+str(p))
 return dict(path=str(p),content=pin(raw),physical=[getattr(after,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')])
def function(s,name):
 fs=[x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)and x.name==name]
 need(len(fs)==1,'one full function '+name);return ast.get_source_segment(s,fs[0])
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument('--binding',type=Path,required=True);ap.add_argument('--binding-sha256',required=True)
 ap.add_argument('--binding-schema',required=True)
 ap.add_argument('--machine',type=Path,required=True);ap.add_argument('--machine-sha256',required=True)
 ap.add_argument('--image-bytes',type=int,required=True);ap.add_argument('--image-sha256',required=True)
 ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10))
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
 D=Path(__file__).resolve().parent;basis={};control_before=[]
 need(a.output.is_absolute()and not a.output.exists(),'new absolute physical output identity')
 for name,want in EXPECTED.items():
  p=D/name;b=p.read_bytes();need(pair(pin(b))==want,'whole fixed original or derived control '+name)
  basis[name]=b;control_before.append(binding(p))
 old=basis['ORIGINAL_BASELINE_WORKER.v1.py'].decode();new=basis['CHECK_NATIVE_LEAF_SEED12.4068.v1.py'].decode()
 relation=json.loads(basis['COMPLETE_WORKER_INVERSE.json']);need(relation['worker']['before_body']==old and relation['worker']['after_body']==new,'complete actual worker bodies')
 inverse=new
 for e in reversed(relation['worker']['edits']):
  need(inverse.count(e['after'])==e['count'],'complete exact reverse replacement');inverse=inverse.replace(e['after'],e['before'])
 need(inverse==old and len(relation['worker']['edits'])==4,'four source identities only, complete inverse')
 names={x.name for x in ast.parse(old).body if isinstance(x,ast.FunctionDef)}
 need(names=={x.name for x in ast.parse(new).body if isinstance(x,ast.FunctionDef)},'all full original functions retained')
 for n in names:need(function(old,n)==function(new,n),'whole original algorithm preserved '+n)
 for name,b in basis.items():
  if name.endswith('.py'):ast.parse(b)
 oq=json.loads(basis['ORIGINAL_REQUEST.json']);q=json.loads(basis['ORIGINAL_REQUEST.json'])
 need(enc(oq['limits'])==enc(LIMITS)and oq['cohort']==dict(cases=12,stages=48),'original application resources and cohort')
 need(oq['schema']=='heptatorch.f32-rankn-leaf-seed-cast.native-request.v1','original request schema')
 brraw=a.binding.read_bytes();mraw=a.machine.read_bytes()
 need(pin(brraw)['sha256']==a.binding_sha256 and pin(mraw)['sha256']==a.machine_sha256,'caller frozen complete actual binding and machine')
 br=json.loads(brraw);m=json.loads(mraw)
 need(br['schema']==a.binding_schema and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','complete new actual source/native65 binding')
 need(pair(br['runtime']['content'])==SOURCE and pair(br['profile']['content'])==PROFILE and enc(br['source_counts'])==enc(COUNTS),'exact4068 complete source identity')
 image=dict(bytes=a.image_bytes,sha256=a.image_sha256)
 need(pair(br['image']['content'])==pair(image)and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'one actual new complete65 image without inherited application')
 sp=importlib.util.spec_from_file_location('lowp_seed_prepare_helpers',D/'PROC_EXIT_NATIVE_HELPERS.v2.py');P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 need(P.strict_equal(br['original14_limits'],P.ORIGINAL14),'all unchanged original14')
 need(m['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and m['native']['sha256']==image['sha256']and m['imported_call_occurrences']==IMPORTED_CALLS and m['all64_machine_frames_decoded']is True,'same actual complete64 machine/census')
 checked=br['checked_inputs'];need(len(checked)==len({r['path']for r in checked}),'no duplicate whole bound input path')
 for r in checked:need(enc(binding(Path(r['path'])))==enc(r),'each entire actual source/native input and physical identity')
 pp=Path(br['profile']['path']);profile=json.loads(pp.read_bytes())
 paths={str(pp.parent/n)for n in profile['files']}|{str(pp),str(pp.parent/profile['builder']['path']),str(pp.parent/profile['stack_inspector']['path'])}
 need(len(paths)==113 and paths<={r['path']for r in checked},'whole113 package explicitly bound')
 client=Path(oq['client'])/'heptatorch';cm=oq['client_manifest'];cmraw=Path(cm['path']).read_bytes()
 need(pin(cmraw)==cm['content'],'whole unchanged client16 manifest');manifest=json.loads(cmraw)
 need(len(manifest)==16 and set(manifest)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'whole unchanged client16 population')
 client_before=[]
 for n,want in manifest.items():
  got=binding(client/n);need(got['content']==want,'whole original client '+n);client_before.append(got)
 plan=json.loads(basis['PLAN_LEAF_SEED12.v1.json']);ref=json.loads(basis['FIXED_REFERENCE12_REPORT.json'])
 need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_LEAF_SEED12'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==48,'original complete reference')
 need(len(plan['cases'])==len(ref['cases'])==12 and enc(ref['site_before'])==enc(ref['site_after'])and enc(ref['input_bindings_before'])==enc(ref['input_bindings_after']),'complete original reference inputs and two full audits')
 for spec,want in zip(plan['cases'],ref['cases']):need(enc(spec)==enc(want['spec'])and len(want['stages'])==4,'all original cases and four exact observations')
 input_before=[binding(a.binding),binding(a.machine),binding(Path(cm['path']))]
 prep=a.output/'prepared';prep.mkdir(parents=True,exist_ok=False)
 copied=('CHECK_NATIVE_LEAF_SEED12.4068.v1.py','RUN_NATIVE_LEAF_SEED12_ONCE.v1.py','SUM_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PLAN_LEAF_SEED12.v1.json','FIXED_REFERENCE12_REPORT.json')
 for name in copied:put(prep/name,basis[name])
 rows={n:dict(path=str(prep/n),content=pin(basis[n]))for n in copied}
 q['worker']=rows['CHECK_NATIVE_LEAF_SEED12.4068.v1.py'];q['plan']=rows['PLAN_LEAF_SEED12.v1.json'];q['reference']=rows['FIXED_REFERENCE12_REPORT.json']
 q['image_binding']=dict(path=str(a.binding),content=pin(brraw));q['machine']=dict(path=str(a.machine),content=pin(mraw))
 q['expected_image']=image;q['image_binding_schema']=a.binding_schema;q['checked_inputs_count']=len(checked)
 q['control_inputs']=[rows[n]for n in copied if n!='CHECK_NATIVE_LEAF_SEED12.4068.v1.py']+[q[k]for k in('image_binding','machine','client_manifest')]
 q['output']=str(a.output/'result');q['persistent_report']=str(a.output/'REPORT.json');q['worker_report_path']=str(a.output/'result'/'REPORT.json')
 changed={'worker','plan','reference','control_inputs','image_binding','machine','expected_image','image_binding_schema','checked_inputs_count','output','persistent_report','worker_report_path'}
 need(set(oq)==set(q)and all(enc(q[k])==enc(oq[k])for k in set(q)-changed),'all original nonidentity request semantics unchanged')
 qraw=enc(q);put(a.output/'REQUEST.json',qraw)
 changes=[dict(key=k,before=oq[k],after=q[k])for k in sorted(changed)if enc(oq[k])!=enc(q[k])]
 inverseq=json.loads(qraw)
 for e in reversed(changes):need(enc(inverseq[e['key']])==enc(e['after']),'exact request reverse');inverseq[e['key']]=e['before']
 need(enc(inverseq)==enc(oq),'whole original request type-sensitive inverse')
 inverse=dict(schema='heptatorch.f64-leaf-seed4068.complete-native-control-inverse.v1',status='PASS_SOURCE_CONTROL_RELATION_ONLY',worker=relation['worker'],
  outer=dict(before_body=basis['RUN_NATIVE_LEAF_SEED12_ONCE.v1.py'].decode(),after_body=basis['RUN_NATIVE_LEAF_SEED12_ONCE.v1.py'].decode(),unchanged=True),
  request=dict(before=pin(basis['ORIGINAL_REQUEST.json']),after=pin(qraw),before_body=basis['ORIGINAL_REQUEST.json'].decode(),after_body=qraw.decode(),changes=changes,entire_type_sensitive_inverse_equal=True),
  unchanged_files={n:pin(basis[n])for n in copied if n!='CHECK_NATIVE_LEAF_SEED12.4068.v1.py'},limits=LIMITS,client16_unchanged=True,plan_and_reference_unchanged=True,
  actual_native_execution=False,actual_Torch_execution=False,old_baseline_failure_unchanged=True)
 iraw=enc(inverse);put(a.output/'COMPLETE_CONTROL_INVERSE.json',iraw)
 for r in checked+input_before+client_before+control_before:need(enc(binding(Path(r['path'])))==enc(r),'entire original final physical and content recheck')
 result=dict(schema='heptatorch.f64-leaf-seed4068.native-preparation.v1',status='PASS_COMPLETE_NEW_IMAGE_AND_ORIGINAL_F64_LEAF12_CONTROLS',
  request=dict(path=str(a.output/'REQUEST.json'),content=pin(qraw)),complete_inverse=dict(path=str(a.output/'COMPLETE_CONTROL_INVERSE.json'),content=pin(iraw)),
  source=SOURCE,profile=PROFILE,source_counts=COUNTS,imported_call_occurrences=IMPORTED_CALLS,actual_image=image,actual_binding=pin(brraw),actual_machine=pin(mraw),all_bound_inputs=len(checked),
  client16_manifest=cm,plan=pin(basis['PLAN_LEAF_SEED12.v1.json']),reference=pin(basis['FIXED_REFERENCE12_REPORT.json']),cases=12,stages=48,
  unchanged_full_functions=sorted(names),identity_only_worker='Four source identities only; all complete functions byte-identical.',
  files={n:pin(basis[n])for n in copied},native_executed=False,Torch_executed=False,source_VM_executed=False,
  CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,preparation_limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 need(result['CPU_seconds']<=10 and result['wall_seconds']<=15,'original preparation limits')
 put(a.output/'PREPARATION_REPORT.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
