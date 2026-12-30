"""Prepare an explicit full-source rebind; no model, compiler, or native execution."""
import ast,copy,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).parent
OLD=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
CLIENT=ROOT.parent/'expected-client'
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OUTPUT=H+'/r54-matching-inspection-source-controls-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(name,raw):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==raw,'identical immutable local output '+name)
 else:
  with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'full output readback');return dict(path=str(p),**pin(raw))
def function(raw,name):
 n=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name==name)
 return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])+b'\n'
def main():
 original=(OLD/'ORIGINAL_SHARED_HELPER.py').read_bytes();qraw=(OLD/'ORIGINAL_STATIC_REQUEST.json').read_bytes()
 need(pin(original)==dict(bytes=25688,sha256='ed41cbab133b42f6b2a8b31bbc5839aa211eccf29ead68692cf450e3b5406ac1'),'whole original shared helper')
 need(pin(qraw)==dict(bytes=156634,sha256='0cde86a9ec4a58fdc90da891a8c48a2418d7c0fb0de3c0a03f91d19c25602f81'),'whole original static request')
 contract_raw=(QUERY/'PRODUCER_CONTRACT.json').read_bytes()
 need(pin(contract_raw)==dict(bytes=89649,sha256='1b564312812292edf817467d98e0380fe5ddd4179c729e9307e5d9126cbfba8a'),'whole independent Query producer contract')
 contract=json.loads(contract_raw);client_raw=(CLIENT/'CLIENT_INPUT_HANDOFF.prepared.json').read_bytes()
 need(pin(client_raw)==dict(bytes=3577,sha256='4118031a351b462def1c7c73f5d8867d7621dfcfdc444d96e4a9fe7465a58534'),'whole prepared Client interface')
 client=json.loads(client_raw);qold=json.loads(qraw);q=copy.deepcopy(qold)
 q['matching_revision']=dict(original_request=dict(path=H+'/R54_C8FD_CURRENT_STATIC_REQUEST.v1.json',**pin(qraw)),original_helper=qold['helper'],query_integration=contract['modules']['query'],endpoint_input_rows=contract['endpoint_read_rows'])
 need(len(q['matching_revision']['endpoint_input_rows'])==231,'all231 finite Query endpoint reads')
 q['current_endpoint']=contract['current_endpoint'];q['physical_base']=H+'/r54-matching-inspection-source110-v1/candidate'
 q['current_relation']['client_relation']=client['client']['current_source_relation']
 k_node=next(x for x in ast.parse(original).body if isinstance(x,ast.Assign)and isinstance(x.targets[0],ast.Name)and x.targets[0].id=='K')
 k=json.loads(ast.literal_eval(k_node.value.args[0]))
 k.update(source_index=q['current_endpoint']['source_index'],original_index=q['current_endpoint']['original_index'],client_relation=q['current_relation']['client_relation']['decoded'],matching_revision=pin(enc(q['matching_revision'])))
 body=original;steps=[]
 def edit(a,b,why):
  nonlocal body
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(a and a!=b and body.count(a)==1,'one whole forward edit '+why)
  before=body;body=body.replace(a,b,1)
  need(body.count(b)==1 and body.replace(b,a,1)==before,'whole inverse '+why)
  steps.append(dict(ordinal=len(steps)+1,reason=why,input=pin(before),output=pin(body),before_utf8=a.decode(),after_utf8=b.decode()))
 oldkline=b''.join(original.splitlines(keepends=True)[k_node.lineno-1:k_node.end_lineno])
 edit(oldkline,('K=json.loads('+repr(json.dumps(k,separators=(',',':')))+')\n').encode(),'same current HIA counts and explicit new source/client/revision identities')
 edit('{"schema","helper","physical_gate","physical_base","current_endpoint","files","construction","parser_memo","current_relation"}',
      '{"schema","helper","physical_gate","physical_base","current_endpoint","files","construction","parser_memo","current_relation","matching_revision"}',
      'one additional explicit matching source revision field')
 edit(' r=q["current_relation"]\n need(set(r)==',
      ' need(pin(enc(q["matching_revision"]))==K["matching_revision"],"whole frozen matching revision contract")\n r=q["current_relation"]\n need(set(r)==',
      'verify complete immutable revision before inherited original construction')
 endpoint=(ROOT/'ENDPOINT_NEW.py.txt').read_bytes()
 edit(function(original,'load_endpoint'),endpoint+b'\n','full original endpoint invocation followed by independent full new Query lineage and all231 fixed reads')
 edit('endpoint["map"]["original_index_bytes"],endpoint["index_raw"]','endpoint["endpoint"]["source_index"],endpoint["index_raw"]','new complete source-index row from the validated explicit mapping')
 edit('endpoint["map"]["original_origin_index_bytes"],endpoint["origin_raw"]','endpoint["endpoint"]["original_index"],endpoint["origin_raw"]','new complete origin-index row from the validated explicit mapping')
 edit('  current_function_count=4470,original_baseline_count=4456,owner_function_rows=130,owner_helper_rows=14,',
      '  matching_inspection_lineage=endpoint["matching_inspection_lineage"],\n  matching_original_current_raw_indexes=dict(\n   source=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["endpoint"]["source_index"],endpoint["original_current_endpoint"]["index_raw"]),\n   origin=index_envelope(endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["endpoint"]["original_index"],endpoint["original_current_endpoint"]["origin_raw"])),\n  current_function_count=4470,original_baseline_count=4456,owner_function_rows=130,owner_helper_rows=14,',
      'preserve the two whole original current indexes and explicit full matching lineage in the construction proof')
 edit(' for row in endpoint["original_static_plan"]:add(row)',
      ' for row in endpoint["original_static_plan"]:add(row)\n need(pin(enc(q["matching_revision"]))==K["matching_revision"],"whole revision identity in final static plan")\n for row in endpoint["matching_inspection_input_rows"]:add(row)',
      'include every finite original and new revision read in final input plan')
 edit('  canonical_index_unmodified=True)',
      '  canonical_index_unmodified=True,matching_inspection_lineage=endpoint["matching_inspection_lineage"])',
      'retain explicit matching lineage in complete static final fact')
 edit('"map_raw","actual_local_members","original_static_plan")}',
      '"map_raw","actual_local_members","original_static_plan","matching_inspection_lineage","matching_inspection_input_rows")}',
      'retain exact revision inputs and lineage through the standalone static consumer')
 ast.parse(body);compile(body,'CURRENT_TARGET_INTEGRATION.py','exec')
 reverse=body
 for s in reversed(steps):
  a,b=s['before_utf8'].encode(),s['after_utf8'].encode();need(pin(reverse)==s['output']and reverse.count(b)==1,'whole reverse input')
  reverse=reverse.replace(b,a,1);need(pin(reverse)==s['input'],'whole reverse output')
 need(reverse==original,'entire original25688 helper reconstructed')
 original_functions={n.name for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
 changed={'prior_environment','load_endpoint','verify_semantic_construction','static_input_plan','finalize_static_endpoint','verify_static_endpoint'}
 preserved=sorted(original_functions-changed)
 need(all(function(original,n)==function(body,n)for n in preserved),'all other entire original shared construction and physical algorithms unchanged')
 helper_row=dict(path=OUTPUT+'/CURRENT_TARGET_INTEGRATION.py',**pin(body));q['helper']=helper_row
 qr=enc(q);request_row=dict(path=OUTPUT+'/CURRENT_STATIC_REQUEST.json',**pin(qr))
 inverse=dict(schema='r54.matching-inspection.shared-helper-whole-source-inverse.v1',before=dict(pin(original),whole_utf8=original.decode()),after=dict(pin(body),whole_utf8=body.decode()),edits=steps,all_forward_and_reverse_checked=True)
 request_inverse=dict(schema='r54.matching-inspection.static-request-whole-metadata-inverse.v1',before=dict(pin(qraw),whole_utf8=qraw.decode()),after=dict(pin(qr),whole_utf8=qr.decode()),changed_top_level_fields=sorted(k for k in set(q)|set(qold)if q.get(k)!=qold.get(k)),old_fields_except_explicit_current_identity_unchanged=True)
 for key in ('files','construction','parser_memo','physical_gate'):need(q[key]==qold[key],'whole original request field unchanged '+key)
 rows=[]
 for n,b in [('CURRENT_TARGET_INTEGRATION.py',body),('CURRENT_STATIC_REQUEST.json',qr),('SHARED_HELPER_WHOLE_SOURCE_INVERSE.json',enc(inverse)),('STATIC_REQUEST_WHOLE_METADATA_INVERSE.json',enc(request_inverse))]:rows.append(write('prepared/'+n,b))
 out=dict(schema='r54.matching-inspection.shared-static-producer-contract.v1',helper=helper_row,static_request=request_row,current_endpoint=q['current_endpoint'],revision=q['matching_revision'],preserved_whole_functions=preserved,whole_original_helper=pin(original),whole_original_request=pin(qraw),helper_edits=len(steps),actual_endpoint_validation=None,model_executed=False,H_executed=False,full_SOURCE_admission=None,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),files=rows)
 print(json.dumps(write('prepared/SHARED_PRODUCER_CONTRACT.json',enc(out)),sort_keys=True))
if __name__=='__main__':main()
