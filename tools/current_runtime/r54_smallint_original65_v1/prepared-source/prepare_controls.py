import ast,copy,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'original/v2'
MAT=ROOT.parent/'smallint-materialize-v1'
OUT=ROOT/'prepared'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-smallint-classify-supervised65-controls-v1'
A=H+'/r54-smallint-classify-supervised65-actual-v1'
S=H+'/r54-smallint-classify-source-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):return json.loads(b)
def emit(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return dict(path=C+'/'+n,**pin(b))
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
original=(OLD/'controls/ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes()
old_q=parse((OLD/'controls/REQUEST.ready.json').read_bytes())
mat_raw=(MAT/'MATERIALIZE_SOURCE110.py').read_bytes();packet=(MAT/'PACKET.json').read_bytes()
cont=parse((MAT/'expected/COLD_CONTINUATION.unbound.json').read_bytes())
ix=parse((MAT/'expected/SOURCE_INDEX.json').read_bytes())
fixed=dict(materializer=dict(path=C+'/MATERIALIZE_SOURCE110.py',**pin(mat_raw)),materializer_packet=dict(path=C+'/MATERIALIZER_PACKET.json',**pin(packet)),
 source_index=cont['source_index'],origin_index=cont['origin_index'],member_path_map=cont['member_map'],composition_index=cont['composition_index'],
 complete_source_custody=ix['composition'],candidate=cont['candidate'],expected_source_counts={k:ix[k]for k in ('functions','blocks','instructions','external_calls','unit_count')},limits=cont['original_limits'],
 source_preparation_report=dict(path=S+'/REPORT.json',bytes=434840,sha256='93eaede0516ab80fb4d2c4bed3633eafe739a987c0753466894e29fe591ebb38'),
 source_preparation_handoff=dict(path=S+'/HANDOFF.json',bytes=1043,sha256='22e13280ec555a9391ed23fdb788abda6228a44c04b583679c784e955e550205'))
binding_body=(ROOT/'source_binding_body.py').read_bytes()
binding=binding_body+b'\nFROZEN=parse('+repr(json.dumps(fixed,sort_keys=True,separators=(',',':'))).encode()+b')\n'
cur=original;edits=[]
def edit(label,a,b):
 global cur
 if isinstance(a,str):a=a.encode()
 if isinstance(b,str):b=b.encode()
 assert cur.count(a)==1,label
 at=cur.index(a);out=cur[:at]+b+cur[at+len(a):]
 edits.append(dict(label=label,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(cur),output=pin(out)))
 cur=out
edit('scope','Fresh original65 build after the page-cursor HIA function change; complete SOURCE remains separate.','Fresh original65 build after the smallint classifier HIA change; complete SOURCE remains separate.')
edit('request-and-original-resource-boundary','assert q["ready"]is True and q["schema"]=="r47.page-cursor.current110.original65-request.v1"','assert q["ready"]is True and q["schema"]=="r54.smallint-classify.complete110.supervised-original65-request.v1"\nassert q["resource"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)\nassert q["full_SOURCE_admission"]is None and q["qualification"]is None')
start=cur.index(b' index_raw=read(q["source_index"]);I=parse(index_raw)')
end=cur.index(b' builder_raw=source["tools/current_runtime/build.py"]',start)
source_block=''' original_controller=read(q["original_controller"]);adapt=parse(read(q["controller_adaptation"]))
 assert pin(original_controller)==dict(bytes=19396,sha256="fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b")
 current_controller=read(q["controller"]);assert current_controller==Path(__file__).read_bytes()
 assert adapt["schema"]=="r54.smallint-classify.original65.whole-controller-inverse.v1"and adapt["before"]==pin(original_controller)and adapt["after"]==pin(current_controller)
 transformed=original_controller
 for e in adapt["edits"]:
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();assert transformed.count(a)==1 and transformed.index(a)==e["offset"]and pin(transformed)==e["input"]
  transformed=transformed.replace(a,b,1);assert pin(transformed)==e["output"]
 assert transformed==current_controller
 for e in reversed(adapt["edits"]):
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];assert pin(transformed)==e["output"]and transformed[at:at+len(b)]==b
  transformed=transformed[:at]+a+transformed[at+len(b):];assert pin(transformed)==e["input"]
 assert transformed==original_controller
 binding_raw=read(q["source_binding"]);assert pin(binding_raw)==BINDING_PIN
 SB=types.ModuleType("smallint_complete_source_binding");SB.__file__=q["source_binding"]["path"];exec(compile(binding_raw,SB.__file__,"exec"),SB.__dict__)
 P=SB.verify(read,q);I=P["index"];parent=P["origin"];rows=P["rows"];groups=P["groups"];source=groups["source82"]
 runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";manifest=P["manifest"];patches={}
 si=q["source_index"];composition=q["composition_index"]
 original_preparation=P["actual_preparation"];source_relation=P["source_relation"]
 source_relation_entry=put(O/"COMPLETE110_SOURCE_RELATION.json",source_relation)
 preparation_entry=put(O/"COMPLETE_ACTUAL_SOURCE_PREPARATION.json",original_preparation)
 input_binding_entry=put(O/"COMPLETE110_SOURCE_READBACK.json",dict(schema="r54.smallint-classify.supervised65.complete-input-binding.v1",source_index=si,origin_index=q["origin_index"],member_path_map=q["member_path_map"],composition_index=composition,source_relation=source_relation_entry,actual_source_preparation=preparation_entry,whole_input_rows=P["watched_inputs"],ordered_readback=P["ordered_readback"],source_only=True,full_SOURCE_admission=None,qualification=None))
 result.update(source_binding=q["source_binding"],complete_source_relation=source_relation_entry,actual_source_preparation=preparation_entry,complete_input_binding=input_binding_entry,source_counts=q["expected_source_counts"],all4_source_changes_and106_unchanged_checked=True,all2_function_changes_replayed=True)
'''.replace('BINDING_PIN',repr(pin(binding)))
edit('complete-smallint-source-binding',cur[start:end],source_block)
edit('current-complete-population','assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4461','assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4470\n assert checked_summary==source_relation["current_summary"]')
edit('current-full-source-counts','dict(functions=4461,blocks=44272,instructions=211637)','dict(functions=4470,blocks=44363,instructions=211358)')
edit('current-complete-imported-calls','assert imported_calls==I["external_calls"]==sum(row["after"]["imported_call_occurrences"]for row in C["complete_64_unit_occurrences"])==26487','assert imported_calls==I["external_calls"]==q["expected_source_counts"]["external_calls"]==26480')
edit('current-build-counts','assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4461 and J["instructions"]==211637 and J["blocks"]==44272 and J["link_exit"]==0','assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4470 and J["instructions"]==211358 and J["blocks"]==44363 and J["link_exit"]==0')
edit('runtime-observation-boundary','result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28)','result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28,original65_child_argv_cwd_env_runtime_observed=True,new_native_identity_observed=True,previous_native_identity_inherited=False)')
edit('report-scope','schema="r47.page-cursor.original65-diagnostic-build.v1"','schema="r54.smallint-classify.supervised-original65-build.v1"')
controller=cur
for e in reversed(edits):
 a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert cur[at:at+len(b)]==b and pin(cur)==e['output'];cur=cur[:at]+a+cur[at+len(b):];assert pin(cur)==e['input']
assert cur==original
previous_inverse=parse((OLD/'controls/COMPLETE_CONTROLLER_INVERSE.json').read_bytes())
blocks=[]
for x in previous_inverse['preserved_blocks']:
 b=x['whole_utf8'].encode();assert original.count(b)==1 and controller.count(b)==1
 blocks.append(dict(name=x['name'],whole_utf8=b.decode(),identity=pin(b),original_offset=original.index(b),current_offset=controller.index(b)))
inverse=dict(schema='r54.smallint-classify.original65.whole-controller-inverse.v1',before=pin(original),after=pin(controller),original_git=gitsha(original),edits=edits,whole_forward_equal=True,whole_inverse_equal=True,preserved_blocks=blocks,original64_compilers_and1_linker=True,original14_limits=True,original_audit_and_600_seconds_4GiB=True,source_binding_scope='Recompute the exact two-body/four-file smallint source change and actual113/339 preparation; unrelated prior page-cursor model qualification is not transferred.',native_execution=False,full_SOURCE_admission=None)
inv_raw=enc(inverse)
base_files={'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py':original,'SUPERVISED_ORIGINAL65.py':controller,'SMALLINT_SOURCE_BINDING.py':binding,'MATERIALIZE_SOURCE110.py':mat_raw,'MATERIALIZER_PACKET.json':packet,'COMPLETE_CONTROLLER_INVERSE.json':inv_raw}
rows={n:emit(n,b)for n,b in base_files.items()}
q=dict(schema='r54.smallint-classify.complete110.supervised-original65-request.v1',ready=True,controller=rows['SUPERVISED_ORIGINAL65.py'],original_controller=rows['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'],controller_adaptation=rows['COMPLETE_CONTROLLER_INVERSE.json'],source_binding=rows['SMALLINT_SOURCE_BINDING.py'],**fixed,builder=old_q['builder'],compiler=old_q['compiler'],linker=old_q['linker'],resource=old_q['resource'],output=A,full_SOURCE_admission=None,qualification=None)
qraw=enc(q);rows['REQUEST.ready.json']=emit('REQUEST.ready.json',qraw)
launch=parse((OLD/'controls/LAUNCH.ready.json').read_bytes());launch.update(args=['-I','-S','-B',q['controller']['path']],stdin=qraw.decode(),idempotency_key='r54-smallint-classify-supervised-original65-v1')
lraw=enc(launch);rows['LAUNCH.ready.json']=emit('LAUNCH.ready.json',lraw)
files={**base_files,'REQUEST.ready.json':qraw,'LAUNCH.ready.json':lraw}
for n,b in files.items():
 if n.endswith('.py'):ast.parse(b,filename=n);compile(b,n,'exec')
 else:parse(b)
bundle=dict(schema='r54.smallint-classify.original65.exact-control-bundle.v1',root=C,files=[dict(name=n,**rows[n],git_blob=gitsha(b),whole_utf8=b.decode())for n,b in sorted(files.items())])
emit('COMPLETE_CONTROL_BUNDLE.json',enc(bundle))
def ji(before_raw,after_raw):
 before,after=parse(before_raw),parse(after_raw)
 d=[]
 def walk(a,b,p):
  if type(a)is dict and type(b)is dict and set(a)==set(b):
   for k in sorted(a):walk(a[k],b[k],p+[k])
  elif a!=b:d.append(dict(path=p,before=a,after=b))
 walk(before,after,[])
 def apply(x,edits,rev=False):
  x=copy.deepcopy(x)
  for e in edits:
   a,b=(e['after'],e['before'])if rev else(e['before'],e['after']);p=e['path']
   if not p:assert x==a;x=copy.deepcopy(b);continue
   node=x
   for k in p[:-1]:node=node[k]
   assert node[p[-1]]==a;node[p[-1]]=copy.deepcopy(b)
  return x
 assert apply(before,d)==after and apply(after,list(reversed(d)),True)==before
 assert before_raw.replace(before_raw,after_raw,1)==after_raw and after_raw.replace(after_raw,before_raw,1)==before_raw
 return dict(before=dict(**pin(before_raw),whole_utf8=before_raw.decode()),after=dict(**pin(after_raw),whole_utf8=after_raw.decode()),edits=d,whole_text_inverse=dict(offset=0,before_side='before',after_side='after',input=pin(before_raw),output=pin(after_raw)),whole_forward_equal=True,whole_reverse_equal=True,original_JSON_whitespace_and_key_order_preserved=True)
emit('COMPLETE_REQUEST_INVERSE.json',enc(ji((OLD/'controls/REQUEST.ready.json').read_bytes(),qraw)))
emit('COMPLETE_LAUNCH_INVERSE.json',enc(ji((OLD/'controls/LAUNCH.ready.json').read_bytes(),lraw)))
summary=dict(status='PREPARED_EXACT_CURRENT_SOURCE_ORIGINAL65_NO_EXECUTION',files=rows,controller_edits=len(edits),whole_forward_and_reverse=True,preserved_blocks=[dict(name=x['name'],identity=x['identity'])for x in blocks],python_ast_and_compile=4,source_preparation_report=fixed['source_preparation_report'],source_materialization_actual_known=True,local_full_binding_verification=None,resource=q['resource'],launch={k:v for k,v in launch.items()if k!='stdin'},image_limit=q['limits']['image_bytes'],qualification=None)
emit('PREPARED_REPORT.json',enc(summary))
print(json.dumps({k:v for k,v in summary.items()if k not in('files','launch')},sort_keys=True))
