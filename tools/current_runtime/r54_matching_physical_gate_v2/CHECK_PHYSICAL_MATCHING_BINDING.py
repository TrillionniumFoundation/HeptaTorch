"""Exercise matching metadata with all220 genuine member bytes, without a SOURCE run."""
import ast,copy,hashlib,json,os,tarfile,types
from pathlib import Path
HERE=Path(__file__).parent;TOTAL=HERE.parent/'source-total'
OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(n,b):
 m=types.ModuleType(n);m.__file__='<'+n+'>';exec(compile(b,m.__file__,'exec'),m.__dict__);return m
def main():
 raw=(HERE/'prepared/CURRENT_PHYSICAL_GATE.py').read_bytes();PG=module('_actual_matching_gate',raw)
 shared=(TOTAL/'prepared/CURRENT_TARGET_INTEGRATION.py').read_bytes();F=module('_actual_shared_v1',shared)
 q=json.loads((TOTAL/'prepared/CURRENT_STATIC_REQUEST.json').read_bytes());qr=(QUERY/'prepared/query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes();Q=module('_actual_query_v1',qr)
 table={};rows={}
 def add(r,b):
  assert pin(b)==ident(r)and(r['path']not in table or table[r['path']]==b);table[r['path']]=b;rows[r['path']]=dict(path=r['path'],**pin(b))
 old_index=json.loads((OLD/'ORIGINAL_canonical_index.json').read_bytes());old_groups={g:{}for g,count in PG.GROUPS}
 archive=OLD.parent.parent/'type54-static/SOURCE.tar.xz';assert pin(archive.read_bytes())==dict(bytes=2585348,sha256='4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9')
 with tarfile.open(archive,'r:xz')as t:
  mm=t.getmembers();assert len(mm)==110 and len({m.name for m in mm})==110 and all(m.isfile()and not m.issym()and not m.islnk()for m in mm)
  for g,d,count in F.GROUPS:
   for n,r in old_index[g].items():b=t.extractfile(d+'/'+n).read();add(r,b);old_groups[g][n]=b
 for k,p in [('source_index',OLD/'ORIGINAL_canonical_index.json'),('original_index',OLD/'ORIGINAL_origin_index.json'),('member_path_map',OLD/'ORIGINAL_member_map.json'),('current_parent_index',QUERY/'inputs/prior_parent.json'),('current_composition',QUERY/'inputs/prior_composition.json')]:add(Q.PRIOR_ENDPOINT_K[k],p.read_bytes())
 for k,n in {'source_index':'SOURCE_INDEX.prepared.json','original_index':'ORIGIN_SOURCE_INDEX.prepared.json','member_path_map':'MEMBER_PATH_MAP.prepared.json','current_composition':'COMPLETE110_DERIVATION.json','matching_patch_inverse':'CLIENT_PATCH_WHOLE_INVERSE.json','matching_patch_manifest':'MATCHING_CLIENT_CANDIDATE.json'}.items():add(Q.K[k],(OLD/'expected'/n).read_bytes())
 patch=json.loads(table[Q.K['matching_patch_inverse']['path']]);groups={g:dict(v)for g,v in old_groups.items()};groups['client14']['heptatorch/_tensor.py']=patch['candidate_utf8'].encode()
 index=json.loads(table[Q.K['source_index']['path']])
 for g,d,count in F.GROUPS:
  for n,r in index[g].items():add(r,groups[g][n])
 for k,b in [('original_request',(OLD/'ORIGINAL_STATIC_REQUEST.json').read_bytes()),('original_helper',(OLD/'ORIGINAL_SHARED_HELPER.py').read_bytes()),('query_integration',qr)]:add(q['matching_revision'][k],b)
 assert len(table)==234
 G=module('_original_NoEffects',(OLD.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes());reads=[]
 def read(path,row):
  assert str(path)==row['path'];b=table[row['path']];assert pin(b)==ident(row);reads.append(row);return b
 with G.NoEffects()as guard:endpoint=F.load_endpoint(q,read)
 assert not guard.events and endpoint['after']==groups and endpoint['matching_inspection_input_rows']==[rows[p]for p in sorted(rows)]
 old=dict(endpoint['original_current_endpoint'],after=old_groups)
 B=dict(schema='r54.c8fd.current-physical-binding.v1',current_endpoint=endpoint['endpoint'],source_index_raw=endpoint['index_raw'],origin_index_raw=endpoint['origin_raw'],member_path_map_raw=endpoint['map_raw'],actual_local_members=endpoint['actual_local_members'],legacy_member_pins=None,counts=PG.R54_CURRENT_COUNTS,complete_e09_to_current_function_delta=None,complete_prior47_to_current_function_delta=None)
 C=dict(current_physical_binding=B,matching_original_current_endpoint=old,after=groups,M=types.SimpleNamespace(LIMITS=PG.LIMITS),matching_inspection_lineage=endpoint['matching_inspection_lineage'])
 with G.NoEffects()as guard:previous,matching=PG.matching_binding_inputs(C)
 assert not guard.events and previous['after']==old_groups and previous['current_physical_binding']['current_endpoint']==PG.R54_ENDPOINT
 assert matching['unchanged_members']==109 and len(matching['members'])==110 and len(matching['changed_members'])==1
 assert previous['current_physical_binding']['legacy_member_pins']is None
 negatives=[]
 def reject(name,call):
  caught=None
  with G.NoEffects()as guard:
   try:call()
   except (AssertionError,KeyError,TypeError)as e:caught=dict(type=type(e).__name__,message=str(e))
  assert caught is not None and not guard.events,(name,caught)
  negatives.append(dict(name=name,error=caught,no_side_effects=True))
 reject('original_gate_reproduces_actual_new_endpoint_refusal',lambda:PG.ORIGINAL_C8FD_INPUT_BINDING(C))
 assert negatives[-1]['error']['message']=='three exact current4470 canonical endpoint rows'
 changes=[
  ('old_endpoint_substituted_for_new',lambda c:c['current_physical_binding'].__setitem__('current_endpoint',PG.R54_ENDPOINT)),
  ('wrong_original_endpoint',lambda c:c['matching_original_current_endpoint'].__setitem__('endpoint',endpoint['endpoint'])),
  ('changed_new_runtime_bytes',lambda c:c['after']['source82'].__setitem__(PG.RP,c['after']['source82'][PG.RP]+b'\n')),
  ('changed_old_runtime_bytes',lambda c:c['matching_original_current_endpoint']['after']['source82'].__setitem__(PG.RP,c['matching_original_current_endpoint']['after']['source82'][PG.RP]+b'\n')),
  ('old_tensor_substituted_for_new',lambda c:c['after']['client14'].__setitem__('heptatorch/_tensor.py',old_groups['client14']['heptatorch/_tensor.py'])),
  ('missing_new_member',lambda c:c['after']['client14'].pop('heptatorch/_tensor.py')),
  ('extra_new_member',lambda c:c['after']['client14'].__setitem__('extra.py',b'')),
  ('wrong_local_row',lambda c:c['current_physical_binding']['actual_local_members']['source82'][PG.RP].__setitem__('path','/wrong/runtime.hepta')),
  ('new_index_bytes_changed',lambda c:c['current_physical_binding'].__setitem__('source_index_raw',c['current_physical_binding']['source_index_raw']+b'\n')),
  ('old_index_bytes_changed',lambda c:c['matching_original_current_endpoint'].__setitem__('index_raw',c['matching_original_current_endpoint']['index_raw']+b'\n')),
  ('map_bytes_changed',lambda c:c['current_physical_binding'].__setitem__('member_path_map_raw',c['current_physical_binding']['member_path_map_raw']+b'\n')),
  ('changed_counts',lambda c:c['current_physical_binding']['counts'].__setitem__('functions',4461)),
  ('raised_original_limit',lambda c:c['M'].LIMITS.__setitem__('instructions',8193)),
  ('wrong_full_client_inverse',lambda c:c['matching_inspection_lineage']['whole_four_step_client_inverse'].__setitem__('sha256','0'*64)),
  ('wrong_complete_derivation',lambda c:c['matching_inspection_lineage']['source110_derivation'].__setitem__('sha256','0'*64)),
  ('false_original_full_read',lambda c:c['matching_inspection_lineage'].__setitem__('all110_original_members_read',False)),
  ('false_current_full_read',lambda c:c['matching_inspection_lineage'].__setitem__('all110_current_members_read',False)),
  ('false_full_Query_reexecution',lambda c:c['matching_inspection_lineage'].__setitem__('complete_query_endpoint_reexecuted',False)),
  ('transferred_source_qualification',lambda c:c['matching_inspection_lineage'].__setitem__('full_SOURCE_admission','PASS')),
  ('inherited_source_qualification',lambda c:c['matching_inspection_lineage'].__setitem__('inherited_SOURCE_qualification',True)),
 ]
 for name,mutate in changes:
  candidate=copy.deepcopy(C);mutate(candidate);reject(name,lambda candidate=candidate:PG.matching_binding_inputs(candidate))
 inv=json.loads((HERE/'prepared/PHYSICAL_GATE_WHOLE_INVERSE.json').read_bytes());before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 assert after==raw and pin(before)==ident(inv['before'])and pin(after)==ident(inv['after'])and before+inv['append_utf8'].encode()==after
 defs=lambda b:[(n.name,b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno]))for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
 assert defs(after)[:len(defs(before))]==defs(before)
 result=dict(schema='r54.matching-inspection.physical-metadata-local-check.v2',status='PASS_ALL220_REAL_MEMBER_BYTES_AND_FIXED_MATCHING_METADATA',original_gate=pin(before),new_gate=pin(after),whole_source_inverse=pin((HERE/'prepared/PHYSICAL_GATE_WHOLE_INVERSE.json').read_bytes()),whole_original_prefix_retained=True,original_definitions_byte_equal=len(defs(before)),new_matching_function_executed=True,original_gate_failure_reproduced=True,whole_fixed_inputs=234,whole_fixed_input_bytes=sum(map(len,table.values())),original_Query_and_shared_endpoint_read_count=len(reads),members_checked=110,unchanged_members=109,changed_members=matching['changed_members'],negative_controls=negatives,negative_count=len(negatives),all_NoEffects=True,scope='Only matching_binding_inputs metadata and all220 real source/client byte comparisons; old full parser and physical algorithms have not executed in this check.',context_uncomputed_fields=['legacy_member_pins','complete_e09_to_current_function_delta','complete_prior47_to_current_function_delta'],original_canonical_binding_passed=False,full_physical_gate_executed=False,HIA_interpreter_executed=False,model_executed=False,H_executed=False,full_SOURCE_admission=None)
 raw=enc(result);p=HERE/'prepared/PHYSICAL_MATCHING_LOCAL_CHECK.json'
 if p.exists():assert p.read_bytes()==raw
 else:
  with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;print(json.dumps(dict(status=result['status'],negatives=len(negatives),report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
