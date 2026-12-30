"""Preserve the published builder and add only two full Graph module identities."""
import ast, hashlib, json
from pathlib import Path

D=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)

before=(D/'BUILD_CORE_TASK.py').read_bytes()
need(pin(before)==dict(bytes=18465,sha256='116828dca7ab44a5a74a3b1c4c225ee5a830c470f89bbf621cb8a412d670bcd4'),'published whole builder identity')
value=before;edits=[]
def edit(a,b):
 global value
 a=a.encode();b=b.encode();need(value.count(a)==1,'unique complete builder edit')
 at=value.index(a);after=value[:at]+b+value[at+len(a):]
 edits.append(dict(offset=at,before=a.decode(),after=b.decode(),input=pin(value),output=pin(after)));value=after

anchor=" old=func(core,'_verify');new=old\n"
addition=''' old=func(core,'graph_current_request_baseline');new=old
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
'''
edit(anchor,addition+anchor)
edit("('positioned_union_inverse','bind_current','_verify'):","('positioned_union_inverse','bind_current','graph_current_request_baseline','_verify'):")
edit("original77_collection_roles_unchanged=True,original85_base_role_count_unchanged=True,", "original77_collection_roles_unchanged=True,original85_base_role_count_unchanged=True,graph_full_module_pin_edits=[dict(before=a,after=b)for a,b in graph_module_edits],original_graph_request_relation_restored_by_two_module_pins=True,original_graph_task_whole_bytes_unchanged=ast.get_source_segment(original_core.decode(),next(n for n in ast.parse(original_core).body if isinstance(n,ast.ClassDef)and n.name=='GraphTask'))==ast.get_source_segment(core.decode(),next(n for n in ast.parse(core).body if isinstance(n,ast.ClassDef)and n.name=='GraphTask')),")
ast.parse(value)
restored=value
for e in reversed(edits):
 a=e['before'].encode();b=e['after'].encode();at=e['offset']
 need(pin(restored)==e['output']and restored[at:at+len(b)]==b,'whole builder inverse stage')
 restored=restored[:at]+a+restored[at+len(b):]
 need(pin(restored)==e['input'],'whole builder inverse intermediate identity')
need(restored==before,'whole published builder recovered')
inv=dict(schema='r54.unified.complete-core-builder-graph-pin-inverse.v1',before=dict(text=before.decode(),**pin(before)),after=dict(text=value.decode(),**pin(value)),edits=edits,whole_forward_inverse=True)
for name,b in [('BUILD_CORE_TASK.final-v1.py',value),('WHOLE_FINAL_CORE_BUILDER_INVERSE.json',enc(inv))]:
 p=D/name
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'full create-only builder readback')
 print(json.dumps(dict(path=str(p),**pin(b)),sort_keys=True))
