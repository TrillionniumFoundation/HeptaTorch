import ast,hashlib,json
from pathlib import Path
P=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge')
O=Path('/workspace/heptatorch-source32-ci-v2/core147-prepared-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
original=(P/'original/CORE_GROUP_TASK.original.py').read_bytes()
assert pin(original)==dict(bytes=39890,sha256='1b84851ec5744f09f4fd310d68ddcfaffd06908444c1f62b6a02d3f15a3f43ed')
manifest_raw=(O/'CURRENT_ASSETS.json').read_bytes();manifest=json.loads(manifest_raw)
getter=(P/'CURRENT_GETTER147_CONTRACT.py').read_bytes();model=(P/'original/GETTER_SEMANTICS.original.py').read_bytes()
for a,b in((b'"scanad3845_chain":int(m==1)',b'"gradient_query_state_r53_v1":int(m==1)'),(b'10360:b,0:e};saved=dict(mem)',b'10360:b,10040:0,0:e};saved=dict(mem)')):
 assert model.count(a)==1;model=model.replace(a,b,1)
assert model==Path('/dev/shm/heptatorch-source32-getter-v1/probe-v1/CURRENT_MODEL.py').read_bytes()
source=original;steps=[]
def edit(a,b,label):
 global source
 if isinstance(a,str):a=a.encode()
 if isinstance(b,str):b=b.encode()
 assert source.count(a)==1;old=source;source=source.replace(a,b,1)
 assert source.count(b)==1 and source.replace(b,a,1)==old
 steps.append(dict(label=label,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(old),whole_after=pin(source)))
def assignment(name,value):
 t=ast.parse(source);nodes=[n for n in t.body if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id==name for a in n.targets)];assert len(nodes)==1
 edit(ast.get_source_segment(source.decode(),nodes[0]),name+'='+repr(value),'exact '+name+' data binding')
assignment('UNIT',manifest['source_unit']);assignment('CURRENT_MANIFEST',pin(manifest_raw))
for anchor,label in (
 ('core["original_owner_adjoint_getter_graph_callables_unchanged"]is True and core["owner_function_rows"]==134 and core["owner_helper_rows"]==14','child complete147 current Owner rows'),
 ('core["exact32_projected_runtime"]==self.expected_semantic and core["owner_function_rows"]==134 and core["owner_helper_rows"]==14','parent complete147 current Owner rows')):
 edit(anchor,anchor.replace('core["owner_function_rows"]==134','core["owner_function_rows"]==147'),label)
edit('core["integer_getter"]["current_contract_controller"]=={"bytes":26969,"sha256":"552c3fe36bd3c98a17e308b5e9b163191030206e1f49df043a719670d5b60d30"}',
 'core["integer_getter"]["current_contract_controller"]=='+repr(pin(getter)),'exact embedded55543 complete getter controller')
edit('core["integer_getter"]["current_derived_verifier"]=={"bytes":3211,"sha256":"e3dc6ef9f83ae7d8ac09ced0a2595d7951b1f5503f528a26b26b6056351e0060"}',
 'core["integer_getter"]["current_derived_verifier"]=='+repr(pin(model)),'exact original4640 matrix with explicit kind-zero field')
edit('and core["integer_getter"]["current_helper_bounded_contract_explicit"]is True',
 '''and core["integer_getter"]["current_helper_bounded_contract_explicit"]is True
        and core["integer_getter"]["current_copy54_bounded_states"]==2640
        and core["integer_getter"]["current_copy54_guard_rejections"]==15
        and core["integer_getter"]["current_checked_intrinsic_rejections"]==5
        and core["integer_getter"]["whole_getter_readonly_claimed"]is False''','explicit current copy54 scope required in actual terminal report')
ast.parse(source);back=source
for s in reversed(steps):
 assert pin(back)==s['whole_after']and back.count(s['after_utf8'].encode())==1
 back=back.replace(s['after_utf8'].encode(),s['before_utf8'].encode(),1);assert pin(back)==s['whole_before']
assert back==original
ot=ast.parse(original);nt=ast.parse(source)
def functions(tree,raw):
 result={}
 for n in tree.body:
  if isinstance(n,ast.FunctionDef):result[n.name]=ast.get_source_segment(raw.decode(),n).encode()
  if isinstance(n,ast.ClassDef):
   for child in n.body:
    if isinstance(child,ast.FunctionDef):result[n.name+'.'+child.name]=ast.get_source_segment(raw.decode(),child).encode()
 return result
a=functions(ot,original);b=functions(nt,source);assert set(a)==set(b)
changed=[n for n in a if a[n]!=b[n]];assert changed==['CoreGroupTask.child','CoreGroupTask._complete_original']
rows=[dict(name=n,**pin(v))for n,v in a.items()if b[n]==v]
files={'CORE_GROUP_TASK_CURRENT.py':source,'TASK_WHOLE_SOURCE_INVERSE.json':enc(dict(before=dict(pin(original),whole_utf8=original.decode()),after=dict(pin(source),whole_utf8=source.decode()),edits=steps,whole_forward_inverse=True)),
 'TASK_DERIVATION_REPORT.json':enc(dict(status='PREPARED_CURRENT147_CORE_TASK_ONLY',source=pin(source),source_edits=len(steps),unchanged_functions_and_methods=rows,
  all_original_process_gate_collection_and_resource_algorithms_unchanged=True,only_child_and_parent_current_endpoint_and_additional_scope_updated=True,changed_methods=changed,
  original_SOURCE=dict(cpu_seconds=180,memory_max_bytes=2147483648),full_SOURCE_admission=None,process_started=False))}
for n,v in files.items():
 with(O/n).open('xb')as f:f.write(v)
 assert(O/n).read_bytes()==v
print(json.dumps(dict(task=pin(source),model=pin(model),steps=len(steps),unchanged_functions=len(rows))))
