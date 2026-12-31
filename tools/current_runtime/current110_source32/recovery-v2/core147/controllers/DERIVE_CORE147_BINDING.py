"""Derive exact Core147 sources and metadata without models or processes."""
import ast,copy,hashlib,json,zlib
from pathlib import Path
P=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge')
Q=Path('/tmp/heptatorch-source32-ci-recovery-v2')
OUT=Path('/workspace/heptatorch-source32-ci-v2/core147-prepared-v2')
VROOT='/heptatorch/current110-source147-inputs-v1'
UNIT='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(name,raw):return dict(path=VROOT+'/'+name,**pin(raw))
assert not OUT.exists()
original=(P/'original/FULL_SEMANTIC_CORE.original.py').read_bytes()
assert pin(original)==dict(bytes=107634,sha256='7174a00490e977de3eaf843a11a8736f685315379934a49caa3d092c6ee86bc5')
manifest_raw=(Q/'owner-chain-originals/CURRENT_ASSETS.original.json').read_bytes()
assert pin(manifest_raw)==dict(bytes=19203,sha256='7c787a38e0f5e18e1bdc37869e76e20d220e8b996579bde7408384f13b88014c')
manifest=json.loads(manifest_raw);old_manifest=copy.deepcopy(manifest)
getter=(P/'CURRENT_GETTER147_CONTRACT.py').read_bytes();assert pin(getter)==dict(bytes=55543,sha256='ea1ac61cc43275f4e2380ff13ab3b1fd6bdc9af0f293597afb7fa837a72d2016')
owner=(P/'OWNER147_CHAIN_RELATION.py').read_bytes();assert pin(owner)==dict(bytes=39172,sha256='d98197c2408d387354c62c62f0d55d410d3e2e0a31f20aeb21529f87ae4cd4ec')
adj=(P/'ADJOINT_CURRENT147_RELATION.py').read_bytes();assert pin(adj)==dict(bytes=29484,sha256='55cad7150d242386d9306804157b02740eaacf70e6da428455a6850957ed7819')
files={
 'CURRENT_SEMANTIC_VIEW.hepta':Q/'semantic147-actual-v2/CURRENT_SEMANTIC_VIEW.hepta',
 'OWNER147_UNION_SPEC.json':Q/'semantic147-actual-v2/OWNER147_UNION_SPEC.json',
 'COMPLETE_SOURCE_RELATION.json':Q/'semantic147-actual-v2/COMPLETE_SOURCE_RELATION.json',
 'PREVIOUS_PHYSICAL_1cf8.hepta':Q/'original-owner-inputs-v2/OLD_PHYSICAL_1cf8.hepta',
 'COMPLETE_OWNER147_RETURNED.json':Q/'owner147-actual-v2/result/COMPLETE_OWNER147_RETURNED.json',
 'COMPLETE_OWNER147_RETURNED.json.zlib':Q/'owner147-actual-v2/result/COMPLETE_OWNER147_RETURNED.json.zlib',
 'COMPLETE_OWNER134_TO147_DIFFERENCE.json':Q/'owner147-completed-record-v4/COMPLETE_OWNER134_TO147_DIFFERENCE.json'}
raws={n:p.read_bytes()for n,p in files.items()}
expected={
 'CURRENT_SEMANTIC_VIEW.hepta':(15713632,'45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c'),
 'OWNER147_UNION_SPEC.json':(5745332,'e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181'),
 'COMPLETE_SOURCE_RELATION.json':(5854320,'9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f'),
 'PREVIOUS_PHYSICAL_1cf8.hepta':(15711275,'1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'),
 'COMPLETE_OWNER147_RETURNED.json':(3024844,'4aa57ce2667134d1d0265d9474e6fc9b038d320a0de9b142bc318fcf76c83448'),
 'COMPLETE_OWNER147_RETURNED.json.zlib':(334997,'2e17ad914588e5889fe768364afb0ffe04f2ab9ee029f182bd32a49130c50886'),
 'COMPLETE_OWNER134_TO147_DIFFERENCE.json':(184034,'da42717f53b2b27d77bc4d1b37cfa00eedb72ce89a6e08ff1572c431c2abe4b6')}
for n,(length,sha)in expected.items():assert pin(raws[n])==dict(bytes=length,sha256=sha),n
z=zlib.decompressobj();v=z.decompress(raws['COMPLETE_OWNER147_RETURNED.json.zlib'],3024845)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail and v==raws['COMPLETE_OWNER147_RETURNED.json']
diffz=zlib.compress(raws['COMPLETE_OWNER134_TO147_DIFFERENCE.json'],9)
new_layer={
 'relation':row('OWNER147_CHAIN_RELATION.py',owner),
 'semantic':row('CURRENT_SEMANTIC_VIEW.hepta',raws['CURRENT_SEMANTIC_VIEW.hepta']),
 'union':row('OWNER147_UNION_SPEC.json',raws['OWNER147_UNION_SPEC.json']),
 'current':dict(compressed=row('COMPLETE_OWNER147_RETURNED.json.zlib',raws['COMPLETE_OWNER147_RETURNED.json.zlib']),decoded=pin(raws['COMPLETE_OWNER147_RETURNED.json'])),
 'difference':dict(compressed=row('COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib',diffz),decoded=pin(raws['COMPLETE_OWNER134_TO147_DIFFERENCE.json'])),
 'source_relation':row('COMPLETE_SOURCE_RELATION.json',raws['COMPLETE_SOURCE_RELATION.json']),
 'previous_physical':row('PREVIOUS_PHYSICAL_1cf8.hepta',raws['PREVIOUS_PHYSICAL_1cf8.hepta'])}
metadata_steps=[]
def assign(path,value):
 node=manifest
 for k in path[:-1]:node=node[k]
 present=path[-1]in node;old=copy.deepcopy(node.get(path[-1]));before=pin(enc(manifest));node[path[-1]]=copy.deepcopy(value)
 metadata_steps.append(dict(path=path,existed=present,before_value=old,after_value=copy.deepcopy(value),whole_before=before,whole_after=pin(enc(manifest))))
assign(['owner','current147_layer'],new_layer)
assign(['adjoint','relation'],row('ADJOINT_CURRENT147_RELATION.py',adj))
assign(['adjoint','inputs','current_semantic_runtime'],new_layer['semantic'])
assign(['physical_runtime'],dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'))
assign(['physical_expected'],dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64,unit_function_instances=4498))
assign(['source_unit'],UNIT)
assert manifest['owner']['current_layer']==old_manifest['owner']['current_layer']
assert manifest['owner']['current134_layer']==old_manifest['owner']['current134_layer']
assert manifest['owner']['files']==old_manifest['owner']['files']and manifest['client']==old_manifest['client']
assert manifest['resource']==old_manifest['resource']==dict(memory_max_bytes=2147483648,timeout_seconds=180)
assert all(manifest['adjoint']['inputs'][k]==v for k,v in old_manifest['adjoint']['inputs'].items()if k!='current_semantic_runtime')
manifest_final=enc(manifest);source=original;steps=[]
def edit(before,after,label):
 global source
 if isinstance(before,str):before=before.encode()
 if isinstance(after,str):after=after.encode()
 assert source.count(before)==1,(label,source.count(before))
 old=source;source=source.replace(before,after,1)
 assert source.count(after)==1 and source.replace(after,before,1)==old,label
 steps.append(dict(label=label,before_utf8=before.decode(),after_utf8=after.decode(),whole_before=pin(old),whole_after=pin(source)))
def assignment(name,value):
 t=ast.parse(source);matches=[n for n in t.body if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id==name for a in n.targets)];assert len(matches)==1
 old=ast.get_source_segment(source.decode(),matches[0]);edit(old,name+'='+repr(value),'exact '+name+' data binding')
assignment('CURRENT_UNIT',UNIT);assignment('CURRENT_MANIFEST',pin(manifest_final))
assignment('CURRENT_GETTER_CONTRACT_TEXT',getter.decode());assignment('CURRENT_GETTER_CONTRACT_PIN',pin(getter))
edit('need(len(union["functions"])==134 and len(union["new_helpers"])==14,"complete current134 functions and14 helpers")',
 'need(len(union["functions"])==147 and len(union["new_helpers"])==14,"complete current147 functions and14 helpers")','all147 positional function inverses, all14 original helpers')
anchor=' need(layer_inputs["semantic"]==semantic,"complete actual current4470 semantic parameter")'
replacement=''' prior134_layer=layer;prior134_inputs=layer_inputs
 layer=manifest["owner"]["current147_layer"];layer_inputs={}
 need(set(layer)=={"relation","semantic","union","current","difference","source_relation","previous_physical"},"all seven explicit current147 inputs")
 for name in("relation","semantic","union","source_relation","previous_physical"):layer_inputs[name]=read(layer[name]["path"],layer[name])
 for name in("current","difference"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
 need(layer_inputs["semantic"]==semantic,"complete actual current4470 semantic parameter")'''
edit(anchor,replacement,'retain all134 input rows and read current147 explicit layer')
edit('len(union["functions"])==134 and len(union["new_helpers"])==14,"every current4470 definition from complete134plus14 union"',
 'len(union["functions"])==147 and len(union["new_helpers"])==14,"every current4470 definition from complete147plus14 union"','complete current source population')
anchor=' OwnerCurrentRelation=module("_unified134_to132_to130_to_prior70_owner_relation",layer_inputs["relation"],layer["relation"]["path"])'
replacement=''' prior134_union=json.loads(prior134_inputs["union"]);prior134_definitions=apply_dictionary(baseline["definitions"],prior134_union)
 need(len(prior134_union["functions"])==134 and len(prior134_union["new_helpers"])==14 and len(prior134_definitions)==4470
      and prior134_definitions==M.parse_source(prior134_inputs["semantic"])["definitions"],"all original134plus14 complete semantic definitions retained")
 need(layer_inputs["relation"][:len(prior134_inputs["relation"])]==prior134_inputs["relation"],"entire original134 relation retained as exact source prefix")
 OwnerCurrentRelation=module("_current147_to134_to132_to130_to_prior70_owner_relation",layer_inputs["relation"],layer["relation"]["path"])'''
edit(anchor,replacement,'all original134 source and relation retained before current147')
anchor=''' owner_bridge=dict(original_relation_raw=prior130_inputs["relation"],prior130_current_raw=prior130_inputs["current"],prior130_difference_raw=prior130_inputs["difference"],
                   prior130_union_raw=prior130_inputs["union"],prior130_semantic_raw=prior130_inputs["semantic"],current_semantic_raw=semantic,
                   prior130_definitions=prior130_definitions,relation134_raw=layer_inputs["relation134"],relation132_raw=layer_inputs["relation132"])'''
replacement=''' prior134_bridge=dict(original_relation_raw=prior130_inputs["relation"],prior130_current_raw=prior130_inputs["current"],prior130_difference_raw=prior130_inputs["difference"],
                   prior130_union_raw=prior130_inputs["union"],prior130_semantic_raw=prior130_inputs["semantic"],current_semantic_raw=prior134_inputs["semantic"],
                   prior130_definitions=prior130_definitions,relation134_raw=prior134_inputs["relation134"],relation132_raw=prior134_inputs["relation132"])
 owner_bridge=dict(prior134_bridge=prior134_bridge,prior134_current_raw=prior134_inputs["current"],prior134_difference_raw=prior134_inputs["difference"],
                   prior134_union_raw=prior134_inputs["union"],prior134_semantic_raw=prior134_inputs["semantic"],prior134_definitions=prior134_definitions,
                   current_semantic_raw=semantic,current_source_relation_raw=layer_inputs["source_relation"],original_owner134_relation_raw=prior134_inputs["relation"])'''
edit(anchor,replacement,'explicit nested147/134/132/130 full record relation')
anchor=''' getter_binding=GetterRelation.derive_binding(old_current["definitions"],current["definitions"],groups["source82"][RP],semantic,
   fixed["GETTER_SEMANTICS.py"],fixed["component/HIA_PATCH_SPEC.json"],fixed["component/FROZEN_HIA_VM.py"])'''
replacement=''' getter_bridge=dict(previous_current_definitions=prior134_definitions,previous_physical_raw=layer_inputs["previous_physical"],
   previous_semantic_raw=prior134_inputs["semantic"],current_source_relation_raw=layer_inputs["source_relation"],original_contract_raw=getter_controller[:26969])
 getter_binding=GetterRelation.derive_binding_current147(old_current["definitions"],current["definitions"],groups["source82"][RP],semantic,
   fixed["GETTER_SEMANTICS.py"],fixed["component/HIA_PATCH_SPEC.json"],fixed["component/FROZEN_HIA_VM.py"],getter_bridge)'''
edit(anchor,replacement,'explicit actual current getter/copy54 relation and original134 context')
edit('"complete actual reference134-to132-to130-to70 static preparation"','"complete actual reference147-to134-to132-to130-to70 static preparation"','accurate reference relation label')
edit('schema="r54.unified.current134-owner-complete-source-relation.v1"','schema="heptatorch.current110.current147-owner-complete-source-relation.v1"','current source proof schema')
edit('  owner_function_rows=134,owner_helper_rows=14,all_current_physical_helper_owner_ABIs=owner_abi,','  owner_function_rows=147,owner_helper_rows=14,all_current_physical_helper_owner_ABIs=owner_abi,','accurate current147 source population')
edit('current_getter_proof=binding["GetterRelation"].verify(binding["getter_binding"],fixed["component/FROZEN_HIA_VM.py"],getter)',
 'current_getter_proof=binding["GetterRelation"].verify_current147(binding["getter_binding"],fixed["component/FROZEN_HIA_VM.py"],getter)','execute all original and current getter predicates')
for a,b in(('CURRENT_OWNER134_COMPLETE_SOURCE_SPEC_RELATION.json.zlib','CURRENT_OWNER147_COMPLETE_SOURCE_SPEC_RELATION.json.zlib'),
 ('CURRENT_OWNER134_TO_E09_COMPLETE_RELATION.json.zlib','CURRENT_OWNER147_TO_E09_COMPLETE_RELATION.json.zlib'),
 ('CURRENT_OWNER134_COMPOSED_SPEC.json','CURRENT_OWNER147_COMPOSED_SPEC.json')):edit(a,b,'new output file '+b)
edit('schema="r54.unified.complete-original-owner-current134-prior130-prior70-e09-relation.v1"',
 'schema="heptatorch.current110.complete-original-owner-current147-prior134-prior130-prior70-e09-relation.v1"','complete actual Owner chain output schema')
edit('current134_to_prior70=current134_proof,prior70_to_e09=prior70_proof,','current147_to_prior70=current134_proof,prior70_to_e09=prior70_proof,','accurate complete147 proof field; original variable result retained')
edit('  owner_function_rows=134,owner_helper_rows=14,root_component=context["root_component"],','  owner_function_rows=147,owner_helper_rows=14,root_component=context["root_component"],','accurate final147 population')
edit('Historical e09, prior47 and original130 complete relations retained; current134+14 reconstructs all4470 semantic definitions.',
 'Historical e09, prior47 and original130/132/134 complete relations retained; current147+14 reconstructs all4470 semantic definitions.',
 'accurate complete current147 relation scope without changing any predicate')
edit('current_helper_bounded_contract_explicit=True),',
 'current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False),','explicit extra getter scope without changing original4640/3')
ast.parse(source)
replay=source
for step in reversed(steps):
 assert pin(replay)==step['whole_after']and replay.count(step['after_utf8'].encode())==1
 replay=replay.replace(step['after_utf8'].encode(),step['before_utf8'].encode(),1);assert pin(replay)==step['whole_before']
assert replay==original
replay=copy.deepcopy(manifest)
for step in reversed(metadata_steps):
 assert pin(enc(replay))==step['whole_after'];n=replay
 for k in step['path'][:-1]:n=n[k]
 assert n[step['path'][-1]]==step['after_value']
 if step['existed']:n[step['path'][-1]]=step['before_value']
 else:del n[step['path'][-1]]
 assert pin(enc(replay))==step['whole_before']
assert enc(replay)==manifest_raw
old_tree=ast.parse(original);new_tree=ast.parse(source)
def definitions(tree,raw):return{n.name:ast.get_source_segment(raw.decode(),n).encode()for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a=definitions(old_tree,original);b=definitions(new_tree,source);assert set(a)==set(b)
changed=sorted(n for n in a if a[n]!=b[n]);assert changed==['_verify','bind_current','positioned_union_inverse','three_original_groups'],changed
preserved=[dict(name=n,**pin(a[n]))for n in a if a[n]==b[n]]
OUT.mkdir(parents=True)
payloads={'FULL_SEMANTIC_CORE_CURRENT.py':source,'CURRENT_ASSETS.json':manifest_final,
 'CORE_WHOLE_SOURCE_INVERSE.json':enc(dict(before=dict(pin(original),whole_utf8=original.decode()),after=dict(pin(source),whole_utf8=source.decode()),edits=steps,whole_forward_inverse=True)),
 'MANIFEST_WHOLE_INVERSE.json':enc(dict(before=dict(pin(manifest_raw),whole_utf8=manifest_raw.decode()),after=dict(pin(manifest_final),whole_utf8=manifest_final.decode()),edits=metadata_steps,whole_forward_inverse=True)),
 'COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib':diffz,
 'DERIVATION_REPORT.json':enc(dict(status='PREPARED_CURRENT147_CORE_ONLY',original_core=pin(original),current_core=pin(source),manifest=pin(manifest_final),source_edits=len(steps),manifest_edits=len(metadata_steps),changed_functions=changed,all_other_complete_functions=preserved,
  original_GraphTask_and_ThreeGroupTask_complete_classes_unchanged=True,all_original_population_and_result_comparisons_preserved=True,
  original_client_layer_unchanged=True,all_owner134_130_70_layers_retained=True,original_resource=manifest['resource'],
  full_SOURCE_admission=None,original32_admission=None,Core_bind_current_executed=False,model_executed=False))}
for name,raw in payloads.items():
 with(OUT/name).open('xb')as f:f.write(raw)
 assert(OUT/name).read_bytes()==raw
asset_sources=[dict(role=n,virtual=row(n,raw),local_path=str(files[n]))for n,raw in raws.items()]
asset_sources.extend([dict(role='OWNER147_CHAIN_RELATION.py',virtual=row('OWNER147_CHAIN_RELATION.py',owner),local_path=str(P/'OWNER147_CHAIN_RELATION.py')),
 dict(role='ADJOINT_CURRENT147_RELATION.py',virtual=row('ADJOINT_CURRENT147_RELATION.py',adj),local_path=str(P/'ADJOINT_CURRENT147_RELATION.py')),
 dict(role='COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib',virtual=row('COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib',diffz),local_path=str(OUT/'COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib'))])
(OUT/'EXACT_NEW_ASSET_ROWS.json').write_bytes(enc(dict(source_unit=UNIT,rows=asset_sources,materialized_on_H=False,full_SOURCE_admission=None)))
print(json.dumps(dict(output=str(OUT),current_core=pin(source),manifest=pin(manifest_final),source_edits=len(steps),manifest_edits=len(metadata_steps),whole_unchanged_functions=len(preserved),full_SOURCE_admission=None)))
