#!/usr/bin/env python3
"""Root read-only verification of complete source-interpreter artifacts.
Does not execute the interpreter, HIA, compiler, Torch, or remote processes.
"""
import ast,base64,hashlib,json,struct,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v: raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def pinned(b,p,m):
 for k,v in pin(b).items(): need(p[k]==v,m+' '+k)
def inflated(x):
 b=base64.b64decode(x['base64'],validate=True)
 need(base64.b64encode(b).decode()==x['base64'],'canonical compressed bytes')
 need(len(b)==x['compressed_bytes'] and hashlib.sha256(b).hexdigest()==x['compressed_sha256'],'compressed identity')
 d=zlib.decompressobj();r=d.decompress(b,x['bytes']+1)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single compressed stream')
 pinned(r,x,'whole owner bytes');return r
frame_count=0;snapshot_count=0;audit_count=0
def step(x,want,command=None):
 global frame_count
 a=bytes.fromhex(x['request_hex']);b=bytes.fromhex(x['reply_hex'])
 need(a[:8]==b'HTORCH03' and b[:8]==b'HTORSP03','raw frame magic')
 n,total,reserved=struct.unpack_from('<3Q',a,8)
 version,records,status=struct.unpack_from('<3Q',b,8)
 need(n>0 and total==len(a) and reserved==0 and len(a)>=32+64*n,'request boundaries')
 need(version==3 and len(b)==x['returned_bytes'] and status==x['status']==want,'response boundaries and status')
 if want==0: need(records==n and len(b)==32+32*n,'successful record count')
 commands=[struct.unpack_from('<8Q',a,32+64*i)for i in range(n)]
 if command is not None:need(commands[0][:3]==command,'exact actual command')
 if want==0:need(x['owner_before']!=x['owner_after'] and x['owner_before_alive'] is False,'successful Owner replacement')
 else:need(x['owner_before']==x['owner_after'] and x['owner_before_alive'] is True,'refused Owner preserved')
 frame_count+=1;return commands
def audit(x):
 global audit_count
 need(x['results']==dict.fromkeys(['dtype_audit','graph_audit','gradient_audit','so_audit'],0),'all original HIA audits')
 audit_count+=1
def snaps(a,b):
 global snapshot_count
 need(a.keys()==b.keys(),'same snapshot roles')
 for role in a:
  need(len(a[role])==len(b[role])==17 and a[role]==b[role],'all17 original snapshot fields '+role)
  snapshot_count+=1
def retired(x):
 need(x['all_retired'] is True and all(v==0 for v in x['descriptors'].values()),'all exact descriptors retired')
 for k in ['Tensor_handles','Storage_handles','Version_handles']:
  need(len(x[k])==len(set(x[k])) and all(isinstance(v,int) and v>0 for v in x[k]),'exact retired handle sets')
def main():
 global frame_count,snapshot_count,audit_count
 review_raw=(ROOT/'complete-review.json').read_bytes()
 pinned(review_raw,dict(bytes=368391,sha256='8fe388ca75b48914a89918284b22cf7b4cbcff96d172fb1e9b2eba2c7bee3d30',git_blob_sha1='0a05cd87fc27a11d596077e80ebf75e3dcd6d037'),'complete review')
 r=json.loads(review_raw)
 for name,row in r['files'].items():
  raw=(ROOT/name).read_bytes();pinned(raw,row,'member '+name);need(raw.decode()==row['text'],'complete text '+name)
 for name in ['hia_owner_model.py','adview_model_harness.py','check_owner_lifetimes.py']:ast.parse(r['files'][name]['text'])
 before=r['files']['hia_owner_model_draft_v1.py']['text'];current=before
 for e in r['interpreter_draft_derivation']['edits']:
  need(current.count(e['before'])==1,'unique exact forward');current=current.replace(e['before'],e['after'],1)
 need(current==r['files']['hia_owner_model.py']['text'],'whole interpreter forward')
 for e in reversed(r['interpreter_draft_derivation']['edits']):
  need(current.count(e['after'])==1,'unique inverse');current=current.replace(e['after'],e['before'],1)
 need(current==before,'whole interpreter inverse')
 original=(ROOT/'observations-original48.jsonl').read_bytes();pinned(original,r['bindings']['original48'],'original all48')
 lines=original.splitlines(keepends=True);need(len(lines)==48,'complete original reference')
 for row in r['original_four_reference_lines']:
  need(row['case'] in range(36,40) and lines[row['case']].decode()==row['text'],'frozen exact case line')
  pinned(lines[row['case']],row,'full line')
 def report(n):return json.loads(r['files'][n]['text'])
 orders=report('local-orders-reconstructed-v1/two-release-orders.json')
 need([x['order']for x in orders['cases']]==[['base','view'],['view','base']],'both release orders')
 for case in orders['cases']:
  step(case['create'],0,(165,1,1));audit(case['initial_audit'])
  for i,x in enumerate(case['release']):
   step(x,0,(165,1,4));audit(x['audit']);b=x['base_fields'];v=x['view_fields']
   if i==0:
    want=(0,2,1,1,1)if x['released']=='base'else(1,0,0,0,1)
    need(tuple(b[str(k)]for k in [200,208,88,600,304])==want,'real base public/private holds')
   else:
    need(all(b[str(k)]==0 for k in [88,208,600,304]) and all(v[str(k)]==0 for k in [304,640,648,664]),'final real active marks and reference counts')
    retired(x['retired'])
 faults=report('local-faults-reconstructed-v1/owner-failure-rollback.json')
 points=['rankn_adview_alias_from_wire','to_view_root_retain','record','second-command-invalid-action']
 need([x['point']for x in faults['cases']]==points,'three explicit faults and original late refusal')
 owner_bytes=0
 for i,x in enumerate(faults['cases']):
  a=inflated(x['before']);b=inflated(x['after']);owner_bytes+=len(a)+len(b)
  need(a==b and x['same_owner_object'] and x['whole_original_bytes_equal'],'full actual Owner rollback')
  commands=step(x['actual_owner_step'],9 if i<3 else 7,(165,1,1));audit(x['original_audit'])
  if i<3:
   t=inflated(x['partial_trial']['trial_before_injected_error']);owner_bytes+=len(t)
   need(t!=a,'partial original trial actually changed')
   f=x['partial_trial']['base_fields']
   need(tuple(f[str(k)]for k in [208,88,600])==[(0,0,0),(1,0,1),(2,1,1)][i],'exact partially retained phase')
  else:need(len(commands)==2 and commands[1][:3]==(165,1,99),'unchanged late invalid action')
 four=report('local-four-reconstructed-v1/four-cases.json');cases=[]
 for i,row in zip(range(36,40),four['cases']):
  need(row['case']==i,'case order');got=report('local-four-reconstructed-v1/case-%d.json'%i);want=json.loads(lines[i])
  pinned(r['files']['local-four-reconstructed-v1/case-%d.json'%i]['text'].encode(),row,'aggregate child pin')
  need(got['original_reference_line']==pin(lines[i]),'case bound original line')
  step(got['create'],0,(165,1,1))
  need(len(got['aliases'])==2,'two detached aliases')
  for x in got['aliases']:step(x,0,(165,1,5))
  snaps(got['before'],want['before']);need(got['initial_relations']==want['initial_relations'],'before relations')
  need(len(got['fills'])==len(want['fill_steps'])==1,'exact fill count')
  for x,y in zip(got['fills'],want['fill_steps']):
   success=y['status']=='SUCCESS';cmds=step(x['actual_owner_step'],0 if success else 5,(163,1,1))
   need(cmds[0][4:]==(0x8000,int(y['spec']['no_grad']),0,0),'actual fixed fill value and grad flag')
   snaps(x['before'],y['before']);snaps(x['after'],y['after'])
   for k in ['relations_before','relations_after','version_delta_by_name','physical_unchanged_by_name']:need(x[k]==y[k],'original fill '+k)
   need(x['attr_after']==x['shared_version'],'lazy attribute refreshed')
   need(x['attr_before']<x['shared_version'] if success else x['attr_before']==x['shared_version'],'stale/same version is intentional')
  need(got['fills'][-1]['after']==want['after_all_fills'] and got['fills'][-1]['relations_after']==want['final_relations'],'final original observations')
  need(len(got['releases'])==len(want['release_events'])==4,'release count')
  for x,y in zip(got['releases'],want['release_events']):
   snaps(x['survivors'],y['survivors'])
   need(x['released']==y['released'] and x['survivor_relations']==y['survivor_relations'] and x['public_wrapper_alive']==y['tensor_wrapper_alive'],'every original survivor relation and wrapper')
  retired(got['final'])
  for a in got['audits']:audit(a)
  need(got['native_Torch_compiler_or_remote_SOURCE_executed'] is False,'model scope')
  cases.append(dict(case=i,status=got['fills'][0]['actual_owner_step']['status'],instructions=got['instructions']))
 for x,n in [(orders,6),(faults,4),(four,16)]:
  m=x['model'];need(m['helper_calls']['step']==m['helper_calls']['make_trial']==n,'original Owner path executed')
  need(m['sources']==[dict(label='whole1542',**r['bindings']['candidate']),dict(label='originalOwners',**r['bindings']['owners'])],'whole exact source inputs')
  live=set()
  for e in m['owner_events']:
   if e['event']=='owner-created':need(e['owner'] not in live,'unique Owner');live.add(e['owner'])
   else:need(e['event']=='owner-dropped' and e['owner'] in live,'one real drop');live.remove(e['owner'])
  need(not live,'no final live Owners')
 need(frame_count==26,'all finite recorded Owner transactions')
 need(r['execution_receipts']['faults']['complete_terminal_sdk_available'] is False and r['lost_prior_body']['prior_model_and_detailed_report_present'] is False,'missing old evidence explicitly retained')
 result=dict(schema='heptatorch.root.owner1542.finite-artifact-review.v1',status='PASS_READ_ONLY_ARTIFACT_REVIEW',complete_review=pin(review_raw),members=len(r['files']),complete_raw_Owner_request_reply_pairs=frame_count,original17_field_snapshots=snapshot_count,original_snapshot_fields=snapshot_count*17,original_audit_calls=audit_count,whole_rollback_or_partial_Owner_bytes=owner_bytes,release_orders=2,explicit_model_after_call_faults=3,unaltered_late_action_refusals=1,cases=cases,no_model_HIA_Torch_compiler_or_remote_execution=True,native_qualification=False,missing_original_fault_terminal_SDK_not_reconstructed=True,retired_descriptor_inactive_history_not_claimed_zero=True)
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with (ROOT/'root-review-result.json').open('xb')as f:f.write(raw)
 print(raw.decode(),end='')
if __name__=='__main__':main()
