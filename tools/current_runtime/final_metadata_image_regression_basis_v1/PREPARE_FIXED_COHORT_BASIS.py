#!/usr/bin/env python3
"""Fix unchanged Adagrad20 and lowp SGD20 inputs; no candidate image or execution."""
import argparse,ast,hashlib,json,os,resource,signal,stat,time,types
from pathlib import Path
MANIFEST=(13450,'cad4569223cfc26103d60ec310820d9535937c05d428cc692b632191977947a3')
GATE="    need(record.get('complete_machine64_actual_admission') is True and\n         record.get('machine64_source_and_image_bound') is True,\n         'complete actual MACHINE64 bound to this new source and image')\n"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'ordinary complete input');return[str(v)for v in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new output')
 need(p.read_bytes()==b,'output readback')
def definitions(s):return{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 t,c=time.monotonic(),time.process_time();need(not a.output.exists(),'new prepared identity')
 mp=Path(__file__).with_name('INPUT_MANIFEST.json');mr=mp.read_bytes();need((len(mr),pin(mr)['sha256'])==MANIFEST,'whole frozen manifest')
 manifest=json.loads(mr);raw={};inputs=[]
 for row in manifest['files']:
  p=Path(row['path']);v=version(p);b=p.read_bytes();need(version(p)==v and pin(b)==row['content'],'whole stable fixed input')
  raw[row['role']]=b;inputs.append(dict(path=str(p),content=pin(b),physical_decimal_strings=v))
  if p.suffix=='.py':ast.parse(b);compile(b,str(p),'exec')
 client=json.loads(raw['client/CLIENT14_MANIFEST.json']);need(len(client)==14,'all fourteen client files')
 for name,want in client.items():need(set(want)=={'bytes','sha256'}and{k:pin(raw['client/heptatorch/'+name])[k]for k in want}==want,'each whole client manifest member')
 current=raw['client/heptatorch/optim.py'].decode();duplicate=raw['client-history/optim.e203.py'].decode();old=raw['client-history/optim.c0a.py'].decode()
 current_defs,duplicate_defs,old_defs=map(definitions,(current,duplicate,old))
 need(current_defs['SGD']==duplicate_defs['SGD'],'whole verified duplicate-SGD class')
 shared=[n for n in duplicate_defs if n not in('SGD','Adam','AdamW')]
 need(all(current_defs[n]==duplicate_defs[n]==old_defs[n]for n in shared),'all five original shared helpers')
 imports=lambda s:[ast.dump(n,include_attributes=False)for n in ast.parse(s).body if isinstance(n,(ast.Import,ast.ImportFrom))]
 need(imports(current)==imports(duplicate)==imports(old),'complete common import AST')
 for name,want in client.items():
  if name!='optim.py':
   p=Path(next(x['path']for x in manifest['files']if x['role']=='client-history/optim.c0a.py')).with_name(name)
   v=version(p);b=p.read_bytes();need(version(p)==v and{k:pin(b)[k]for k in want}==want,'all thirteen unchanged original SGD files')
   inputs.append(dict(path=str(p),content=pin(b),physical_decimal_strings=v))
 plan=json.loads(raw['adagrad/PLAN.json']);ref=json.loads(raw['adagrad/FIXED_REFERENCE_REPORT.json']);rt=json.loads(raw['adagrad/FIXED_REFERENCE_TERMINAL.json'])
 need(len(plan['cases'])==20 and plan['expected_stages']==180 and ref['status']=='PASS_COMPLETE_FIXED_TORCH_ADAGRAD20_180_OBSERVATIONS'and ref['observed_stages']==180 and ref['completed_cases']==20,'all fixed Adagrad observations')
 need(rt['exit_code']==0 and rt['stdout_EOF']is True and rt['stderr_EOF']is True,'actual old reference terminal')
 before=raw['sgd/WORKER.parent.py'].decode();after=before;edits=[]
 def edit(x,y):
  nonlocal after
  need(x!=y and after.count(x)==1,'unique original control segment');after=after.replace(x,y,1);edits.append(dict(before=x,after=y))
 nodes={n.targets[0].id:n for n in ast.parse(before).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
 optim=pin(current.encode());old_client_pins=ast.literal_eval(nodes['CLIENT_PINS'].value)
 need(set(old_client_pins)==set(client),'whole original worker client names')
 for name,w in old_client_pins.items():
  if name!='optim.py':need(w==[client[name]['bytes'],client[name]['sha256']],'unchanged worker nonoptim pins')
 replacement=dict(old_client_pins);replacement['optim.py']=[optim['bytes'],optim['sha256']]
 edit(ast.get_source_segment(before,nodes['OPTIM']),'OPTIM = '+repr((optim['bytes'],optim['sha256'])))
 edit(ast.get_source_segment(before,nodes['CLIENT_PINS']),'CLIENT_PINS = '+json.dumps(replacement,sort_keys=True,indent=4))
 marker="    return record, (image['content']['bytes'], image['content']['sha256'])"
 edit(marker,GATE+marker)
 reverse=after
 for e in reversed(edits):need(reverse.count(e['after'])==1,'unique full inverse');reverse=reverse.replace(e['after'],e['before'],1)
 need(reverse==before,'whole worker reverse');compile(after,'CHECK_NATIVE_SGD20.prepared.v1.py','exec')
 bd,ad=definitions(before),definitions(after);need(bd.keys()==ad.keys(),'complete function population')
 need(all(bd[n]==ad[n]for n in bd if n!='validate_image_binding'),'all numeric/scenario/wire/lifetime/cleanup functions byte equal')
 need(ad['validate_image_binding'].replace(GATE,'',1)==bd['validate_image_binding'],'only additive actual machine gate')
 module=types.ModuleType('_fixed_sgd_reference_reader');module.__file__='prepared-only'
 exec(compile(before,'frozen-original-sgd-worker','exec'),module.__dict__)
 module.check_reference(json.loads(raw['sgd/CASES.json']),json.loads(raw['sgd/FIXED_REFERENCE_REPORT.json']))
 a.output.mkdir(parents=True)
 for role,b in raw.items():put(a.output/'basis'/role,b)
 put(a.output/'controls/CHECK_NATIVE_SGD20.prepared.v1.py',after.encode())
 put(a.output/'controls/RUN_NATIVE_SGD20_ONCE.v3.py',raw['common/PROC_EXIT_PIPE_SUPERVISOR.v3.py'])
 relation=dict(schema='heptatorch.final-metadata.cohort-basis-relations.v1',worker_before=pin(before.encode()),worker_after=pin(after.encode()),worker_before_text=before,worker_after_text=after,edits=edits,whole_worker_inverse=True,whole_unchanged_functions=[n for n in bd if bd[n]==ad[n]],full_root0b78_optim=current,full_prior_duplicate_optim=duplicate,full_old_c0a_optim=old,whole_SGD_equal_verified_e203=True,whole_shared_helpers_equal=shared,complete_import_AST_equal=True,complete_Adagrad_worker_and_scenarios_unchanged=True,supervisor_v3_full_bytes_unchanged=True,new_image_identity=None)
 put(a.output/'COMPLETE_SOURCE_RELATIONS.json',enc(relation))
 for row in inputs:
  p=Path(row['path']);need(version(p)==row['physical_decimal_strings']and pin(p.read_bytes())==row['content'],'all final full input reads')
 report=dict(schema='heptatorch.final-metadata.fixed-cohort-basis.v1',status='PASS_FIXED_INPUTS_AND_CONTROLS_ONLY_AWAITING_NEW_IMAGE',manifest=pin(mr),controller=pin(Path(__file__).read_bytes()),inputs=inputs,worker=pin(after.encode()),source_relations=pin(enc(relation)),Adagrad_cases=20,Adagrad_stages=180,SGD_cases=20,SGD_states=140,native_started=False,Torch_started=False,HIA_VM_started=False,new_source_image=None,application_request_created=False,old_cohorts_or_unknown_jobs_repeated=False,application_limits=manifest['limits'],CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,preparation_limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'fixed preparation bounds');put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in('status','worker','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
