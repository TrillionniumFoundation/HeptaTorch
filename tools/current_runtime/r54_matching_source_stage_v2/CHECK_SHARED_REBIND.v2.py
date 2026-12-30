"""Complete endpoint-only checks with full original and current source bytes."""
import ast,copy,hashlib,json,os,tarfile,types
from pathlib import Path
HERE=Path(__file__).parent
OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2')
PRIOR_QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,b):
 m=types.ModuleType(name);m.__file__='<'+name+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def write(name,b):
 p=HERE/name
 if p.exists():need(p.read_bytes()==b,'same local whole result')
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole local result readback');return dict(path=str(p),**pin(b))
def main():
 raw=(HERE/'prepared/CURRENT_TARGET_INTEGRATION.py').read_bytes();qraw=(HERE/'prepared/CURRENT_STATIC_REQUEST.json').read_bytes();q=json.loads(qraw)
 F=module('_matching_new_shared',raw);qr=(QUERY/'prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes();Q=module('_matching_query',qr)
 table={};allrows={}
 def add(row,b):
  need(pin(b)==ident(row),'whole input '+row['path']);need(row['path']not in table or table[row['path']]==b,'one complete input identity')
  table[row['path']]=b;allrows[row['path']]=dict(path=row['path'],**ident(row))
 old_index=json.loads((OLD/'ORIGINAL_canonical_index.json').read_bytes());old_groups={g:{}for g,d,c in F.GROUPS}
 archive=OLD.parent.parent/'type54-static/SOURCE.tar.xz'
 need(pin(archive.read_bytes())==dict(bytes=2585348,sha256='4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9'),'entire original source archive')
 with tarfile.open(archive,'r:xz')as t:
  members=t.getmembers();need(len(members)==110 and all(x.isfile()and not x.issym()and not x.islnk()for x in members)and len({x.name for x in members})==110,'full110 unique regular members')
  for g,d,c in F.GROUPS:
   for name,row in old_index[g].items():
    b=t.extractfile(d+'/'+name).read();add(row,b);old_groups[g][name]=b
 for k,p in [('source_index',OLD/'ORIGINAL_canonical_index.json'),('original_index',OLD/'ORIGINAL_origin_index.json'),('member_path_map',OLD/'ORIGINAL_member_map.json'),('current_parent_index',PRIOR_QUERY/'inputs/prior_parent.json'),('current_composition',PRIOR_QUERY/'inputs/prior_composition.json')]:add(Q.PRIOR_ENDPOINT_K[k],p.read_bytes())
 for k,n in {'source_index':'SOURCE_INDEX.prepared.json','original_index':'ORIGIN_SOURCE_INDEX.prepared.json','member_path_map':'MEMBER_PATH_MAP.prepared.json','current_composition':'COMPLETE110_DERIVATION.json','matching_patch_inverse':'CLIENT_PATCH_WHOLE_INVERSE.json','matching_patch_manifest':'MATCHING_CLIENT_CANDIDATE.json'}.items():add(Q.K[k],(OLD/'expected'/n).read_bytes())
 patch=json.loads(table[Q.K['matching_patch_inverse']['path']]);groups={g:dict(v)for g,v in old_groups.items()};groups['client14']['heptatorch/_tensor.py']=patch['candidate_utf8'].encode()
 index=json.loads(table[Q.K['source_index']['path']])
 for g,d,c in F.GROUPS:
  for n,row in index[g].items():add(row,groups[g][n])
 for k,b in [('original_request',(OLD/'ORIGINAL_STATIC_REQUEST.json').read_bytes()),('original_helper',(OLD/'ORIGINAL_SHARED_HELPER.py').read_bytes()),('query_integration',qr)]:add(q['matching_revision'][k],b)
 gate=q['matching_revision']['physical_gate_rebind'];gate_before={k:gate['before'][k]for k in('path','bytes','sha256')};gate_after={k:gate['after'][k]for k in('path','bytes','sha256')}
 add(gate_before,(HERE/'inputs/ORIGINAL_CURRENT_PHYSICAL_GATE.py').read_bytes());add(gate_after,(HERE/'prepared/CURRENT_PHYSICAL_GATE.py').read_bytes())
 need(len(table)==236 and set(table)=={r['path']for r in q['matching_revision']['endpoint_input_rows']}|{q['matching_revision'][k]['path']for k in('original_request','original_helper','query_integration')}|{gate_before['path'],gate_after['path']},'exact236 complete finite endpoint and gate inputs')
 gr=(OLD.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(gr)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'whole original NoEffects')
 G=module('_original_noeffects_shared',gr);calls=[]
 def read(path,row):
  need(str(path)==row['path']and row['path']in table,'finite explicit input authority');b=table[row['path']];need(pin(b)==ident(row),'complete fixed input read');calls.append(dict(path=row['path'],**pin(b)));return b
 with G.NoEffects()as guard:result=F.load_endpoint(q,read)
 need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()=='','pure production endpoint')
 need(result['after']==groups and result['index']==index and len(result['matching_inspection_input_rows'])==236,'complete returned current110 and fixed input plan')
 need(result['matching_inspection_input_rows']==[allrows[p]for p in sorted(allrows)]and {r['path']for r in calls}==set(allrows),'every input really read and exact whole expected plan')
 need(result['matching_inspection_lineage']['unchanged_members']==109 and len(result['matching_inspection_lineage']['changed_members'])==1,'explicit109/one lineage')
 positive_calls=list(calls);negatives=[]
 cases=[('missing_revision_input',lambda x:x['matching_revision']['endpoint_input_rows'].pop()),('wrong_query_controller',lambda x:x['matching_revision']['query_integration'].__setitem__('sha256','0'*64)),('transferred_endpoint',lambda x:x['current_endpoint'].update(original_index=x['current_endpoint']['source_index'])),('changed_prior_semantic',lambda x:x['current_relation']['semantic'].__setitem__('bytes',1))]
 for name,mutate in cases:
  bad=copy.deepcopy(q);mutate(bad);calls=[]
  with G.NoEffects()as guard:
   try:F.load_endpoint(bad,read)
   except AssertionError as e:error=str(e)
   else:raise AssertionError('accepted bad revision '+name)
  need(not guard.events,'no effects on refusal');negatives.append(dict(name=name,rejected=True,error=error,reads=len(calls)))
 for name,row in [('changed_matching',index['client14']['heptatorch/_tensor.py']),('changed_original_member',old_index['source82']['tools/current_runtime/build.py']),('changed_new_origin',q['current_endpoint']['original_index']),('changed_original_request',q['matching_revision']['original_request']),('changed_original_physical_gate',gate_before),('changed_new_physical_gate',gate_after)]:
  calls=[]
  def bad_read(path,r):
   b=read(path,r);return b+b'\n'if r['path']==row['path']else b
  with G.NoEffects()as guard:
   try:F.load_endpoint(q,bad_read)
   except AssertionError as e:error=str(e)
   else:raise AssertionError('accepted modified source '+name)
  need(not guard.events,'no effects on source refusal');negatives.append(dict(name=name,rejected=True,error=error,reads=len(calls)))
 iv=json.loads((HERE/'prepared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json').read_bytes());a=iv['before']['whole_utf8'].encode();b=a
 for step in iv['edits']:
  x,y=step['before_utf8'].encode(),step['after_utf8'].encode();need(pin(b)==step['input']and b.count(x)==1,'complete forward input');b=b.replace(x,y,1);need(pin(b)==step['output'],'complete forward output')
 need(b==raw,'whole generated helper')
 for step in reversed(iv['edits']):
  x,y=step['before_utf8'].encode(),step['after_utf8'].encode();need(pin(b)==step['output']and b.count(y)==1,'complete reverse input');b=b.replace(y,x,1);need(pin(b)==step['input'],'complete reverse output')
 need(b==a,'entire original source inverse')
 fact=dict(schema='r54.matching-inspection.shared-static-local-check.v1',status='PASS_COMPLETE_236_INPUT_ENDPOINT_AND_TEN_REFUSALS',helper=pin(raw),request=pin(qraw),fixed_inputs=len(table),fixed_bytes=sum(len(b)for b in table.values()),ordered_reads=len(positive_calls),whole_input_rows=[allrows[p]for p in sorted(allrows)],lineage=result['matching_inspection_lineage'],full_source_edits=len(iv['edits']),all_whole_forward_inverse=True,negative_controls=negatives,model_executed=False,SOURCE_executed=False,H_executed=False,NoEffects=pin(gr),side_effects=[])
 print(json.dumps(write('SHARED_LOCAL_CHECK.v2.json',enc(fact)),sort_keys=True))
if __name__=='__main__':main()
