#!/usr/bin/env python3
"""Admit the whole original F64 package and exact declared F32-step changes."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary0644 source')
 b=p.read_bytes();t=p.lstat();need(len(b)==s.st_size and all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode','st_nlink')),'stable complete source');return b
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,d):
 need(pin(old)==d['original']and pin(new)==d['derived'],'whole source inverse pins');s=old.decode()
 for e in d['changes']:need(s.count(e['before'])==e['count'],'whole forward count');s=s.replace(e['before'],e['after'])
 need(s.encode()==new,'whole forward bytes')
 for e in reversed(d['changes']):need(s.count(e['after'])==e['count'],'whole reverse count');s=s.replace(e['after'],e['before'])
 need(s.encode()==old,'whole reverse bytes')
def intended(case):
 c=copy.deepcopy(case);c['name']=c['name'].replace('_large_step_3845639951','_f32_step_2pow24_and_2pow32');c['default_scalar_dtype']=0;c['expected_state_creation_dtypes']=[0,0,0]
 c['cycles'][2]['default_scalar_dtype']=0;c['cycles'][5]['default_scalar_dtype']=0;c['cycles'][2]['public_step_fills']=[dict(parameter=0,value=16777215)];c['cycles'][6]['public_step_fills']=[dict(parameter=0,value=4294967296)];c['expected_snapshot_count']+=2;return c
def check():
 ixraw=read(HERE/'source-index.json');ix=json.loads(ixraw);need(ix['schema']=='heptatorch.adam-f32-step-boundary.reference-source.v1','source schema')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(ix['files'])|{'source-index.json'} and len(ix['files'])+1==84,'complete84 source population')
 inputs={}
 for name,want in ix['files'].items():
  need(not Path(name).is_absolute()and '..'not in Path(name).parts and '\\'not in name,'relative source');b=read(HERE/name);need(pin(b)==want,'whole source '+name);inputs[name]=b
  if name.endswith('.py'):ast.parse(b,filename=name)
 B=module(HERE/'basis-reference/check_source.py','f32step_complete_large_step_parent');parent=B.check()
 need(parent['status']=='PASS_ADAM_LARGE_STEP_F64_REFERENCE_SOURCE_ONLY'and parent['files']==71 and parent['cases']==16 and parent['cycles']==128 and parent['planned_snapshots']==3136,'complete unchanged parent gate')
 old=json.loads(inputs['basis-reference/cases.json']);plan=json.loads(inputs['cases.json']);derivation=json.loads(inputs['case-derivation.json'])
 need(pin(inputs['basis-reference/cases.json'])==dict(bytes=56552,sha256='44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592'),'fixed original plan')
 changed={'schema','cases','expected_snapshot_count','step_dtypes','power_boundary','known_step_exponent_domain'}
 need(set(plan)==set(old)and {k:v for k,v in plan.items()if k not in changed}=={k:v for k,v in old.items()if k not in changed},'unchanged remaining plan fields')
 need(plan['schema']=='heptatorch.adam-f32-step-boundary.public16-plan.v1'and plan['expected_case_count']==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3168 and plan['step_dtypes']==[0],'complete16 count and F32 steps')
 need(derivation['original']==pin(inputs['basis-reference/cases.json'])and derivation['derived']==pin(inputs['cases.json'])and derivation['source_case_indices']==list(range(16))and len(derivation['rows'])==16,'complete paired plan derivation')
 count=0;controls=[]
 for i,(p,c,r)in enumerate(zip(old['cases'],plan['cases'],derivation['rows'],strict=True)):
  need(r==dict(index=i,original=p,derived=c)and c==intended(p),'exact whole case derivation');count+=c['expected_snapshot_count']
  need(len(c['cycles'])==8 and all(x['dtype']==4 for x in c['parameters']),'original cycles and F64 parameters')
  for ci,value in ((2,16777215),(6,4294967296)):
   need(c['cycles'][ci]['public_step_fills']==[dict(parameter=0,value=value)]and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,'exact F32 public fill')
  for label in('gradient','fill','creation','snapshot'):
   bad=copy.deepcopy(c)
   if label=='gradient':bad['cycles'][1]['gradients'][0][0]+=0.125
   elif label=='fill':bad['cycles'][6]['public_step_fills'][0]['value']+=1
   elif label=='creation':bad['expected_state_creation_dtypes'][0]=4
   else:bad['expected_snapshot_count']-=1
   need(bad!=intended(p),'changed case must be rejected');controls.append(dict(case=i,control=label))
 need(count==3168,'whole snapshot count')
 driver=json.loads(inputs['driver-inverse.json']);inverse(inputs['basis-reference/driver.py'],inputs['driver.py'],driver)
 intended_driver=[("0<=value<2**32 and float(value)==value,","0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,",1),("exact representable public F64 step input","exact representable public F32 step input",1),("step.dtype==torch.float64 and step.device.type=='cpu'","step.dtype==torch.float32 and step.device.type=='cpu'",1),("public fill preserves the held scalar F64 state object","public fill preserves the held scalar F32 state object",1),("struct.pack('<d',float(value)).hex()","struct.pack('<f',float(value)).hex()",1)]
 need(driver['changes']==[dict(before=a,after=b,count=n)for a,b,n in intended_driver],'only input dtype/domain and dtype-correct exact bytes change')
 for name in('collect.py','run.py'):
  d=json.loads(inputs[name[:-3]+'-inverse.json']);before=inputs['basis-reference/'+name];inverse(before,inputs[name],d);s=before.decode();want=[]
  for a,b in [('adam-large-step-f64','adam-f32-step-boundary'),('adam_large_step_f64','adam_f32_step_boundary'),('ADAM_LARGE_STEP_F64','ADAM_F32_STEP_BOUNDARY')]:
   n=s.count(a);need(n>0,'controller namespace');want.append(dict(before=a,after=b,count=n));s=s.replace(a,b)
  a='specs["expected_snapshot_count"]==3136'if name=='collect.py'else'plan["expected_snapshot_count"]==3136';b=a.replace('3136','3168');want.append(dict(before=a,after=b,count=1));need(d['changes']==want,'only controller namespace and census changed')
 contract=json.loads(inputs['contract.json']);oldcontract=json.loads(inputs['basis-reference/contract.json']);fields={'schema','case_source','planned_snapshots','step_dtypes','power_boundary','known_step_exponent_domain','original_large_step_reference','original_large_step_reference_resampled'}
 need(set(contract)==set(oldcontract)|{'original_large_step_reference','original_large_step_reference_resampled'}and {k:v for k,v in contract.items()if k not in fields}=={k:v for k,v in oldcontract.items()if k not in fields},'all existing custody/lock/budget contract fields retained')
 need(contract['case_source']==pin(inputs['cases.json'])and contract['planned_snapshots']==3168 and contract['step_dtypes']==[0]and contract['power_boundary']==plan['power_boundary']and contract['known_step_exponent_domain']==plan['known_step_exponent_domain'],'new exact contract')
 need(inputs['environment-identity.json']==inputs['basis-reference/environment-identity.json']and contract['original_child_timeout_seconds']==1200 and contract['reference_outer_timeout_seconds']==3600 and contract['original_eleven_predicates_unchanged']and contract['current_complete_custody_before_and_after_required']and contract['existing_original_lock_held_across_observation'],'all original provenance and resource gates')
 for n,b in inputs.items():need(read(HERE/n)==b,'complete input reread')
 need(read(HERE/'source-index.json')==ixraw,'complete manifest reread')
 return dict(status='PASS_ADAM_F32_STEP_BOUNDARY_REFERENCE_SOURCE_ONLY',files=84,cases=16,cycles=128,planned_snapshots=3168,source_manifest=pin(ixraw),case_source=pin(inputs['cases.json']),original_reference_source_gate=parent,complete_driver_inverse=True,complete_controller_inverses=True,case_negative_controls=controls,original_reference_fields=14,step_dtypes=[0],parameter_dtype=4,all_inputs_unchanged=True,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only gate');p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check()
 with a.output.open('x')as f:f.write(json.dumps(r,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:r[k]for k in('status','files','cases','cycles','planned_snapshots')},sort_keys=True))
if __name__=='__main__':main()
