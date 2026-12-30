"""Append explicit matching input binding; retain every original physical gate byte."""
import ast,hashlib,json,os,types
from pathlib import Path
HERE=Path(__file__).parent
QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind/prepared')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r54-matching-inspection-source-controls-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def main():
 old=(HERE/'inputs/ORIGINAL_CURRENT_PHYSICAL_GATE.py').read_bytes();assert pin(old)==dict(bytes=31568,sha256='abdde281c4779e30531efc486724fc40c9b1d5c84569ab929050fac58959cf67')
 query=(QUERY/'query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py').read_bytes();assert pin(query)==dict(bytes=62906,sha256='f5589115febfefc8c512e46478988809eb95b1d3d1323b34477f9d1c8a2d19b4')
 node=next(n for n in ast.parse(query).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K')
 K=json.loads(ast.literal_eval(node.value.args[0]))
 const=dict(endpoint={k:K[k]for k in('source_index','original_index','member_path_map')},derivation=K['current_composition'],tensor_before=K['matching_client_before'],tensor_after=K['matching_client_after'],tensor_inverse=K['matching_patch_inverse'],tensor_manifest=K['matching_patch_manifest'])
 addition=b'\nMATCHING_BINDING_K=json.loads('+repr(json.dumps(const,sort_keys=True,separators=(',',':'))).encode()+b')\n'+(HERE/'MATCHING_PHYSICAL_BINDING.py.txt').read_bytes()
 after=old+addition;ast.parse(after);compile(after,'CURRENT_PHYSICAL_GATE.py','exec')
 assert after[:len(old)]==old and after[len(old):]==addition
 def defs(raw):
  return [(n.name,b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno]))for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
 before_defs=defs(old);after_defs=defs(after);assert after_defs[:len(before_defs)]==before_defs
 assert [name for name,body in after_defs[len(before_defs):]]==['matching_binding_inputs','bind_c8fd_current']
 inverse=dict(schema='r54.matching-inspection.physical-gate-whole-additive-inverse.v2',before=dict(path=H+'/R54_C8FD_CURRENT_PHYSICAL_GATE.v1.py',**pin(old),whole_utf8=old.decode()),after=dict(path=STAGE+'/CURRENT_PHYSICAL_GATE.py',**pin(after),whole_utf8=after.decode()),append_utf8=addition.decode(),edits=[dict(input=pin(old),output=pin(after),before_utf8=old.decode(),after_utf8=after.decode(),reason='retain the complete original physical implementation and separately bind exact matching110 inputs')],all_original_physical_definitions_byte_equal=True,original_bind_reexecuted_only_on_original_canonical_bytes=True,all_original64_14_4470_SSA_CFG_ABI_DAG_algorithms_unchanged=True,original_budget_unchanged=True,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 v=old
 for e in inverse['edits']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(v)==e['input']and v.count(a)==1;v=v.replace(a,b,1);assert pin(v)==e['output']
 assert v==after
 for e in reversed(inverse['edits']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(v)==e['output']and v.count(b)==1;v=v.replace(b,a,1);assert pin(v)==e['input']
 assert v==old
 for n,b in [('prepared/CURRENT_PHYSICAL_GATE.py',after),('prepared/PHYSICAL_GATE_WHOLE_INVERSE.json',enc(inverse))]:put(n,b)
 proof=dict(schema='r54.matching-inspection.physical-gate-source-preservation.v2',original=pin(old),current=pin(after),entire_original_prefix_retained=True,original_definitions=[dict(name=n,**pin(b))for n,b in before_defs],added_definitions=[dict(name=n,**pin(b))for n,b in after_defs[len(before_defs):]],constants=const,full_source_forward_inverse=True,physical_gate_executed=False,old_canonical_binding_executed=False,matching_binding_executed=False,model_executed=False,H_executed=False,full_SOURCE_admission=None)
 put('prepared/PHYSICAL_GATE_SOURCE_PRESERVATION.json',enc(proof));print(json.dumps(dict(current=pin(after),inverse=pin(enc(inverse)),definitions=len(before_defs)),sort_keys=True))
if __name__=='__main__':main()
