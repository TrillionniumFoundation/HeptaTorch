#!/usr/bin/env python3
"""Static exact inverse and original cohort preparation; no native/reference execution."""
import ast,hashlib,json,os,resource,signal,time,traceback
from pathlib import Path
D=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/native-view12-2817-preparation-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.process_time();wall=time.monotonic();report=dict(status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,original_940_execution_replayed=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19));seen=[]
 def read(p,want=None):
  p=Path(p);need(p.is_file()and not p.is_symlink(),'explicit regular original input');b=p.read_bytes();got=pin(b)
  if want is not None:need(got==want,'whole fixed original input')
  seen.append(dict(path=str(p),content=got));return b
 try:
  relation_raw=read(D/'COMPLETE_CONTROL_TEMPLATE_INVERSE.json');relation=json.loads(relation_raw)
  need(pin(relation_raw)['sha256']=='cc312576b2b2a08e5f1c4afcd47dfbf1cda2d19ed136a3a02724e07cf71ddc3d','exact full frozen relation')
  for key,name,n in [('binder','PREPARE_NATIVE_FINAL_IDENTITY_ONLY.py',3),('worker','CHECK_NATIVE_NONLEAF_SEED12.expected.v1.py',4)]:
   r=relation[key];need(len(r['edits'])==n,'exact finite identity edits');s=r['before_raw']
   for e in r['edits']:need(s.count(e['before'])==1,'one original hunk');s=s.replace(e['before'],e['after'])
   need(s==r['after_raw'],'complete forward relation');back=s
   for e in reversed(r['edits']):need(back.count(e['after'])==1,'one reverse hunk');back=back.replace(e['after'],e['before'])
   need(back==r['before_raw'],'complete inverse');need(read(D/name)==s.encode(),'exact actual new control bytes');ast.parse(s)
  qraw=read('/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/native-view12-940-v1/REQUEST.json')
  need(pin(qraw)['sha256']=='5663d865b2abcf31257c131bd0921b086941bf572b58261255ce7e98c5fba764','exact parent request')
  q=json.loads(qraw);old=read(q['worker']['path'],q['worker']['content']).decode()
  need(old==relation['worker']['before_raw'],'complete actual parent worker')
  old_tree=ast.parse(old);new_tree=ast.parse(relation['worker']['after_raw'])
  names={'SOURCE','PROFILE','COUNTS','IMPORTED_CALLS'}
  def remove_identities(t):
   removed=[]
   for x in list(t.body):
    if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id in names:
     removed.append(x.targets[0].id);t.body.remove(x)
   need(set(removed)==names and len(removed)==4,'only four exact source assignments');return ast.dump(t,include_attributes=False)
  need(remove_identities(old_tree)==remove_identities(new_tree),'whole AST unchanged beyond four source identities')
  old_lines=old.splitlines(keepends=True);new_lines=relation['worker']['after_raw'].splitlines(keepends=True)
  defs=[]
  for a,b in zip(ast.parse(old).body,ast.parse(relation['worker']['after_raw']).body):
   if isinstance(a,(ast.FunctionDef,ast.ClassDef)):
    need(type(a)is type(b)and a.name==b.name,'whole ordered definitions')
    before=''.join(old_lines[a.lineno-1:a.end_lineno]);after=''.join(new_lines[b.lineno-1:b.end_lineno])
    need(before==after,'every whole function/class source preserved');defs.append(dict(name=a.name,content=pin(before.encode())))
  for key in ('plan','reference','client_manifest'):read(q[key]['path'],q[key]['content'])
  need(q['cohort']==dict(cases=12,stages=48),'original finite cohort')
  need(q['limits']==dict(AS_bytes=2147483648,CPU_seconds=90,aggregate_cgroup_enforced=False,alarm_seconds=120,nice=19,outer_seconds=150),'original application limits')
  manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());need(len(manifest)==16,'complete fixed client16')
  for name,want in manifest.items():read(Path(q['client'])/'heptatorch'/name,want)
  for r in seen:need(pin(Path(r['path']).read_bytes())==r['content'],'all complete preparation inputs unchanged')
  cpu=time.process_time()-start;elapsed=time.monotonic()-wall;need(cpu<=10 and elapsed<=15,'original preparation budget')
  report.update(status='PASS_STATIC_2817_IDENTITY_ONLY_PREPARATION',whole_definitions_unchanged=defs,complete_forward_and_inverse_equal=True,original_cases=12,original_stages=48,all_original_numeric_and_wire_observer_code_unchanged=True,actual_image_binding_pending=True,inputs=seen)
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  report.update(CPU_seconds=time.process_time()-start,wall_seconds=time.monotonic()-wall);b=enc(report);p=D/'STATIC_PREPARATION_REPORT.json'
  with p.open('xb')as f:need(f.write(b)==len(b),'complete report');f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,'whole report readback');print(json.dumps({k:report.get(k)for k in('status','CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_STATIC_2817_IDENTITY_ONLY_PREPARATION'else 1
if __name__=='__main__':raise SystemExit(main())
