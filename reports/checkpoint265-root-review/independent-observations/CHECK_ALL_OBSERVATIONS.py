#!/usr/bin/env python3
"""Independently compare every original sum observation using exact Python types."""
import argparse,hashlib,json,stat,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def read(row):
 p=Path(row['path']);before=physical(p);assert p.is_absolute()and stat.S_ISREG(p.lstat().st_mode)and not any(q.is_symlink()for q in(p,*p.parents));b=p.read_bytes();assert pin(b)==row['content']and physical(p)==before
 return json.loads(b),dict(path=str(p),content=pin(b),physical_decimal_strings=before)
def equal(a,b,path='$'):
 assert type(a)is type(b),(path,'type')
 if isinstance(a,dict):
  assert a.keys()==b.keys(),(path,'keys')
  for k in a:equal(a[k],b[k],path+'.'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),(path,'length')
  for i,(x,y)in enumerate(zip(a,b)):equal(x,y,path+'['+str(i)+']')
 else:assert a==b,(path,'value')
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--input',type=Path,required=True);ap.add_argument('--sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
raw=a.input.read_bytes();assert pin(raw)['sha256']==a.sha256;q=json.loads(raw);start=time.monotonic();result=dict(schema='heptatorch.root.sum48-whole-observation-review.v1',status='PASS_COMPLETE_ALL48_ORIGINAL_OBSERVATIONS',input=pin(raw),cohorts=[],whole_original_files=[],native_Torch_VM_or_compiler_executed=False,whole_PyTorch_qualification=False)
for c in q['cohorts']:
 n,nb=read(c['native']);r,rb=read(c['reference']);t,tb=read(c['terminal']);result['whole_original_files'].extend([nb,rb,tb])
 assert n['status']=='PASS_COMPLETE_NATIVE_SUM_COHORT'and r['status']=='PASS_COMPLETE_FIXED_TORCH_SUM_COHORT'
 assert t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['cleanup_complete']and t['protocol_pass']
 assert n['completed_cases']==n['passed_cases']==r['completed_cases']==r['passed_cases']==c['cases']==len(n['cases'])==len(r['cases'])
 assert n['completed_stages']==r['completed_stages']==c['stages']and n['frames']==c['frames']and n['actual_public53']==c['public53']and n['differences']==0
 assert n['observed_original_resource_bounds']is True and n['limits']==r['limits']and n['limits']['CPU_seconds']==90 and n['limits']['alarm_seconds']==120 and n['limits']['outer_seconds']==150 and n['limits']['AS_bytes']==2147483648
 assert n['image_binding']['image']['content']['sha256']=='fda702d2f0fa6e68d5788dc6151cae7f0e75769935ae7e8b57360c237a464fb7'
 cases=[]
 for x,y in zip(n['cases'],r['cases']):
  assert x['case']==y['case']and x['finish_ok']and y['finish_ok'];equal(x['spec'],y['spec']);equal(x['stages'],y['stages']);assert len(x['stages'])==3
  assert all(z['differences']==[]for z in x['comparisons'])and len(x['comparisons'])==3
  cases.append(dict(case=x['case'],whole_spec=pin(enc(x['spec'])),whole_three_observations=pin(enc(x['stages'])),complete_type_and_value_equality=True))
 result['cohorts'].append(dict(name=c['name'],execution=c['execution'],cases=c['cases'],stages=c['stages'],frames=c['frames'],public53=c['public53'],differences=0,original_terminal_and_resource_gate_pass=True,complete_case_comparisons=cases))
for row in result['whole_original_files']:
 p=Path(row['path']);assert pin(p.read_bytes())==row['content']and physical(p)==row['physical_decimal_strings']
assert a.input.read_bytes()==raw
result['totals']={k:sum(c[k]for c in result['cohorts'])for k in('cases','stages','frames','public53','differences')};result['wall_seconds']=time.monotonic()-start
a.output.parent.mkdir(parents=True,exist_ok=True)
with a.output.open('xb')as f:f.write(enc(result))
assert a.output.read_bytes()==enc(result)
print(json.dumps(dict(status=result['status'],totals=result['totals'],report=pin(a.output.read_bytes()))))
