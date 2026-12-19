from pathlib import Path
import json,re,hashlib
R=Path('/run/heptatorch-f64-leafview-ad3815-v1');P=R/'source-package';P.mkdir(parents=True,exist_ok=False)
f=json.loads(Path('/run/heptatorch-leafview-ad-diagnostic3815-v1/complete-current-functions.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rename(b,n):return re.sub(r'^fn \w+\(',r'fn '+n+'(',b,count=1)
selected=r'''fn f64leafviewad_selected_v1(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  original_view:u64 = call(start_s,start_node) {"function":"f64leafview_valid_v1"}
  view_one:u64 = const() {"value":1}
  view_ok:bool = compare.eq(original_view,view_one)
  branch view_ok capacity(start_s,start_node) no()
block capacity(capacity_s:mutbuf,capacity_node:u64)
  capacity_pointer:u64 = call(capacity_s,capacity_node) {"function":"dptr"}
  numel_offset:u64 = const() {"value":8}
  numel_address:u64 = int.add.wrap(capacity_pointer,numel_offset)
  numel:u64 = call(capacity_s,numel_address) {"function":"getw"}
  original_bound:u64 = const() {"value":256}
  bounded:bool = compare.le(numel,original_bound)
  success:u64 = const() {"value":1}
  failure:u64 = const() {"value":0}
  selected_result:u64 = select(bounded,success,failure)
  ret(selected_result)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''
requires=r'''fn f64leafviewad_requires_v1(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  selected:u64 = call(start_s,start_node) {"function":"f64leafviewad_selected_v1"}
  one:u64 = const() {"value":1}
  valid_view:bool = compare.eq(selected,one)
  branch valid_view fields(start_s,start_node) no()
block fields(fields_s:mutbuf,fields_node:u64)
  pointer:u64 = call(fields_s,fields_node) {"function":"dptr"}
  offset:u64 = const() {"value":32}
  address:u64 = int.add.wrap(pointer,offset)
  requires:u64 = call(fields_s,address) {"function":"getw"}
  required_one:u64 = const() {"value":1}
  required:bool = compare.eq(requires,required_one)
  no_value:u64 = const() {"value":0}
  result:u64 = select(required,required_one,no_value)
  ret(result)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''
def validator(name,alias,predicate):
 return '''fn NAME(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  original:u64 = call(start_s,start_node) {"function":"ALIAS"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(original,one)
  branch accepted yes() view(start_s,start_node)
block view(view_s:mutbuf,view_node:u64)
  view_result:u64 = call(view_s,view_node) {"function":"PREDICATE"}
  ret(view_result)
block yes()
  success:u64 = const() {"value":1}
  ret(success)
end
'''.replace('NAME',name).replace('ALIAS',alias).replace('PREDICATE',predicate)
clone=r'''fn clone(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  selected:u64 = call(start_s,start_node) {"function":"f64leafviewad_selected_v1"}
  one:u64 = const() {"value":1}
  genuine_leaf_view:bool = compare.eq(selected,one)
  branch genuine_leaf_view copy(start_s,start_node) previous(start_s,start_node)
block copy(copy_s:mutbuf,copy_node:u64)
  preserve_format:u64 = const() {"value":1}
  result:u64 = call(copy_s,copy_node,preserve_format) {"function":"native_memory_format_clone"}
  ret(result)
block previous(previous_s:mutbuf,previous_node:u64)
  inherited:u64 = call(previous_s,previous_node) {"function":"f64leafviewad_previous_clone_v1"}
  ret(inherited)
end
'''
argument=r'''fn command_argument(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64)
  clone_opcode:u64 = const() {"value":18}
  clone_selected:bool = compare.eq(start_opcode,clone_opcode)
  first_position:u64 = const() {"value":1}
  first_selected:bool = compare.eq(start_position,first_position)
  selected:bool = bool.and(clone_selected,first_selected)
  branch selected lookup(start_s,start_opcode,start_position,start_handle) previous(start_s,start_opcode,start_position,start_handle)
block lookup(lookup_s:mutbuf,lookup_opcode:u64,lookup_position:u64,lookup_handle:u64)
  node:u64 = call(lookup_s,lookup_handle) {"function":"rankn_previous_public_node"}
  zero_value:u64 = const() {"value":0}
  present:bool = compare.ne(node,zero_value)
  branch present view(lookup_s,lookup_opcode,lookup_position,lookup_handle,node) absent()
block view(view_s:mutbuf,view_opcode:u64,view_position:u64,view_handle:u64,view_node:u64)
  validated:u64 = call(view_s,view_node) {"function":"f64leafviewad_selected_v1"}
  view_one:u64 = const() {"value":1}
  accepted:bool = compare.eq(validated,view_one)
  branch accepted yes(view_node) previous(view_s,view_opcode,view_position,view_handle)
block yes(yes_node:u64)
  ret(yes_node)
block previous(previous_s:mutbuf,previous_opcode:u64,previous_position:u64,previous_handle:u64)
  inherited:u64 = call(previous_s,previous_opcode,previous_position,previous_handle) {"function":"f64leafviewad_previous_argument_v1"}
  ret(inherited)
block absent()
  absent_zero:u64 = const() {"value":0}
  ret(absent_zero)
end
'''
aliases={'f64ad_node_valid':'f64leafviewad_previous_node_valid_v1','f64inplacead_leaf_valid':'f64leafviewad_previous_leaf_valid_v1','clone':'f64leafviewad_previous_clone_v1','command_argument':'f64leafviewad_previous_argument_v1'}
changed={'f64ad_node_valid':validator('f64ad_node_valid',aliases['f64ad_node_valid'],'f64leafviewad_selected_v1'),'f64inplacead_leaf_valid':validator('f64inplacead_leaf_valid',aliases['f64inplacead_leaf_valid'],'f64leafviewad_requires_v1'),'clone':clone,'command_argument':argument}
added={a:rename(f[n],a)for n,a in aliases.items()};added['f64leafviewad_selected_v1']=selected;added['f64leafviewad_requires_v1']=requires
(P/'originals').mkdir()
for n in changed:(P/'originals'/(n+'.hepta')).write_text(f[n])
kernels=''.join(changed.values())+''.join(added.values());(P/'kernels.hepta').write_text(kernels)
preserved_names=['f64leafview_valid_v1','f64leafview_plain_state_v1','f64ad_geometry','f64ad_binding_valid','f64ad_saved_valid','graph_saved_check','f64binaryad_saved_check','f64inplacead_saved_check','to_view_refresh','record_body','native_memory_format_clone','native_memory_format_clone_copy']
lock=dict(schema='f64-genuine-leaf-view-ad-functions-v1',parent=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1'),parent_functions=3815,functions=3821,changed={n:dict(before=pin(f[n].encode()),after=pin(b.encode()),alias=aliases[n],alias_pin=pin(added[aliases[n]].encode()))for n,b in changed.items()},added={n:pin(b.encode())for n,b in added.items()},preserved={n:pin(f[n].encode())for n in preserved_names},domain='Existing complete F64 genuine leaf-view predicate; rank0..4, original numel<=256 kernel capacity, plain untracked ancestor, live geometry/generation/Storage/Version and complete gradient binding. Saved token and version checks remain byte-identical.',native_qualified=False)
(P/'graft-lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
for p in P.rglob('*'):
 if p.is_file():p.chmod(0o644)
print(json.dumps({'kernels':pin(kernels.encode()),'changed':list(changed),'added':list(added),'parent':lock['parent']},sort_keys=True))
