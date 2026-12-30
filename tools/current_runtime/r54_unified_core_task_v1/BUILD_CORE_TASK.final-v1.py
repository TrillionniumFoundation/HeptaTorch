"""Build the exact unified Owner134 Core/Task after a frozen client manifest.

Only source transformation and AST checks run here. All original model bodies,
populations, SOURCE limits and child lifecycle code remain in the produced code.
"""
import ast,copy,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
UNIT='heptatorch-r47-c188-r54-unified-matching-copy-phase64-source-v1-followupv2.service'
COUNTS=dict(functions=4470,blocks=44359,instructions=211317,external_calls=26477,unit_count=64,unit_function_instances=4498)
RUNTIME=dict(bytes=15711275,sha256='1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755')
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def func(raw,name):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(nodes)==1,'one full function '+name);return ast.get_source_segment(text,nodes[0])
def class_method(raw,classname,name):
 text=raw.decode();classes=[n for n in ast.parse(text).body if isinstance(n,ast.ClassDef)and n.name==classname]
 need(len(classes)==1,'one complete Task class');nodes=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(nodes)==1,'one full Task method '+name);return ast.get_source_segment(text,nodes[0])
def once(text,a,b):
 need(text.count(a)==1,'one entire Core edit preimage '+a[:100]);return text.replace(a,b,1)
def change(value,a,b,steps):
 a=a.encode()if type(a)is str else a;b=b.encode()if type(b)is str else b
 need(value.count(a)==1,'unique entire source derivation preimage')
 at=value.index(a);result=value[:at]+b+value[at+len(a):]
 steps.append(dict(offset=at,before=a.decode(),after=b.decode(),input=pin(value),output=pin(result)));return result
def inverse(before,after,steps):
 value=after
 for e in reversed(steps):
  a=e['before'].encode();b=e['after'].encode();need(pin(value)==e['output']and value[e['offset']:e['offset']+len(b)]==b,'entire inverse source stage')
  value=value[:e['offset']]+a+value[e['offset']+len(b):];need(pin(value)==e['input'],'entire inverse source identity')
 need(value==before,'entire original source restored')
 return dict(schema='r54.unified.complete-core-task-source-inverse.v1',before=dict(text=before.decode(),**pin(before)),after=dict(text=after.decode(),**pin(after)),edits=steps,whole_forward_inverse=True)
def asset_rows(value):
 rows={}
 def walk(v):
  if type(v)is dict:
   if {'path','bytes','sha256'}<=set(v):
    row={k:v[k]for k in('path','bytes','sha256')};need(row['path']not in rows or rows[row['path']]==row,'one exact current manifest row');rows[row['path']]=row
   for x in v.values():walk(x)
  elif type(v)is list:
   for x in v:walk(x)
 walk(value);return rows
def build(client_manifest_raw):
 original_core=(D/'inputs/CORE.original.py').read_bytes();original_task=(D/'inputs/TASK.original.py').read_bytes();original_assets=(D/'inputs/ASSETS.original.json').read_bytes()
 need(pin(original_core)==dict(bytes=105232,sha256='4968f4edbda86cd9d0309dae1a8deeddbf37c613a8126600d84452488e1e9161'),'whole actual matching SOURCEv5 Core')
 need(pin(original_task)==dict(bytes=39880,sha256='840c69a4552da7837a73e0bec4467bf6ca934336b62d86a5bf3881d57d88fde5'),'whole actual matching SOURCEv5 Task')
 need(pin(original_assets)==dict(bytes=15573,sha256='f88679a020f63b8c659725c44e2b68b938b107fed1aaa52b441cbfc56bf06f63'),'whole original asset declaration')
 original=json.loads(original_assets);manifest=json.loads(client_manifest_raw)
 need(enc(manifest)==client_manifest_raw,'whole canonical supplied client manifest')
 need(set(manifest)==set(original)and manifest['schema']==original['schema'],'all original five-group manifest fields')
 need(manifest['owner']==original['owner']and manifest['adjoint']==original['adjoint'],'Owner and Adjoint original fixed inputs are supplied unchanged')
 need(manifest['resource']==original['resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648),'original whole SOURCE180s2GiB resource')
 need(manifest['source_unit']==UNIT and manifest['physical_expected']==COUNTS and manifest['physical_runtime']==RUNTIME,'one explicit unified physical endpoint and unit')
 need(manifest['full_SOURCE_admission']is None and manifest['preparation_state']=='PREPARED_INPUTS_ONLY','unqualified full-model preparation only')
 layer_raw=(D/'prepared/OWNER134_ASSET_LAYER.json').read_bytes();adj_raw=(D/'prepared/ADJOINT_ASSET_BINDING.json').read_bytes()
 need(pin(layer_raw)==dict(bytes=2760,sha256='d3ed88c402219fa5b255123aaa0ee36c9206d722479e30c10ac2f19f52a5ea05'),'whole frozen seven-asset Owner134 layer')
 need(pin(adj_raw)==dict(bytes=597,sha256='530d56890c09fc9c40ae645f1af50e825b856a64be713a5f58f32b0163ad1373'),'whole frozen Adjoint binding')
 layer=json.loads(layer_raw);adj=json.loads(adj_raw)
 need(set(layer)=={'semantic','union','current','difference','relation','relation134','relation132'},'seven fixed actual Owner134 assets')
 before_manifest=copy.deepcopy(manifest)
 manifest['owner']['current134_layer']=layer
 manifest['adjoint']['relation']=adj['relation'];manifest['adjoint']['inputs']['current_semantic_runtime']=adj['current_semantic_runtime']
 manifest_raw=enc(manifest);manifest_pin=pin(manifest_raw)
 metadata_edits=[dict(path=['owner','current134_layer'],before_exists=False,after=copy.deepcopy(layer)),
  dict(path=['adjoint','relation'],before_exists=True,before=before_manifest['adjoint']['relation'],after=adj['relation']),
  dict(path=['adjoint','inputs','current_semantic_runtime'],before_exists=True,before=before_manifest['adjoint']['inputs']['current_semantic_runtime'],after=adj['current_semantic_runtime'])]
 replay=copy.deepcopy(before_manifest)
 for e in metadata_edits:
  cursor=replay
  for key in e['path'][:-1]:cursor=cursor[key]
  key=e['path'][-1]
  if e['before_exists']:need(cursor[key]==e['before'],'whole manifest forward original value')
  else:need(key not in cursor,'new manifest role was originally absent')
  cursor[key]=copy.deepcopy(e['after'])
 need(enc(replay)==manifest_raw,'whole manifest forward reconstruction')
 restored=copy.deepcopy(manifest)
 for e in reversed(metadata_edits):
  cursor=restored
  for key in e['path'][:-1]:cursor=cursor[key]
  key=e['path'][-1];need(cursor[key]==e['after'],'whole manifest inverse current value')
  if e['before_exists']:cursor[key]=copy.deepcopy(e['before'])
  else:del cursor[key]
 need(enc(restored)==client_manifest_raw,'whole supplied five-group manifest recovered')
 manifest_inverse=enc(dict(schema='r54.unified.owner-adjoint-manifest-full-inverse.v1',before=dict(text=client_manifest_raw.decode(),**pin(client_manifest_raw)),after=dict(text=manifest_raw.decode(),**manifest_pin),edits=metadata_edits,whole_forward_inverse=True))
 core=original_core;core_steps=[]
 old=func(core,'positioned_union_inverse');new=once(old,'len(union["functions"])==130','len(union["functions"])==134');new=once(new,'complete current130 functions and14 helpers','complete current134 functions and14 helpers')
 core=change(core,old,new,core_steps)
 old=func(core,'bind_current');new=old
 start=' layer=manifest["owner"]["current_layer"];layer_inputs={}'
 end=' inverse=positioned_union_inverse(semantic,union,owner_base)'
 a=new[new.index(start):new.index(end)]
 b='''  prior130_layer=manifest["owner"]["current_layer"];prior130_inputs={}
  need(set(prior130_layer)=={"relation","semantic","union","current","difference"},"all five original130 assets retained")
  for name in("relation","semantic","union"):prior130_inputs[name]=read(prior130_layer[name]["path"],prior130_layer[name])
  for name in("current","difference"):prior130_inputs[name]=current_decode(read(prior130_layer[name]["compressed"]["path"],prior130_layer[name]["compressed"]),prior130_layer[name]["decoded"])
  layer=manifest["owner"]["current134_layer"];layer_inputs={}
  need(set(layer)=={"relation","semantic","union","current","difference","relation134","relation132"},"all seven current134 assets")
  for name in("relation","semantic","union"):layer_inputs[name]=read(layer[name]["path"],layer[name])
  for name in("current","difference","relation134","relation132"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
  need(layer_inputs["semantic"]==semantic,"complete actual current4470 semantic parameter")
  union=json.loads(layer_inputs["union"]);prior_union=json.loads(inputs["union"]);baseline=M.parse_source(owner_base);current=M.parse_source(semantic);prior47=M.parse_source(inputs["semantic"])
  need(len(baseline["definitions"])==4456 and len(prior47["definitions"])==4461 and len(current["definitions"])==4470
       and pin(owner_base)==ident(union["parent_runtime"])==ident(prior_union["parent_runtime"]),"complete original4456/prior4461/current4470 populations")
  need(apply_dictionary(baseline["definitions"],prior_union)==prior47["definitions"]and len(prior_union["functions"])==70 and len(prior_union["new_helpers"])==5,"all prior70plus5 definitions reconstructed")
  need(apply_dictionary(baseline["definitions"],union)==current["definitions"]and len(union["functions"])==134 and len(union["new_helpers"])==14,"every current4470 definition from complete134plus14 union")
  prior130_union=json.loads(prior130_inputs["union"]);prior130_definitions=apply_dictionary(baseline["definitions"],prior130_union)
  need(len(prior130_union["functions"])==130 and len(prior130_union["new_helpers"])==14 and len(prior130_definitions)==4470,"entire original130plus14 source composition retained")
  need(layer_inputs["relation"][:len(prior130_inputs["relation"])]==prior130_inputs["relation"],"whole original130 relation preserved as the new source prefix")
  OwnerCurrentRelation=module("_unified134_to132_to130_to_prior70_owner_relation",layer_inputs["relation"],layer["relation"]["path"])
  owner_bridge=dict(original_relation_raw=prior130_inputs["relation"],prior130_current_raw=prior130_inputs["current"],prior130_difference_raw=prior130_inputs["difference"],
                    prior130_union_raw=prior130_inputs["union"],prior130_semantic_raw=prior130_inputs["semantic"],current_semantic_raw=semantic,
                    prior130_definitions=prior130_definitions,relation134_raw=layer_inputs["relation134"],relation132_raw=layer_inputs["relation132"])
'''
 b='\n'.join(line[1:] if line else line for line in b.split('\n'))
 new=once(new,a,b)
 anchor=' owner_inputs={name:current_decode(inputs[name],manifest["owner"]["decoded"][name])for name in("current","old","difference")}'
 new=once(new,anchor,anchor+'''
 reference70,reference_bridge_proof=OwnerCurrentRelation.verify(json.loads(layer_inputs["current"]),layer_inputs["current"],owner_inputs["current"],layer_inputs["difference"],
  layer_inputs["union"],inputs["union"],prior47["definitions"],current["definitions"],owner_bridge)
 need(enc(reference70)==owner_inputs["current"],"complete actual reference134-to132-to130-to70 static preparation")
 reference_bridge_summary=dict(complete_proof=pin(enc(reference_bridge_proof)),all_actual_reference_records_reverified=True,model_executed=False,fresh_original_model_call_still_required=True)
 del reference70,reference_bridge_proof''')
 new=once(new,'schema="r54.c8fd.current130-owner-complete-source-relation.v1"','schema="r54.unified.current134-owner-complete-source-relation.v1"')
 new=once(new,'owner_function_rows=130,owner_helper_rows=14','owner_function_rows=134,owner_helper_rows=14')
 new=once(new,'  source_qualification_requires_parent_full_projection=True)','  original_current130_spec=dict(pin(prior130_inputs["union"]),whole_utf8=prior130_inputs["union"].decode()),\n  complete_actual_reference_bridge_preparation=reference_bridge_summary,\n  source_qualification_requires_parent_full_projection=True)')
 new=once(new,'OwnerCurrentRelation=OwnerCurrentRelation,prior47_groups=prior_groups,','OwnerCurrentRelation=OwnerCurrentRelation,owner_bridge=owner_bridge,prior47_groups=prior_groups,')
 core=change(core,old,new,core_steps)
 old=func(core,'graph_current_request_baseline');new=old
 graph_module_edits=[
  ('dict(bytes=199341,sha256="71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d")',
   'dict(bytes=199374,sha256="05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd")'),
  ('dict(bytes=144255,sha256="5480278d302e9da620b98a2591d6d33a3cdda94cc155dd1aac7e38fb428bdd87")',
   'dict(bytes=144288,sha256="c7644a29ee40a6c1fff9fbc4bfb51629f898cfb1b5534ac6c4989169f14b8a9a")')]
 for old_pin,new_pin in graph_module_edits:new=once(new,old_pin,new_pin)
 restored_graph=new
 for old_pin,new_pin in reversed(graph_module_edits):restored_graph=once(restored_graph,new_pin,old_pin)
 need(restored_graph==old,'whole graph request relation restored by two module identities only')
 core=change(core,old,new,core_steps)
 old=func(core,'_verify');new=old
 new=once(new,'binding["union_raw"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],binding["current"]["definitions"])','binding["union_raw"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],binding["current"]["definitions"],binding["owner_bridge"])')
 need(new.count('current130_proof')==2,'exact original private proof variable uses');new=new.replace('current130_proof','current134_proof')
 new=once(new,'schema="r54.c8fd.complete-original-owner-current130-prior70-e09-relation.v1"','schema="r54.unified.complete-original-owner-current134-prior130-prior70-e09-relation.v1"')
 new=once(new,'current130_to_prior70=current134_proof','current134_to_prior70=current134_proof')
 for name in('CURRENT_OWNER130_COMPLETE_SOURCE_SPEC_RELATION.json.zlib','CURRENT_OWNER130_TO_E09_COMPLETE_RELATION.json.zlib','CURRENT_OWNER130_COMPOSED_SPEC.json'):
  new=once(new,name,name.replace('OWNER130','OWNER134'))
 new=once(new,'owner_function_rows=130,owner_helper_rows=14','owner_function_rows=134,owner_helper_rows=14')
 new=once(new,'Historical e09 and prior47 complete relations retained; current130+14 reconstructs all4470 semantic definitions.','Historical e09, prior47 and original130 complete relations retained; current134+14 reconstructs all4470 semantic definitions.')
 core=change(core,old,new,core_steps)
 old_unit='heptatorch-r47-c188-r54-matching-inspection-source-v5-followupv2.service'
 core=change(core,'CURRENT_UNIT='+json.dumps(old_unit),'CURRENT_UNIT='+json.dumps(UNIT),core_steps)
 old_manifest='{"bytes":15573,"sha256":"f88679a020f63b8c659725c44e2b68b938b107fed1aaa52b441cbfc56bf06f63"}'
 core=change(core,'CURRENT_MANIFEST='+old_manifest,'CURRENT_MANIFEST='+json.dumps(manifest_pin,separators=(',',':')),core_steps)
 task=original_task;task_steps=[]
 task_guards=[l for l in task.decode().splitlines()if 'core["owner_function_rows"]==130'in l]
 need(len(task_guards)==2,'both original Core admission and terminal Owner row guards')
 for line in task_guards:
  task=change(task,line,once(line,'core["owner_function_rows"]==130','core["owner_function_rows"]==134'),task_steps)
 task=change(task,'UNIT='+json.dumps(old_unit),'UNIT='+json.dumps(UNIT),task_steps)
 task=change(task,'CURRENT_MANIFEST='+old_manifest,'CURRENT_MANIFEST='+json.dumps(manifest_pin,separators=(',',':')),task_steps)
 ast.parse(core);ast.parse(task)
 for n in ast.parse(original_core).body:
  if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name not in('positioned_union_inverse','bind_current','graph_current_request_baseline','_verify'):
   before=ast.get_source_segment(original_core.decode(),n);matches=[q for q in ast.parse(core).body if isinstance(q,type(n))and q.name==n.name]
   need(len(matches)==1 and ast.get_source_segment(core.decode(),matches[0])==before,'entire unchanged Core function/class '+n.name)
 resource_expression='dict(timeout_seconds=180,memory_max_bytes=2147483648)'
 need(core.count(resource_expression.encode())==original_core.count(resource_expression.encode()),'all original Core180s2GiB resource predicates retained')
 old_resource=[ast.get_source_segment(original_task.decode(),n)for n in ast.parse(original_task).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='RESOURCE'for t in n.targets)]
 new_resource=[ast.get_source_segment(task.decode(),n)for n in ast.parse(task).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='RESOURCE'for t in n.targets)]
 need(len(old_resource)==1 and new_resource==old_resource,'entire original Task resource assignment unchanged')
 need(class_method(original_task,'CoreGroupTask','collection_plan')==class_method(task,'CoreGroupTask','collection_plan'),'entire original77 roles and85 base-role collection method unchanged')
 original_rows=asset_rows(json.loads(client_manifest_raw));new_rows=asset_rows(manifest)
 removed=[original_rows[p]for p in sorted(set(original_rows)-set(new_rows))];added=[new_rows[p]for p in sorted(set(new_rows)-set(original_rows))]
 fact=dict(schema='r54.unified.complete-core-task-producer.v1',original_core=pin(original_core),current_core=pin(core),original_task=pin(original_task),current_task=pin(task),input_client_manifest=pin(client_manifest_raw),current_manifest=manifest_pin,source_unit=UNIT,physical_runtime=RUNTIME,physical_expected=COUNTS,owner_function_rows=134,owner_helper_rows=14,all_original130_assets_retained=True,original633_Owner_relation_required_for_reference_and_fresh_calls=True,Owner134_reference_preparation_is_not_model_execution=True,original_full_Owner_callable_statement_unchanged=b'OM.verify(owner_base,binding["union_raw"],fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])'in core,original_three_groups_whole_bytes_unchanged=func(original_core,'three_original_groups')==func(core,'three_original_groups'),original77_collection_roles_unchanged=True,original85_base_role_count_unchanged=True,graph_full_module_pin_edits=[dict(before=a,after=b)for a,b in graph_module_edits],original_graph_request_relation_restored_by_two_module_pins=True,original_graph_task_whole_bytes_unchanged=ast.get_source_segment(original_core.decode(),next(n for n in ast.parse(original_core).body if isinstance(n,ast.ClassDef)and n.name=='GraphTask'))==ast.get_source_segment(core.decode(),next(n for n in ast.parse(core).body if isinstance(n,ast.ClassDef)and n.name=='GraphTask')),complete_current_asset_rows=[new_rows[p]for p in sorted(new_rows)],current_asset_count=len(new_rows),current_asset_bytes=sum(r['bytes']for r in new_rows.values()),current_collection_role_count=85+len(new_rows),asset_rows_removed=removed,asset_rows_added=added,source_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),full_SOURCE_admission=None,H_process_executed=False)
 return dict(core=core,task=task,manifest=manifest_raw,core_inverse=enc(inverse(original_core,core,core_steps)),task_inverse=enc(inverse(original_task,task,task_steps)),manifest_inverse=manifest_inverse,fact=enc(fact))
def main(manifest_path,output):
 output=Path(output);raw=Path(manifest_path).read_bytes();built=build(raw);output.mkdir(parents=False,exist_ok=False)
 names=dict(core='FULL_SEMANTIC_CORE_CURRENT.py',task='CORE_GROUP_TASK_CURRENT.py',manifest='CURRENT_ASSETS.json',core_inverse='WHOLE_CORE_INVERSE.json',task_inverse='WHOLE_TASK_INVERSE.json',manifest_inverse='WHOLE_MANIFEST_INVERSE.json',fact='PRODUCER_CONTRACT.json')
 rows=[]
 for key,b in built.items():
  p=output/names[key]
  with p.open('xb')as f:f.write(b)
  need(p.read_bytes()==b,'complete source output readback');rows.append(dict(path=str(p),**pin(b)))
 print(json.dumps(dict(files=rows,actual_SOURCE_executed=False),sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:])
