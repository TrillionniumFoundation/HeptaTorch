#!/usr/bin/env python3
"""Derive an independent strict public reshape reader from the complete AD84 reader."""
from pathlib import Path
import argparse,ast,hashlib,json,os

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def block(text,name):
 node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return ast.get_source_segment(text,node)

SOURCE=r'''def whole_inverse(before,after,record):
 need(pin(before)==record['original']and pin(after)==record['derived'],'whole original and derived reader pins')
 x=before.decode()
 for e in record['changes']:
  need(x.count(e['before'])==e['count'],'complete forward reader edit');x=x.replace(e['before'],e['after'])
 need(x.encode()==after,'whole reader forward derivation')
 for e in reversed(record['changes']):
  need(x.count(e['after'])==e['count'],'complete reverse reader edit');x=x.replace(e['after'],e['before'])
 need(x.encode()==before,'whole original reader recovered')
def source():
 lock=json.loads((HERE/'source-lock.json').read_bytes())
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks')
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={'source-lock.json'}|{r['path']for r in lock['files']},'closed pure reader source')
 for r in lock['files']:
  p=HERE/r['path'];need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420,'complete pure source and mode')
 need(pin((HERE/'cases.json').read_bytes())==CASE_PIN,'unchanged complete36 population')
 need(pin((HERE/'reference-cases.json').read_bytes())==REFERENCE_CASE_PIN,'unchanged fixed positive24 population')
 cases=json.loads((HERE/'cases.json').read_bytes())['cases'];positive=json.loads((HERE/'reference-cases.json').read_bytes())['cases']
 need(len(cases)==36 and len(positive)==24 and equal(cases[:24],positive),'all fixed positive and original refusal cases')
 need(pin((HERE/'raw_replay.py').read_bytes())==dict(bytes=6424,sha256='3c84b1165f8bcdee2494cf5055a1b8020466588074de70a44356b66c9f315f4c'),'whole36 raw replay engine')
 need(pin((HERE/'reference_recover.py').read_bytes())==dict(bytes=6502,sha256='d158a8bc4d876ee616c8d9d96c6fcd04cbbd84d9cbd2984eee8dbc7450461547'),'whole complete fixed24 reference reader')
 for before,after,record in [('basis-ad84-compare.py','compare.py','comparison-whole-inverse.json'),('basis-raw_replay.py','raw_replay.py','raw-replay-inverse.json'),('basis-reference_recover.py','reference_recover.py','reference-reader-whole-inverse.json')]:
  whole_inverse((HERE/before).read_bytes(),(HERE/after).read_bytes(),json.loads((HERE/record).read_bytes()))
 return lock'''

FLATTEN=r'''def flatten(row):
 tensors={};order=[]
 need(isinstance(row['observations'],list),'complete observation array')
 for o in row['observations']:
  need(isinstance(o,dict)and set(o)=={'stage','role','tensor'},'complete observation record')
  need(isinstance(o['stage'],str)and isinstance(o['role'],str)and '/'not in o['stage']and '/'not in o['role'],'unambiguous observation label')
  name=o['stage']+'/'+o['role'];need(name not in tensors,'unique actual snapshot label');tensors[name]=o['tensor'];order.append(name)
 return tensors,order'''

COMPARE=r'''def compare(actual,reference,cases,image):
 need(actual['cases']==len(actual['rows'])==len(cases)==36,'all declared36 public rows')
 need(reference['cases']==len(reference['rows'])==24 and reference['status']=='OBSERVED_FIXED_TORCH_F64_RESHAPE113_PUBLIC24'and reference['snapshots']==160 and reference['successful_backward']==reference['saved_error_count']==0,'entire fixed24 ordinary reference')
 need(tuple(reference['original_tensor_fields'])==FIELDS,'original fourteen fields')
 need(reference['case_source']==REFERENCE_CASE_PIN,'actual fixed case source identity')
 diffs=[];case_results=[];snapshots=fields=actual_snapshots=logical_words=storage_words=0;atomic_fields=refusals=negative_snapshots=0
 def check(index,location,field,a,b):
  if not equal(a,b):diffs.append(dict(case=index,location=location,field=field,actual=a,expected=b,actual_present=a is not None))
 for i,(a,c)in enumerate(zip(actual['rows'],cases)):
  need(i==a['index']==c['index']and equal(a['case'],c),'whole fixed cases and exact row order')
  start=len(diffs);aa,order=flatten(a);expected_count=0
  check(i,'case','error',a.get('error'),None)
  if i<24:
   b=reference['rows'][i];need(b['index']==i and equal(b['case'],c),'exact fixed reference row and factory')
   need(b['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'and b['error']is None and b['warnings']==[],'actual successful fixed observation')
   need(b['backward']==[]and b['successful_backward']==b['saved_error_count']==0,'ordinary untracked reference scope')
   bb,expected_order=flatten(b);expected_count=len(bb);need(expected_count==b['snapshots']==b['snapshot_count']==c['expected_snapshot_count'],'all fixed per-case snapshots')
   actual_snapshots+=len(aa);snapshots+=expected_count
   check(i,'observations','order',order,expected_order)
   for name,t in bb.items():
    diffs.extend(tensor_diff(i,name,aa.get(name),t));fields+=len(FIELDS);logical_words+=len(t['logical_hex'])//(2*t['element_size']);storage_words+=len(t['storage_hex'])//(2*t['element_size'])
   for name in sorted(set(aa)-set(bb)):check(i,name,'unexpected_snapshot',aa[name],None)
   check(i,'case','status',a['status'],'PASS_COMPLETE_PUBLIC_RESHAPE_OBSERVATION')
   check(i,'case','snapshots',a['snapshots'],expected_count)
  else:
   need(c.get('negative')is True and c['expected_status']in(1,2,7,100),'frozen public refusal contract')
   check(i,'case','status',a['status'],'PASS_EXACT_PUBLIC_REFUSAL')
   check(i,'observations','order',order,[])
   rr=a.get('refusal');decoded=rr.get('decoded_refusal')if isinstance(rr,dict)else None
   check(i,'refusal','decoded_refusal',decoded,dict(status=c['expected_status'],rows=[]))
   check(i,'refusal','opcodes',rr.get('opcodes')if isinstance(rr,dict)else None,[96]if c['operation']=='legacy_query2'else[113])
   check(i,'refusal','unexpected_acceptance',a.get('unexpected_acceptance'),None)
   if c['dtype']==4:
    before=a.get('before_refusal');need(isinstance(before,dict)and set(before)==set(FIELDS),'complete original before-refusal14 observation')
    expected_count=1
    if c['operation']!='stale':
     diffs.extend(tensor_diff(i,'after_refusal',a.get('after_refusal'),before));atomic_fields+=len(FIELDS);expected_count+=1
    else:check(i,'refusal','unexpected_after_stale',a.get('after_refusal'),None)
   else:
    check(i,'refusal','unexpected_before_half',a.get('before_refusal'),None);check(i,'refusal','unexpected_after_half',a.get('after_refusal'),None)
   actual_snapshots+=int('before_refusal'in a)+int('after_refusal'in a)+len(aa)
   negative_snapshots+=expected_count;check(i,'case','snapshots',a['snapshots'],expected_count)
   if decoded==dict(status=c['expected_status'],rows=[]):refusals+=1
  for name in('public_audit_before_release','public_audit_after_release'):check(i,name,'result',a.get(name),dict(value=1,payload_hex=''))
  for j,cl in enumerate(a['cleanup']):check(i,'cleanup/'+str(j),'status',cl['status'],'RELEASED');check(i,'cleanup/'+str(j),'value',cl.get('value'),1)
  check(i,'cleanup','cleanup_audit_error',a.get('cleanup_audit_error'),None);check(i,'transport','terminal_error',a.get('terminal_error'),None)
  t=a['transport'];need(t and t['native']==image and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stdin_closed_normally']and t['only_public_protocol_used']and not t['process_memory_accessed'],'actual public-only image/PID/EOF identity')
  need(t['stderr']['bytes']==t['stdout_after_final_response']['bytes']==0,'whole clean child EOF streams')
  case_results.append(dict(index=i,name=c['name'],status='PASS'if len(diffs)==start else'FAIL',differences=len(diffs)-start,expected_snapshots=expected_count,actual_recorded_snapshots=a['snapshots'],scope='fixed_Torch14'if i<24 else'exact_public_refusal'))
 need(snapshots==160 and fields==2240 and negative_snapshots==19 and atomic_fields==126,'complete24 reference and12 refusal populations')
 check(-1,'population','reported_snapshots',actual['snapshots'],179)
 check(-1,'population','reported_counts',actual['counts'],dict(collections.Counter(r['status']for r in actual['rows'])))
 counts=collections.Counter(d['field']for d in diffs);missing=collections.Counter(d['field']for d in diffs if not d['actual_present'])
 return dict(status='PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12'if not diffs else'FAIL_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12',cases=36,positive_cases=24,refusal_cases=12,passed=sum(x['status']=='PASS'for x in case_results),failed=sum(x['status']=='FAIL'for x in case_results),fixed_reference_snapshots=160,expected_snapshots=179,actual_recorded_snapshots=actual_snapshots,actual_reported_snapshots=actual['snapshots'],fields=fields,negative_atomic_fields=atomic_fields,negative_snapshots=negative_snapshots,logical_words=logical_words,storage_words=storage_words,exact_refusals=refusals,field_differences=dict(counts),missing_fields=dict(missing),difference_count=len(diffs),differences=diffs,results=case_results,mathematical_or_metadata_tolerance=0,expected_cases_changed=False,reference_reexecuted=False,native_executed=False,Torch_executed=False,tracked_F64_reshape_qualified=False,original35_qualified=False,original_Owner_tables_qualified=False)'''

CONTROLS=r'''def negative_controls(actual,reference,cases,image):
 first=reference['rows'][0]['observations'][0]['tensor'];got=actual['rows'][0]['observations'][0]['tensor'];need(tensor_diff(0,'control',got,first)==[],'real exact control snapshot')
 controls=[]
 for name in FIELDS:
  changed=copy.deepcopy(got);x=changed[name]
  if isinstance(x,bool):changed[name]=not x
  elif isinstance(x,int):changed[name]=x+1
  elif isinstance(x,list):changed[name]=x+[0]
  elif isinstance(x,str):changed[name]=('01'if x[:2]!='01'else'02')+x[2:]
  else:raise ValueError('unhandled fixed field type')
  d=tensor_diff(0,'control',changed,first);need(len(d)==1 and d[0]['field']==name,'exact14 field mutation rejected');controls.append(dict(control='mutate_'+name,rejected=True))
 for label,mutate in [('drop_case',lambda x:x['rows'].pop()),('reorder_cases',lambda x:x['rows'].reverse()),('change_case',lambda x:x['rows'][0]['case'].update(target=[1])),('change_image',lambda x:x['rows'][0]['transport']['native'].update(bytes=image['bytes']+1))]:
  changed=copy.deepcopy(actual);mutate(changed)
  try:compare(changed,reference,cases,image)
  except ValueError:controls.append(dict(control=label,rejected=True))
  else:raise ValueError('invalid population/identity accepted '+label)
 for label,mutate in [('wrong_refusal',lambda x:x['rows'][28]['refusal']['decoded_refusal'].update(status=7)),('mutated_rejected_version',lambda x:x['rows'][28]['after_refusal'].update(version=x['rows'][28]['before_refusal']['version']+1)),('missing_positive_snapshot',lambda x:x['rows'][0]['observations'].pop())]:
  changed=copy.deepcopy(actual);mutate(changed);result=compare(changed,reference,cases,image)
  need(result['status']=='FAIL_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12'and result['difference_count']>0,'strict public reshape/refusal control rejected');controls.append(dict(control=label,rejected=True))
 need(len(controls)==21,'all strict comparison controls');return controls'''

MAIN=r'''def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','actual','reference-archive','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--report-bytes',type=int,required=True);p.add_argument('--report-sha256',required=True)
 p.add_argument('--image-bytes',type=int,required=True);p.add_argument('--image-sha256',required=True)
 a=p.parse_args();source();sys.addaudithook(audit);a.output.mkdir(parents=True,exist_ok=False)
 R=module(HERE/'reference_recover.py','reshape24_original_reference_reader')
 refproof=R.recover(a.reference_archive,a.output/'reference-originals')
 raw=(a.output/'reference-originals/actual-provenance/reshape113-report.json').read_bytes();need(pin(raw)==REFERENCE,'entire fixed actual reference')
 reference=json.loads(raw);araw=(a.actual/'report.json').read_bytes();wanted=dict(bytes=a.report_bytes,sha256=a.report_sha256);need(pin(araw)==wanted,'entire actual native diagnostic')
 actual=json.loads(araw);cases=json.loads((HERE/'cases.json').read_bytes())['cases'];image=dict(bytes=a.image_bytes,sha256=a.image_sha256)
 need(actual['status']=='COMPLETE_ORDINARY_PUBLIC_RESHAPE_OBSERVATION'and actual['native_executed']is True and actual['Torch_executed']is False,'actual native observation scope')
 admitted=actual['complete_image_admission'];need(equal(admitted,actual['complete_after_admission'])and admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['native']==image,'both complete actual image admissions')
 need(admitted['source']==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')and admitted['units']==31 and admitted['products_per_side']==66 and admitted['processes']==64 and admitted['original_global_patch_capacity']==32768,'actual3838 source and unchanged complete cold limits')
 P=module(HERE/'raw_replay.py','reshape36_whole_original_raw_replay');P.run(a.package,a.actual,a.output/'raw-replay',wanted)
 replay_raw=(a.output/'raw-replay/report.json').read_bytes();replay=json.loads(replay_raw)
 need(replay['status']=='PASS_COMPLETE_RAW_PUBLIC_RESHAPE36_REPLAY'and replay['cases']==36,'all original requests, responses and observations replayed')
 result=compare(actual,reference,cases,image);result.update(reference_admission=refproof,reference=REFERENCE,actual=wanted,image=image,raw_replay=pin(replay_raw),frames=replay['frames'],negative_controls=negative_controls(actual,reference,cases,image),forbidden_execution_events=EVENTS)
 need(not EVENTS,'no native/Torch/network execution in strict reader');need((a.actual/'report.json').read_bytes()==araw,'actual report unchanged');source()
 save(a.output/'report.json',result);print(json.dumps({k:result[k]for k in('status','cases','passed','failed','expected_snapshots','fields','negative_atomic_fields','difference_count','field_differences','frames','exact_refusals')},sort_keys=True))
 return int(result['status']!='PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12')'''

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--reference-reader',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 a.output.mkdir(parents=True,exist_ok=False)
 before=(a.basis/'compare.py').read_bytes();assert pin(before)==dict(bytes=13229,sha256='ea0bf8fd38de0e3bf44f90ebec15e527aa5e32dea3c43570ac3ab91c3a7bebf3');text=before.decode();changes=[]
 def edit(old,new):
  nonlocal text
  assert old!=new and text.count(old)==1;text=text.replace(old,new);changes.append(dict(before=old,after=new,count=1))
 edit('Compare all original84 public AD observations to the unchanged fixed Torch reference.','Compare all fixed24 public F64 reshape observations and12 preserved ordinary refusals.')
 edit("REFERENCE=dict(bytes=420259,sha256='60cc78e989732e61e7d668e23bdd5005185b7d54cc8f4d5b3a211cc32d1d585a')","REFERENCE=dict(bytes=171643,sha256='3d899fc986e4e2dcbaab3cb4276bcb47629dc9d0e1c2220397122c2035c116a5')")
 edit("CASE_PIN=dict(bytes=26784,sha256='6480672335a595ba0c5f97bf3666505fb987af74028cb34cdcc25c803feb63ea')","CASE_PIN=dict(bytes=16817,sha256='9491e7e09225d1cce04a186521fa0d40e0dec23662d0f7baaf1697bebaf5a1ca')\nREFERENCE_CASE_PIN=dict(bytes=13893,sha256='02cd3172034806aa79db8dc9b9645e43f9679dc497cf4968ff620b268b54379b')")
 for name,new in [('source',SOURCE),('flatten',FLATTEN),('compare',COMPARE),('negative_controls',CONTROLS),('main',MAIN)]:edit(block(text,name),new)
 after=text.encode();ast.parse(after);restored=text
 for e in reversed(changes):assert restored.count(e['after'])==e['count'];restored=restored.replace(e['after'],e['before'])
 assert restored.encode()==before
 preserved=['audit','need','pin','save','module','equal','tensor_diff']
 for name in preserved:assert block(before.decode(),name)==block(text,name)
 files={'basis-ad84-compare.py':before,'compare.py':after,'comparison-whole-inverse.json':encoded(dict(original=pin(before),derived=pin(after),changes=changes,whole_unchanged_functions=preserved,scope='source-only; actual36 native and strict qualification pending'))}
 for name in ['cases.json','reference-cases.json','raw_replay.py','basis-raw_replay.py','raw-replay-inverse.json']:files[name]=(a.native/name).read_bytes()
 for name in ['reference_recover.py','basis-reference_recover.py','reference-reader-whole-inverse.json']:files[name]=(a.reference_reader/name).read_bytes()
 for name,b in files.items():save(a.output/name,b)
 save(a.output/'source-lock.json',encoded(dict(schema='heptatorch.public-reshape36-strict-reader.source-lock.v1',files=[dict(path=n,**pin(b))for n,b in sorted(files.items())],original_fields=14,reference_cases=24,reference_snapshots=160,reference_fields=2240,public_refusal_cases=12,public_refusal_snapshots=19,atomic_refusal_fields=126,native_or_reference_executed=False)))
 print(json.dumps(dict(status='PASS_COMPLETE_STRICT_READER_DERIVATION',files=len(files)+1,whole_compare_edits=len(changes),whole_unchanged_functions=preserved,compare=pin(after),source_lock=pin((a.output/'source-lock.json').read_bytes()),scope='source-only'),sort_keys=True))
if __name__=='__main__':main()
