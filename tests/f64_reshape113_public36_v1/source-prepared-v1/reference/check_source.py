#!/usr/bin/env python3
"""Check a new reshape reference while preserving every original11/custody gate."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,math,stat,sys
HERE=Path(__file__).resolve().parent
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
CASE_PIN=dict(bytes=13893,sha256='02cd3172034806aa79db8dc9b9645e43f9679dc497cf4968ff620b268b54379b')
ENV_PIN=dict(bytes=1837,sha256='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'single-link regular0644 source')
 b=p.read_bytes();t=p.lstat();need(all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))and len(b)==s.st_size,'whole stable source');return b
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,d):
 need(pin(old)==d['original']and pin(new)==d['derived'],'whole source inverse pins');s=old.decode()
 for e in d['changes']:need(s.count(e['before'])==e['count']and e['count']>0,'unique full forward edit');s=s.replace(e['before'],e['after'])
 need(s.encode()==new,'entire forward equality')
 for e in reversed(d['changes']):need(s.count(e['after'])==e['count'],'unique full reverse edit');s=s.replace(e['after'],e['before'])
 need(s.encode()==old,'entire original recovered')
def between(s,a,b):
 need(s.count(a)==s.count(b)==1,'one complete protected block');return s[s.index(a):s.index(b)]
def normalized(s):
 return s.replace('PASS_LEAF_VIEW_AD_REFERENCE_SOURCE_ONLY','PASS_F64_RESHAPE113_REFERENCE_SOURCE_ONLY').replace('leaf-view-ad-report.json','reshape113-report.json').replace('heptatorch.leaf-view-ad-public16.fixed-custody.v1','heptatorch.f64-reshape113-public24.fixed-custody.v1')
def validate_plan(plan,cases,case_pin):
 need(case_pin==CASE_PIN and plan['case_source']==CASE_PIN and len(cases)==plan['expected_case_count']==24,'entire new24 fixed cases')
 need(plan['schema']=='heptatorch.f64.reshape113.reference-plan.v1'and plan['original_tensor_fields']==FIELDS and plan['expected_snapshot_count']==160 and plan['expected_backward_success']==plan['expected_saved_errors']==0,'all14 fields and exact new observation population')
 rows=[]
 for i,c in enumerate(cases):
  need(c['index']==i and c['dtype']==4 and len(c['base_shape'])<=4 and math.prod(c['base_shape'])==len(c['storage_words'])and len(c['target'])<=4,'valid initialized public F64 base')
  need(all(type(w)is str and len(w)==16 and 0<=int(w,16)<(1<<64)for w in c['storage_words']),'complete literal raw words')
  need(all(x>=-1 for x in c['target'])and c['target'].count(-1)<=1,'declared ordinary reshape dimensions')
  need(len(c['operations'])<=2 and c['expected_snapshot_count']==6+(2 if len(c['operations'])>1 else 0)+(2 if c['release_base_before_observation']else 0)+(6 if c['mutate']else 0),'every declared snapshot event')
  for op in c['operations']:
   need(op['kind']in('transpose','as_strided'),'only ordinary public layout operations')
   if op['kind']=='as_strided':need(len(op['shape'])==len(op['strides'])<=4 and all(x>=0 for x in op['shape']+op['strides'])and op['offset']>=0,'ordinary nonnegative bounded geometry')
  rows.append(dict(index=i,expected_snapshots=c['expected_snapshot_count'],successful_backward=0,expected_saved_errors=0))
 need(plan['rows']==rows and sum(r['expected_snapshots']for r in rows)==160 and plan['ordinary_public_mutations']==4 and sum(c['mutate']for c in cases)==2,'all rows and four real public mutation events')
 need(plan['comparison']=='exact_all14_fields_and_complete_initialized_storage_bytes_no_nan_normalization'and plan['original84_reference_not_resampled']is True,'raw exact semantics and independent reference')
def rejected(name,call):
 try:call()
 except (ValueError,KeyError,AssertionError):return dict(name=name,rejected=True)
 raise ValueError('accepted damaged source control '+name)
def check():
 ixraw=read(HERE/'source-index.json');ix=json.loads(ixraw);need(ix['schema']=='heptatorch.f64.reshape113.reference-source.v1','exact closed source schema')
 need(not any(p.is_symlink()for p in HERE.rglob('*'))and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(ix['files'])|{'source-index.json'},'entire closed source tree')
 files={}
 for name,want in ix['files'].items():
  need(not Path(name).is_absolute()and '..'not in Path(name).parts and '\\'not in name,'safe source-relative path');b=read(HERE/name);need(pin(b)==want,'whole frozen input '+name);files[name]=b
  if name.endswith('.py'):ast.parse(b,filename=name)
 old=module(HERE/'basis-reference/check_source.py','fixed_complete_original84_source_gate');basis=old.check();need(basis['status']=='PASS_LEAF_VIEW_AD_REFERENCE_SOURCE_ONLY'and basis['original11_and_custody_blocks_unchanged']and basis['whole_controller_inverses']and len(basis['negative_controls'])==9,'complete unchanged original19 source gate and nine controls')
 for n in('run','collect'):inverse(files['basis-reference/'+n+'.py'],files[n+'.py'],json.loads(files[n+'-inverse.json']))
 a=normalized(files['basis-reference/run.py'].decode());b=files['run.py'].decode()
 need(between(a,'def main():','        cases_raw=T.read(HERE/"cases.json");')==between(b,'def main():','        cases_raw=T.read(HERE/"cases.json");'),'entire fixed environment/parser/lock/custody/process/streams/eleven predicate block retained')
 need(between(a,'        T.unchanged(provenance["inputs"]);','        result.update(')==between(b,'        T.unchanged(provenance["inputs"]);','        result.update('),'entire actual physical reread block retained')
 a=files['basis-reference/collect.py'].decode();b=files['collect.py'].decode()
 need(between(a,'def main():','    raw=T.read(HERE/"cases.json");')==between(b,'def main():','    raw=T.read(HERE/"cases.json");'),'entire original11 actual execution and physical source reads retained')
 need(between(a,'        report["observer"]','        report.update(')==between(b,'        report["observer"]','        report.update('),'entire original RNG/PID/argv/audit/CPU/reread block retained')
 need(a[:a.index('def main():')].replace('Run the unchanged eleven predicates, then complete CPU ordinary leaf-view autograd observations.','Run the unchanged eleven predicates, then complete new CPU F64 reshape observations.')==b[:b.index('def main():')],'entire worker process prevention audit retained')
 d=json.loads(files['snapshot-inverse.json']);a=files['basis-reference/driver.py'].decode();b=files['driver.py'].decode();oldshot=between(a,'    def snapshot(t):\n','    row=dict(');newshot=between(b,'    def snapshot(t):\n','    row=dict(')
 inverse(oldshot.encode(),newshot.encode(),d);need(len(d['changes'])==1 and d['changes'][0]['before'].startswith('        need(t.dtype in ')and d['changes'][0]['after'].startswith('        need(t.dtype==torch.float64 '),'only declared nonfinite raw-copy domain extends original snapshot guard; complete14 body remains')
 plan=json.loads(files['reference-plan.json']);cases=json.loads(files['cases.json'])['cases'];validate_plan(plan,cases,pin(files['cases.json']))
 contract=json.loads(files['contract.json']);oldcontract=json.loads(files['basis-reference/contract.json']);keys=('current_complete_custody_before_and_after_required','environment','environment_actual_complete_originals_commit','environment_complete_read_after_admission_commit','environment_root','existing_original_lock_held_across_observation','fixed_build_commit','fixed_torch_version','official_members','original_child_timeout_seconds','original_eleven_predicates_unchanged','private_files','reference_outer_timeout_seconds')
 need(all(contract[k]==oldcontract[k]for k in keys)and contract['original_child_timeout_seconds']==1200 and contract['reference_outer_timeout_seconds']==3600,'all original resource and fixed provenance gates')
 need(pin(files['environment-identity.json'])==contract['environment']==ENV_PIN and contract['original_case_source']==CASE_PIN and contract['plan']==pin(files['reference-plan.json'])and contract['original_tensor_fields']==FIELDS,'entire fixed environment and new case/plan contract')
 need(contract['comparison']==dict(policy='exact_all14_fields_and_all_F64_raw_words',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True,nan_payload_exact=True,complete_storage_exact=True),'no numeric or storage normalization')
 controls=[]
 for label in('case-count','field-population','snapshot-count','backward-count','saved-count','row-order','row-snapshot','mutation-count','comparison-policy'):
  bad=copy.deepcopy(plan)
  if label=='case-count':bad['expected_case_count']-=1
  elif label=='field-population':bad['original_tensor_fields'].pop()
  elif label=='snapshot-count':bad['expected_snapshot_count']-=1
  elif label=='backward-count':bad['expected_backward_success']=1
  elif label=='saved-count':bad['expected_saved_errors']=1
  elif label=='row-order':bad['rows'].reverse()
  elif label=='row-snapshot':bad['rows'][0]['expected_snapshots']-=1
  elif label=='mutation-count':bad['ordinary_public_mutations']-=1
  else:bad['comparison']='ignore_nan_bits'
  controls.append(rejected(label,lambda:validate_plan(bad,cases,CASE_PIN)))
 controls.append(rejected('fixed-whole-case-pin',lambda:validate_plan(plan,cases,dict(bytes=CASE_PIN['bytes']+1,sha256=CASE_PIN['sha256']))))
 controls.append(rejected('original1200-budget',lambda:inverse(files['basis-reference/run.py'],files['run.py'].replace(b'"timeout_seconds":1200',b'"timeout_seconds":1199'),json.loads(files['run-inverse.json']))))
 for name,b in files.items():need(read(HERE/name)==b,'entire physical source reread')
 need(read(HERE/'source-index.json')==ixraw,'entire source index reread')
 return dict(status='PASS_F64_RESHAPE113_REFERENCE_SOURCE_ONLY',files=len(files)+1,cases=24,planned_snapshots=160,fields=14,source_manifest=pin(ixraw),case_source=CASE_PIN,complete_original_source_gate=basis,whole_controller_inverses=True,whole_snapshot_single_declared_domain_extension=True,original11_and_custody_blocks_unchanged=True,original_child_timeout_seconds=1200,original_outer_timeout_seconds=3600,negative_controls=controls,Torch_executed=False,native_executed=False,numerically_qualified=False,original84_resampled=False,tracked_F64_reshape_qualified=False,original35_qualified=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only process');p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=check()
 with a.output.open('x')as f:f.write(json.dumps(r,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:r[k]for k in('status','files','cases','planned_snapshots','fields','Torch_executed','native_executed')},sort_keys=True))
if __name__=='__main__':main()
