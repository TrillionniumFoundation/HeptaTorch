"""Prepare fixed source relations; this script never invokes a model or H."""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(name,b):
 p=D/'prepared'/name
 if p.exists():assert p.read_bytes()==b,name
 else:p.write_bytes(b)
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def derive(name,before,edits):
 value=before;steps=[]
 for a,b in edits:
  assert value.count(a)==1,(name,a[:100],value.count(a));offset=value.index(a);after=value[:offset]+b+value[offset+len(a):]
  steps.append(dict(offset=offset,before=a.decode(),after=b.decode(),input=pin(value),output=pin(after)));value=after
 after=value
 for e in reversed(steps):
  a=e['before'].encode();b=e['after'].encode();assert pin(value)==e['output']and value[e['offset']:e['offset']+len(b)]==b
  value=value[:e['offset']]+a+value[e['offset']+len(b):];assert pin(value)==e['input']
 assert value==before
 ast.parse(after)
 out=put(name,after);inv=put('WHOLE_'+name.removesuffix('.py')+'_INVERSE.json',enc(dict(schema='r54.unified.complete-source-relation-inverse.v1',before=dict(text=before.decode(),**pin(before)),after=dict(text=after.decode(),**pin(after)),edits=steps,whole_forward_inverse=True)))
 return out,inv,after
owner=(D/'inputs/OWNER130_RELATION.original.py').read_bytes()
assert pin(owner)==dict(bytes=10812,sha256='1992482f3994434dd325f9a2daaf2e9463f93771060eebf9ecb8a12830ac77c8')
addition=(D/'OWNER134_RELATION_ADDITION.py.txt').read_bytes()
owner_row,owner_inverse,owner_new=derive('OWNER134_CHAIN_RELATION.py',owner,[(owner,owner+addition)])
assert owner_new[:len(owner)]==owner
adj=(D/'inputs/ADJOINT_CURRENT_RELATION.original.py').read_bytes()
assert pin(adj)==dict(bytes=29468,sha256='d6cd3582469e6c3812c21cf71a5fce39cb4a31bd857b8087e5a019df8734747e')
a=b'CURRENT_SEMANTIC = dict(bytes=15728856, sha256="901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998")'
b=b'CURRENT_SEMANTIC = dict(bytes=15727498, sha256="d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12")'
adj_row,adj_inverse,adj_new=derive('ADJOINT_CURRENT_RELATION.py',adj,[(a,b),(b'r54.c8fd.current-adjoint-scalar.complete-source-relation.v1',b'r54.unified.copy-phase64.current-adjoint-scalar.complete-source-relation.v1')])
old_nodes={n.name:ast.get_source_segment(adj.decode(),n)for n in ast.parse(adj).body if isinstance(n,ast.FunctionDef)}
new_nodes={n.name:ast.get_source_segment(adj_new.decode(),n)for n in ast.parse(adj_new).body if isinstance(n,ast.FunctionDef)}
assert set(old_nodes)==set(new_nodes)
for n in old_nodes:
 expected=old_nodes[n].replace('r54.c8fd.current-adjoint-scalar.complete-source-relation.v1','r54.unified.copy-phase64.current-adjoint-scalar.complete-source-relation.v1')if n=='prepare'else old_nodes[n]
 assert new_nodes[n]==expected,n
owner_report=json.loads(Path('/workspace/scratch/d5c0a953b5f8/precision-copy-phase64-semantic-v1/owner-actual-v1/REPORT.json').read_bytes())
old_report=json.loads(Path('/workspace/scratch/d5c0a953b5f8/precision-semantic-recovery-v1/owner-actual-v1/REPORT.json').read_bytes())
semantic=dict(path=H+'/r54-smallint-copy-phase64-semantic-construction-v1/CURRENT_SEMANTIC_VIEW.hepta',bytes=15727498,sha256='d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12')
union=dict(path=H+'/r54-smallint-copy-phase64-semantic-construction-v1/OWNER_CURRENT_UNION_SPEC.json',bytes=4894889,sha256='d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d')
def remote(row,name):return dict(path=H+'/r54-unified-owner134-relation-controls-v1/'+name,bytes=row['bytes'],sha256=row['sha256'])
layer=dict(semantic=semantic,union=union,current=owner_report['current_owner'],difference=owner_report['complete_difference'],relation=remote(owner_row,'OWNER134_CHAIN_RELATION.py'),relation134=owner_report['current134_to_prior132_relation'],relation132=old_report['current132_to_prior130_relation'])
put('OWNER134_ASSET_LAYER.json',enc(layer))
put('ADJOINT_ASSET_BINDING.json',enc(dict(relation=remote(adj_row,'ADJOINT_CURRENT_RELATION.py'),current_semantic_runtime=semantic)))
checks=dict(schema='r54.unified.owner-adjoint-prepared-interface.v1',status='PREPARED_EXACT_SOURCE_BINDINGS_ONLY',owner_original_relation=pin(owner),owner_complete_original10812_prefix_unchanged=True,owner_original633_comparison_callable_unchanged=True,owner_extension=owner_row,owner_inverse=owner_inverse,adjoint_original=pin(adj),adjoint=adj_row,adjoint_inverse=adj_inverse,adjoint_all_functions_present=True,adjoint_only_changed_function='prepare output schema string',adjoint_original_normalize_and17_negatives_byte_equal=True,original_populations=dict(owner='complete original model and991 fixtures',adjoint_controls=1115,adjoint_legacy_traces=745,adjoint_original_mutants=5,adjoint_relation_negatives=17),owner_new_fixed_asset_count=7,actual_whole_owner_bridge_and_original633_not_yet_executed=True,actual_adjoint1115_not_yet_executed=True,full_SOURCE_admission=None,H_process_executed=False)
put('PREPARED_RELATION_CHECK.json',enc(checks));print(json.dumps(dict(owner=owner_row,adjoint=adj_row,owner_assets=7,ready_for_SOURCE=False),sort_keys=True))
