"""Bind the complete original physical gate to matching110 through an explicit inverse."""
import ast,copy,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).parent;TOTAL=HERE.parent/'source-total'
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def functions(b):return{n.name:b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def replay(before,after,steps):
 v=before
 for e in steps:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(v)==e['input']and v.count(a)==1;v=v.replace(a,b,1);assert pin(v)==e['output']
 assert v==after
 for e in reversed(steps):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(v)==e['output']and v.count(b)==1;v=v.replace(b,a,1);assert pin(v)==e['input']
 assert v==before
def metadata_inverse(before,after):
 a,b=json.loads(before),json.loads(after)
 return dict(schema='r54.matching-inspection.shared-retry-whole-metadata-inverse.v2',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),changed_top_level_fields=sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k)),whole_original_object_recoverable=True)
def main():
 prior=(TOTAL/'prepared/CURRENT_TARGET_INTEGRATION.py').read_bytes();prior_qraw=(TOTAL/'prepared/CURRENT_STATIC_REQUEST.json').read_bytes()
 assert pin(prior)==dict(bytes=29226,sha256='a4c78cec4c856725bb6a25461bedf6bb7fb617b333656c496b5cd0a37c567160')
 contract_raw=(QUERY/'PRODUCER_CONTRACT.json').read_bytes();assert pin(contract_raw)==dict(bytes=89649,sha256='e3fe11663dff0116e82aae9f3dc87d658650e7070b729a2e6e0f950443784fcb')
 contract=json.loads(contract_raw);assert contract['stage_name']=='r54-matching-inspection-source-v2'and contract['unit']=='heptatorch-r47-c188-r54-matching-inspection-source-v2-followupv2.service'
 assert contract['resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648)
 q=json.loads(prior_qraw);assert q['current_endpoint']==contract['current_endpoint']
 physical=(HERE/'prepared/CURRENT_PHYSICAL_GATE.py').read_bytes();physical_inverse=json.loads((HERE/'prepared/PHYSICAL_GATE_WHOLE_INVERSE.json').read_bytes())
 physical_row=dict(path=STAGE+'/CURRENT_PHYSICAL_GATE.py',**pin(physical));assert {k:physical_inverse['after'][k]for k in('path','bytes','sha256')}==physical_row
 q['physical_gate']=physical_row;q['matching_revision']['physical_gate_rebind']=physical_inverse;q['matching_revision']['query_integration']=contract['modules']['query'];q['matching_revision']['endpoint_input_rows']=contract['endpoint_read_rows']
 node=next(n for n in ast.parse(prior).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K');K=json.loads(ast.literal_eval(node.value.args[0]));K['matching_revision']=pin(enc(q['matching_revision']))
 body=prior;steps=[]
 def edit(a,b,why):
  nonlocal body
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b;assert a!=b and body.count(a)==1,(why,body.count(a));before=body;body=body.replace(a,b,1);assert body.count(b)==1 and body.replace(b,a,1)==before
  steps.append(dict(ordinal=len(steps)+1,reason=why,input=pin(before),output=pin(body),before_utf8=a.decode(),after_utf8=b.decode()))
 oldline=b''.join(prior.splitlines(keepends=True)[node.lineno-1:node.end_lineno]);edit(oldline,('K=json.loads('+repr(json.dumps(K,separators=(',',':')))+')\n').encode(),'complete new physical-gate/source revision authority')
 edit('def load_endpoint(q,read):\n',(HERE/'VERIFY_PHYSICAL_CONTROL.py.txt').read_bytes()+b'def load_endpoint(q,read):\n','verify whole original physical-gate prefix and inverse before new endpoint use')
 edit('set(revision)=={"original_request","original_helper","query_integration","endpoint_input_rows"}','set(revision)=={"original_request","original_helper","query_integration","endpoint_input_rows","physical_gate_rebind"}','one explicit complete physical-gate derivation role')
 edit('for key in("schema","files","construction","parser_memo","physical_gate")),\n  "whole original static constructor, parser, physical gate and input roles retained")','for key in("schema","files","construction","parser_memo")),\n  "whole original static constructor, parser and input roles retained")\n physical_before,physical_after,physical_control=verify_matching_physical_control(q,original_q,read)','physical gate replacement must have a complete independently verified additive inverse')
 edit(' rows=dict(expected)\n',' rows=dict(expected)\n for row in(physical_before,physical_after):\n  need(row["path"]not in rows or rows[row["path"]]==row,"single complete physical-gate input authority");rows[row["path"]]=row\n','both whole old and new gate sources remain in the final input closure')
 edit('  source110_derivation=Query.K["current_composition"],all_original14_limits_unchanged=True,','  physical_gate_rebind=physical_control,\n  source110_derivation=Query.K["current_composition"],all_original14_limits_unchanged=True,','complete physical-gate control provenance is explicit in matching lineage')
 edit('original_current_endpoint={key:old[key]for key in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")})','original_current_endpoint={key:old[key]for key in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members","after")})','retain all110 original bytes for the unchanged canonical input binder')
 edit('  prior47_after=previous["endpoint"]["after"],prior47_physical_parsed=pp,prior47_physical_binding=previous["physical_binding"],current_physical_binding=binding)\n','  prior47_after=previous["endpoint"]["after"],prior47_physical_parsed=pp,prior47_physical_binding=previous["physical_binding"],current_physical_binding=binding)\n C["matching_original_current_endpoint"]=endpoint["original_current_endpoint"]\n C["matching_inspection_lineage"]=endpoint["matching_inspection_lineage"]\n','supply old canonical context and independently verified matching lineage without changing any physical algorithm')
 ast.parse(body);compile(body,'CURRENT_TARGET_INTEGRATION.py','exec');replay(prior,body,steps)
 original_inverse=json.loads((TOTAL/'prepared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json').read_bytes());original=original_inverse['before']['whole_utf8'].encode();replay(original,prior,original_inverse['edits'])
 cumulative=copy.deepcopy(original_inverse);cumulative.update(after=dict(**pin(body),whole_utf8=body.decode()),edits=original_inverse['edits']+steps,physical_gate_rebind=physical_row,actual_execution=None);replay(original,body,cumulative['edits'])
 beforedefs,afterdefs=functions(prior),functions(body);changed={'load_endpoint','prepare_physical_binding'}
 assert all(afterdefs[n]==v for n,v in beforedefs.items()if n not in changed)
 q['helper']=dict(path=STAGE+'/CURRENT_TARGET_INTEGRATION.py',**pin(body));qr=enc(q);original_qinverse=json.loads((TOTAL/'prepared/STATIC_REQUEST_WHOLE_METADATA_INVERSE.json').read_bytes());original_q=original_qinverse['before']['whole_utf8'].encode()
 for key in('files','construction','parser_memo','current_relation','current_endpoint','physical_base'):assert q[key]==json.loads(prior_qraw)[key]
 request_row=dict(path=STAGE+'/CURRENT_STATIC_REQUEST.json',**pin(qr));direct=dict(schema='r54.matching-inspection.shared-retry-whole-source-inverse.v2',before=dict(**pin(prior),whole_utf8=prior.decode()),after=dict(**pin(body),whole_utf8=body.decode()),edits=steps,whole_forward_inverse=True)
 rows=[]
 for n,b in [('CURRENT_TARGET_INTEGRATION.py',body),('CURRENT_STATIC_REQUEST.json',qr),('SHARED_HELPER_WHOLE_SOURCE_INVERSE.json',enc(cumulative)),('STATIC_REQUEST_WHOLE_METADATA_INVERSE.json',enc(metadata_inverse(original_q,qr))),('SHARED_HELPER_V1_V2_WHOLE_INVERSE.json',enc(direct)),('STATIC_REQUEST_V1_V2_WHOLE_INVERSE.json',enc(metadata_inverse(prior_qraw,qr)))]:rows.append(put('prepared/'+n,b))
 out=dict(schema='r54.matching-inspection.shared-static-producer-contract.v2',helper=q['helper'],static_request=request_row,physical_gate=physical_row,current_endpoint=q['current_endpoint'],revision=q['matching_revision'],preserved_whole_functions=sorted(set(beforedefs)-changed),whole_original_helper=pin(original),whole_original_request=pin(original_q),helper_edits=len(cumulative['edits']),direct_v1_v2_edits=len(steps),actual_endpoint_validation=None,model_executed=False,H_executed=False,full_SOURCE_admission=None,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),files=rows)
 print(json.dumps(put('prepared/SHARED_PRODUCER_CONTRACT.json',enc(out)),sort_keys=True))
if __name__=='__main__':main()
