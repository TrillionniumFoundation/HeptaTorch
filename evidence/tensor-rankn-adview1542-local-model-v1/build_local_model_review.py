#!/usr/bin/env python3
"""Read existing local model results and build a lossless, self-contained review.
No candidate function, test, compiler, Torch, or remote process is executed.
"""
from pathlib import Path
import ast,base64,hashlib,json,re,zlib
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,expected=None):
 p=Path(path);a=p.lstat();b=p.read_bytes();c=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns,c.st_mode),'stable local artifact '+str(p))
 if expected:
  for k,v in pin(b).items():need(v==expected[k],'whole artifact pin '+str(p)+' '+k)
 return b
def emit(path,b):
 with path.open('xb')as f:f.write(b)
 need(read(path)==b,'create-only exact output')
def inflate(row):
 comp=base64.b64decode(row['base64'],validate=True)
 need(len(comp)==row['compressed_bytes'] and hashlib.sha256(comp).hexdigest()==row['compressed_sha256'],'complete rollback compressed pin')
 d=zlib.decompressobj();raw=d.decompress(comp)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,'single complete rollback stream')
 need(pin(raw)=={k:row[k]for k in pin(raw)},'rollback original whole pin')
 return raw
def main():
 metadata_raw=read(ROOT/'local-model-review-metadata.json')
 metadata=json.loads(metadata_raw)
 files={}
 for row in metadata['files']:
  raw=read(ROOT/row['path'],row)
  files[row['path']]={'role':row['role'],**pin(raw),'text':raw.decode()}
 for name,key in [('candidate1542.hepta','candidate'),('parent1524.hepta','parent'),('observations-original48.jsonl','original48')]:
  raw=read(ROOT/name,metadata['bindings'][key])
  if key=='candidate':candidate=raw
  elif key=='parent':parent=raw
  else:observations=raw
 need(len(re.findall(rb'^fn ',candidate,re.M))==1542 and len(re.findall(rb'^fn ',parent,re.M))==1524,'complete candidate and parent function counts')
 before=files['hia_owner_model_draft_v1.py']['text'];after=files['hia_owner_model.py']['text']
 edits=metadata['interpreter_draft_derivation']['edits']
 projected=before
 for e in edits:
  need(projected.count(e['before'])==1 and projected.count(e['after'])==0,'one original model edit '+e['label'])
  projected=projected.replace(e['before'],e['after'],1)
 need(projected==after,'whole model forward')
 for e in reversed(edits):
  need(projected.count(e['after'])==1,'one inverse model edit '+e['label'])
  projected=projected.replace(e['after'],e['before'],1)
 need(projected==before,'whole model inverse')
 source_asts={}
 for n in ['hia_owner_model.py','adview_model_harness.py','check_owner_lifetimes.py']:
  tree=ast.parse(files[n]['text'],filename=n)
  source_asts[n]={'functions':sum(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))for x in ast.walk(tree)),'classes':sum(isinstance(x,ast.ClassDef)for x in ast.walk(tree))}
 lines=observations.splitlines(keepends=True)
 need(len(lines)==48,'original complete observation denominator')
 original=[]
 for i in range(36,40):
  need(json.loads(lines[i])['spec']['index']==i,'original case index')
  original.append({'case':i,**pin(lines[i]),'text':lines[i].decode()})
 orders=json.loads(files['local-orders-reconstructed-v1/two-release-orders.json']['text'])
 need([r['order']for r in orders['cases']]==[['base','view'],['view','base']],'exact two release orders')
 for r in orders['cases']:
  need(r['create']['status']==0 and r['create']['owner_before_alive'] is False,'actual Owner create commit')
  for at,event in enumerate(r['release']):
   need(event['status']==0 and event['owner_before_alive'] is False,'actual Owner release commit')
   need(event['audit']['results']==dict.fromkeys(['dtype_audit','gradient_audit','graph_audit','so_audit'],0),'all original release audits')
   b=event['base_fields'];v=event['view_fields']
   if at==0 and event['released']=='base':
    need((b['200'],b['208'],b['88'],b['600'],b['304'])==(0,2,1,1,1),'private base after public release')
   elif at==0:
    need((b['200'],b['208'],b['88'],b['600'],b['304'],v['304'])==(1,0,0,0,1,0),'view first releases both actual base holds')
   else:
    need((b['88'],b['208'],b['600'],b['304'],v['304'],v['640'],v['648'],v['664'])==(0,)*8,'final actual reference and liveness counters zero')
    need(event['retired']['all_retired'] and set(event['retired']['descriptors'].values())=={0},'all exact tables retired')
 need(orders['model']['helper_calls']['step']==orders['model']['helper_calls']['make_trial']==6,'real Owner six transactions')
 faults=json.loads(files['local-faults-reconstructed-v1/owner-failure-rollback.json']['text'])
 points=['rankn_adview_alias_from_wire','to_view_root_retain','record','second-command-invalid-action']
 need([r['point']for r in faults['cases']]==points,'exact three model faults and one actual late refusal')
 for i,r in enumerate(faults['cases']):
  a=inflate(r['before']);b=inflate(r['after'])
  need(a==b and r['same_owner_object'] and r['whole_original_bytes_equal'],'whole original Owner remains')
  need(r['actual_owner_step']['owner_before']==r['actual_owner_step']['owner_after'] and r['actual_owner_step']['owner_before_alive'],'same actual original Owner')
  need(r['actual_owner_step']['status']==(9 if i<3 else 7),'explicit expected failure response')
  need(r['original_audit']['results']==dict.fromkeys(['dtype_audit','gradient_audit','graph_audit','so_audit'],0),'original audits after rollback')
  if i<3:
   trial=inflate(r['partial_trial']['trial_before_injected_error'])
   need(trial!=a,'actual mutated trial captured before injection')
   f=r['partial_trial']['base_fields']
   need((f['208'],f['88'],f['600'])==[(0,0,0),(1,0,1),(2,1,1)][i],'fixed partial phase')
  else:need(r['record_observation'][0]['result']>0 and r['record_observation'][0]['base']['208']==2,'real create precedes actual bad action')
 need(faults['model']['helper_calls']['step']==faults['model']['helper_calls']['make_trial']==4,'real Owner four failed transactions')
 four=json.loads(files['local-four-reconstructed-v1/four-cases.json']['text'])
 need([r['case']for r in four['cases']]==list(range(36,40)),'original four cases exact')
 summaries=[]
 for i,row in zip(range(36,40),four['cases']):
  local=files['local-four-reconstructed-v1/case-%d.json'%i];report=json.loads(local['text']);expected=json.loads(lines[i])
  need({k:row[k]for k in pin(b'')}=={k:local[k]for k in pin(b'')},'final case result whole pin')
  need(report['original_reference_line']==pin(lines[i]),'whole original reference line')
  need(report['before']==expected['before'] and report['initial_relations']==expected['initial_relations'],'original before whole snapshots and relations')
  need(report['create']['status']==0 and len(report['aliases'])==2 and all(r['status']==0 for r in report['aliases']),'actual Owner view and alias creations')
  need(len(report['fills'])==len(expected['fill_steps'])==1,'exact original one fill per case')
  for got,want in zip(report['fills'],expected['fill_steps']):
   for k in ['before','after','relations_before','relations_after','version_delta_by_name','physical_unchanged_by_name']:
    need(got[k]==want[k],'exact original '+k)
   success=want['status']=='SUCCESS';need(got['actual_owner_step']['status']==(0 if success else 5),'actual original fill refusal/success')
   need(got['attr_after']==got['shared_version'],'lazy refresh reaches actual shared version')
   need(got['attr_before']<got['shared_version'] if success else got['attr_before']==got['shared_version'],'correct stale attribute acceptance')
  need(report['fills'][-1]['after']==expected['after_all_fills'] and report['fills'][-1]['relations_after']==expected['final_relations'],'whole final snapshots')
  need(len(report['releases'])==len(expected['release_events'])==4,'exact four original releases')
  for got,want in zip(report['releases'],expected['release_events']):
   for a,b in [('released','released'),('survivors','survivors'),('survivor_relations','survivor_relations'),('public_wrapper_alive','tensor_wrapper_alive')]:
    need(got[a]==want[b],'whole original release '+a)
  need(report['final']['all_retired'] and set(report['final']['descriptors'].values())=={0},'all exact four-case objects retired')
  need(all(r['results']==dict.fromkeys(['dtype_audit','gradient_audit','graph_audit','so_audit'],0)for r in report['audits']),'all reported original audits')
  need(report['native_Torch_compiler_or_remote_SOURCE_executed'] is False,'finite model-only scope')
  summaries.append({'case':i,'dtype':expected['spec']['input']['dtype'],'fill_status':report['fills'][0]['actual_owner_step']['status'],'attr_before':report['fills'][0]['attr_before'],'shared_version':report['fills'][0]['shared_version'],'attr_after':report['fills'][0]['attr_after'],'release_order':[r['released']for r in report['releases']],'instructions':report['instructions']})
 need(four['model']['helper_calls']['step']==four['model']['helper_calls']['make_trial']==16,'exact sixteen Owner transactions')
 for report in [orders,faults,four]:
  need(report['model']['sources']==[{'label':'whole1542',**metadata['bindings']['candidate']},{'label':'originalOwners',**metadata['bindings']['owners']}],'exact executed whole source identities')
 review={'schema':'heptatorch.adview1542.reconstructed-local-owner-model-complete-review.v1','status':'LOCAL_FINITE_SOURCE_INTERPRETATION_COMPLETE_NOT_NATIVE','metadata_original_text':metadata_raw.decode(),'bindings':metadata['bindings'],'files':files,'original_four_reference_lines':original,'execution_receipts':metadata['execution_receipts'],'lost_prior_body':metadata['lost_prior_body'],'interpreter_draft_derivation':metadata['interpreter_draft_derivation'],'limits':metadata['limits'],'notable_semantic_boundaries':metadata['notable_semantic_boundaries'],'summary':{'release_order_count':2,'explicit_after_call_model_faults':3,'unaltered_late_bad_action_count':1,'original_case_count':4,'source_asts':source_asts,'four_case_summaries':summaries}}
 raw=js(review);emit(ROOT/'complete-local-model-review.json',raw)
 validation={'schema':'heptatorch.adview1542.local-model-review-readback.v1','status':'PASS_ARTIFACT_INTEGRITY_AND_ORIGINAL_OBSERVATION_COMPARISON_ONLY','complete_review':pin(raw),'self':pin(read(Path(__file__))),'metadata':pin(metadata_raw),'files':{n:{k:f[k]for k in pin(b'')}for n,f in files.items()},'reference_lines':[{'case':r['case'],**{k:r[k]for k in pin(b'')}}for r in original],'summary':review['summary'],'candidate_or_model_functions_executed':False,'remote_jobs_started':0,'result_files_changed':False}
 v=js(validation);emit(ROOT/'local-model-review-validation.json',v)
 print(json.dumps({'review':pin(raw),'validation':pin(v),'validator':validation['self'],'summary':review['summary']},sort_keys=True),flush=True)
if __name__=='__main__':main()
