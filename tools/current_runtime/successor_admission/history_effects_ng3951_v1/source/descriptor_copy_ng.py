"""Conditional NG descriptor initialization/copy lemmas, from actual SSA.

The global NONSCAN invariant and general address isolation remain obligations.
Every unknown callee is listed as a modular contract, never silently made pure.
The finite projections cover all branches in their stated argument domains.
"""
import collections, hashlib, json
from ssa_paths import Trace,body_parse,expr,linked,need,pin,MAX,ASSIGN,type_proof

ACTUAL="0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3"
FULL="7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235"
KINDS=(63320,63321)
ROLE_OFFSETS=(40,48,56,72,80,160,176,184,256,264,272,280,288,296,328,344,352,584,592)
READERS={"getw","getr","so_uget","so_rget","dptr","dtype_width","object_address","history_order","so_data_base","so_align16"}
CONSTRUCTORS={"scalar_previous_typed_descriptor","mse3608_capacity_descriptor","public_f64_empty_descriptor","history_snapshot"}
WRAPPERS={"typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor"}
PRIMITIVES={"getw","putw","memory_fill","so_uget","so_rget","so_uput","so_copy_range","so_fill_range","so_data_base","terror"}
CALLEE_CONTRACTS={
 "descriptor_page":"Existing page is unchanged; a newly registered page is fresh, valid, and zero-filled. Page-table writes are separated from all descriptors.",
 "alloc":"A successful result is a fresh valid allocation; allocator and capacity metadata do not overlap live descriptors. Actual returned allocation is zero-filled.",
 "storage_capacity":"Success may migrate the owner using the exact clone/migration mapping; all live descriptor payload bytes are preserved. Failure-side writes are confined to owner/error metadata.",
 "so_slot_lookup":"A valid row pointer refers to the owner slot-table region, separated from descriptor payload.",
 "so_slot_new":"Only fresh slot rows and allocator metadata are changed, disjoint from descriptor payload.",
 "so_slot_drop":"Only slot rows and allocator metadata are changed, disjoint from descriptor payload.",
 "so_extent_allocate":"A successful returned range is fresh and within the data arena; extent metadata writes do not intersect any live descriptor.",
 "history_rebind_captured_edges":"All descriptors supplied/visited are valid. Edge writes and reference changes preserve descriptor kind; release may invalidate a descriptor but must not create a scan kind.",
 "history_accumulator_retain":"Valid accumulator/leaf descriptors; metadata/reference writes preserve kind.",
 "history_accumulator_target":"Valid descriptor/read domain; failure may write only the error header.",
 "history_retained_enabled":"Valid descriptor/read domain; failure may write only the error header.",
 "hold_release":"Valid hold rows; release effects preserve each remaining live descriptor kind.",
 "so_extent_release":"Extent-list operations affect only the owner metadata region; the copied old data arena is not modified.",
}
GLOBAL_PREMISES=[
 "All active descriptors are valid 672-byte nonoverlapping objects, and their kind field is the full little-endian u64 interval [40,48).",
 "Object-address resolution is valid and stable across each primitive; header, slot rows, extent metadata, descriptor objects, and unrelated payload allocations satisfy the original separation/ownership contract.",
 "All integer address/length calculations used as physical intervals are nonwrapping and within the actual buffers; all buffer copies obey the original nonalias/ownership contract.",
 "Every pre-existing live descriptor kind is outside {63320,63321}. Newly used descriptor slots/pages are fresh; intermediate unpublished descriptors are included in the invariant where needed.",
 "All listed modular callee contracts hold at every invocation; this local reader does not establish the global premises.",
]

def address(value):
 if isinstance(value,tuple) and value[0] in ("descriptor","slot","allocation"):
  return value[0],value,0
 if isinstance(value,tuple) and value[0]=="add" and type(value[2])is int:
  kind,base,offset=address(value[1])
  if kind is not None:return kind,base,(offset+value[2])&MAX
 if type(value)is int:return "fixed",None,value
 if isinstance(value,tuple) and value[0]=="interval":return "interval",None,value[1:3]
 return None,None,None

def events(trace,callee=None,operation=None):
 return [e for e in trace["events"] if (callee is None or e["target"] and e["target"][1]==callee) and (operation is None or e["operation"]==operation)]

def check_field_write(e):
 buf,dest,value=e["arguments"];kind,base,offset=address(dest)
 if kind=="descriptor":
  need(base[1]==buf and 0<=offset<=664,"valid same-buffer descriptor word")
  need(not (offset<48 and 40<offset+8),"non-kind descriptor write")
  return dict(classification="DESCRIPTOR_WORD_DISJOINT_FROM_KIND",offset=offset)
 if kind=="fixed":
  need(0<=offset and offset+8<=139264,"fixed header word")
  return dict(classification="FIXED_HEADER_WORD",offset=offset)
 raise ValueError("unresolved direct descriptor write "+repr((e["block"],e["position"],dest)))

def obligations(trace,allowed_extra=()):
 explicit={"putw","so_uput","memory_fill","history_transfer_role","so_copy_range","so_fill_range","so_state_init","so_state_migrate"}|READERS|PRIMITIVES|CONSTRUCTORS|WRAPPERS|set(allowed_extra)
 rows={}
 for e in trace["events"]:
  need(e["operation"]=="call" or e["operation"] in ("buffer.copy_range","buffer.fill_range","buffer.store","buffer.load"),"no ignored selected memory operation")
  if e["operation"]!="call":continue
  callee=e["target"][1]
  if callee not in explicit:
   need(callee in CALLEE_CONTRACTS,"unregistered callee effect contract "+callee)
   rows[callee]=CALLEE_CONTRACTS[callee]
 return [dict(function=n,contract=c) for n,c in sorted(rows.items())]

def check_constructor(trace):
 need(trace["function"] in CONSTRUCTORS,"known constructor family")
 fields=[];fills=[]
 for e in trace["events"]:
  if e["operation"]!="call":raise ValueError("unexpected primitive in constructor")
  callee=e["target"][1];av=e["arguments"]
  if callee=="putw":fields.append(dict(block=e["block"],position=e["position"],**check_field_write(e)))
  elif callee=="so_uput":
   kind,base,offset=address(av[1]);need(kind=="slot" and base[1]==av[0] and 0<=offset<=56,"only separated valid slot-row words")
  elif callee=="memory_fill":
   kind,base,offset=address(av[1]);need(kind=="descriptor" and base[1]==av[0] and offset==0 and av[2:]==(672,0),"entire descriptor zero initialization")
   fills.append(e)
 for path in trace["returns"]:
  seq=[trace["events"][i] for i in path["events"]];initialized=set()
  for e in seq:
   if e["operation"]!="call":continue
   if e["target"][1]=="memory_fill":initialized.add(address(e["arguments"][1])[1])
   if e["target"][1]=="putw" and address(e["arguments"][1])[0]=="descriptor":
    need(address(e["arguments"][1])[1] in initialized,"zero fill dominates every new descriptor write")
  if path["values"]!=(0,):
   need(len(initialized)==1,"every nonzero constructor result has one whole zeroed descriptor")
   node=next(iter(initialized))[2];need(path["values"]==(node,),"successful return is the initialized descriptor identity")
 return dict(status="PASS_CONDITIONAL_ZERO_KIND_CONSTRUCTOR",function=trace["function"],direct_field_writes=fields,whole_zero_fills=len(fills),callee_contracts=obligations(trace),rank_domain=trace["input_overrides"],successful_new_kind=0)

def check_wrapper(trace):
 fields=[check_field_write(e) for e in events(trace,"putw")]
 need(all(row["offset"]==32 for row in fields),"typed wrappers only change requires-grad field")
 allowed={"dptr","getw","putw","terror","scalar_previous_typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor"}
 need(all(e["operation"]=="call" and e["target"][1] in allowed for e in trace["events"]),"whole wrapper calls covered")
 return dict(status="PASS_CONDITIONAL_TYPED_WRAPPER_KIND_PRESERVATION",function=trace["function"],writes=fields,callee_contracts=obligations(trace))

def check_transfer(trace):
 need(trace["return_paths"]==1,"transfer has one complete path")
 ev=trace["events"];need(len(ev)==3 and [x["target"][1] for x in ev]==["getw","putw","putw"],"whole transfer load/store/store")
 s=("buffer",0);src=("parameter",1);dst=("parameter",2);off=("parameter",3)
 source=expr("int.add.wrap",src,off);target=expr("int.add.wrap",dst,off)
 need(ev[0]["arguments"]==(s,source),"source word loaded at original offset")
 need(ev[1]["arguments"]==(s,target,("read","getw",s,source,0)),"unchanged full loaded word copied to identical destination offset")
 need(ev[2]["arguments"]==(s,source,0),"source word cleared only after copying")
 need(trace["returns"][0]["events"]==(0,1,2) and trace["returns"][0]["values"]==(1,),"copy before zero, complete return")
 return dict(status="PASS_EXACT_FIELD_MOVE",relation="dest'[offset]=src[offset]; src'[offset]=0; other words unchanged",kind_case="offset=40 preserves NONSCAN if the original source word is NONSCAN",other_offset_condition="8-byte aligned offset in [0,664], excluding 40, cannot intersect kind")

def check_capture(trace):
 allowed={"dptr","getw","putw","terror","history_snapshot","history_transfer_role","history_rebind_captured_edges","history_accumulator_target","history_accumulator_retain","history_retained_enabled","hold_release"}
 need(all(e["operation"]=="call" and e["target"][1] in allowed for e in trace["events"]),"whole capture memory/call effects covered")
 fields=[check_field_write(e) for e in events(trace,"putw")]
 actual=set()
 for e in events(trace,"history_transfer_role"):
  s,src,dst,offset=e["arguments"];a=address(src);b=address(dst)
  need(a[0]==b[0]=="descriptor" and a[2]==b[2]==0 and a[1][1]==b[1][1]==s,"transfer uses complete descriptor bases")
  need(type(offset)is int and 0<=offset<=664 and offset%8==0,"complete aligned descriptor word")
  need(offset==40 or not (offset<48 and 40<offset+8),"no partial kind overwrite")
  actual.add(offset)
 need(actual==set(ROLE_OFFSETS),"whole fixed history-transfer loop and singleton population")
 return dict(status="PASS_CONDITIONAL_HISTORY_CAPTURE_KIND_MOVE",actual_role_offsets=sorted(actual),direct_nonkind_writes=fields,kind_relation="The only kind-affecting transfer copies original kind to snapshot and clears original kind to zero.",callee_contracts=obligations(trace))

def check_alloc(trace):
 allowed={"storage_capacity","so_extent_allocate","so_slot_new","so_slot_lookup","so_uput","so_align16","putw","memory_fill","terror"}
 need(all(e["operation"]=="call" and e["target"][1] in allowed for e in trace["events"]),"whole allocation memory/call effects covered")
 fill=events(trace,"memory_fill");need(len(fill)==1,"one successful allocation fill")
 e=fill[0];s,dest,size,value=e["arguments"]
 need(s==("buffer",0) and size==("parameter",1) and value==0,"allocation clears exactly requested byte length")
 for path in trace["returns"]:
  if path["values"]!=(0,):need(path["values"]==(dest,) and trace["events"].index(e) in path["events"],"successful returned pointer is the full zero-filled allocation")
 for row in events(trace,"putw"):need(row["arguments"][1]==80,"allocation's direct runtime write is hold header")
 for row in events(trace,"so_uput"):
  k,b,o=address(row["arguments"][1]);need(k=="slot" and 0<=o<=56,"allocation table writes confined to separated slot rows")
 return dict(status="PASS_CONDITIONAL_ZEROED_ALLOCATION",zeroed_length_argument=1,returned_pointer_is_zeroed_pointer=True,callee_contracts=obligations(trace))

def check_page(trace):
 need(all(e["operation"]=="call" and e["target"][1] in {"alloc","getw","putw"} for e in trace["events"]),"whole descriptor-page memory/call effects covered")
 allocations=events(trace,"alloc");need(len(allocations)==1 and allocations[0]["arguments"]==(("buffer",0),256*672),"one complete 256-descriptor page allocation")
 writes=events(trace,"putw");need(len(writes)==2,"two page-table words")
 ranges=[]
 for e in writes:
  k,b,o=address(e["arguments"][1]);need(k=="interval","full page-index interval evaluated");ranges.append(o)
 need(ranges==[(4096,6136),(6144,8184)],"all 65536 IDs map to two disjoint fixed header tables")
 return dict(status="PASS_CONDITIONAL_DESCRIPTOR_PAGE",node_domain=[0,65535],page_count=256,descriptor_bytes=672,page_bytes=172032,table_word_start_ranges=ranges,callee_contracts=obligations(trace))

def check_primitives(traces):
 rows={}
 for name,prefix in (("getw",None),("so_uget",139264),("so_rget",139264)):
  tr=traces[name];loads=events(tr,operation="buffer.load")
  need(len(loads)==8 and tr["return_paths"]==1,"whole 8-byte word reader "+name)
  if prefix is None:
   calls=events(tr,"object_address");need(len(calls)==1,"one reader address resolution")
   base=("call_result",(tr["unit"],name),calls[0]["block"],calls[0]["position"],0,tuple(calls[0]["target"]),*calls[0]["arguments"])
  else:base=expr("int.add.wrap",("parameter",1),prefix)
  value=0
  for i,e in enumerate(loads):
   need(e["arguments"]==(("buffer",0),expr("int.add.wrap",base,i)),"exact loaded byte interval "+name)
   match=ASSIGN.fullmatch(e["instruction"]);extra=json.loads(match[4]) if match[4] else {}
   byte=("buffer_load",*e["arguments"],tuple(sorted(extra.items())),0)
   value=expr("bit.or",value,expr("int.shl.checked",byte,i*8))
  need(tr["returns"][0]["values"]==(value,),"exact little-endian reconstructed u64 "+name)
  rows[name]=dict(bytes_read=8,order="little-endian",offsets=list(range(8)))
 # The exact HIA word writers emit all eight little-endian bytes.
 for name,prefix in (("putw",None),("so_uput",139264)):
  tr=traces[name];ss=events(tr,operation="buffer.store")
  need(len(ss)==8 and tr["return_paths"]==1,"whole 8-byte word writer "+name)
  if prefix is None:
   calls=events(tr,"object_address");need(len(calls)==1,"one actual address resolution")
   base=("call_result",(tr["unit"],name),calls[0]["block"],calls[0]["position"],0,tuple(calls[0]["target"]),*calls[0]["arguments"])
  else:base=expr("int.add.wrap",("parameter",1),prefix)
  for i,e in enumerate(ss):
   want=("buffer",0),expr("int.add.wrap",base,i),("cast","u8",expr("int.shr.checked",("parameter",2),i*8))
   need(e["arguments"]==want,"exact byte address and value "+name+" "+str(i))
  expected_return=(("parameter",2),) if name=="putw" else (0,)
  need(tr["returns"][0]["values"]==expected_return,"exact native word-writer return convention")
  rows[name]=dict(bytes_written=8,order="little-endian",offsets=list(range(8)),return_value="original word" if name=="putw" else 0)
 for name,prefix in (("memory_fill",None),("so_fill_range",139264)):
  tr=traces[name];ff=events(tr,operation="buffer.fill_range");need(len(ff)==1 and tr["return_paths"]==1,"single complete fill")
  if prefix is None:
   c=events(tr,"object_address");need(len(c)==1,"fill address resolution")
   base=("call_result",(tr["unit"],name),c[0]["block"],c[0]["position"],0,tuple(c[0]["target"]),*c[0]["arguments"])
  else:base=expr("int.add.wrap",("parameter",1),prefix)
  need(ff[0]["arguments"]==(("buffer",0),base,("parameter",2),0),"exact zero fill interval")
  rows[name]=dict(exact_length_argument=2,zero_byte=0)
 tr=traces["so_copy_range"];cc=events(tr,operation="buffer.copy_range")
 need(len(cc)==1 and tr["return_paths"]==1,"single complete owner subrange copy")
 need(cc[0]["arguments"]==(("buffer",0),("buffer",1),expr("int.add.wrap",("parameter",2),139264),expr("int.add.wrap",("parameter",3),139264),("parameter",4)),"copy preserves relative offsets and exact length")
 rows["so_copy_range"]=dict(physical_prefix=139264,length_argument=4,source_and_destination_offsets_independent=True)
 tr=traces["so_data_base"]
 need(not tr["events"] and tr["return_paths"]==1 and tr["returns"][0]["values"]==(expr("int.add.wrap",expr("int.mul.wrap",("parameter",0),552),144),),"actual pure data-base formula")
 rows["so_data_base"]=dict(formula="552*slots+144 (nonwrapping caller domain)")
 tr=traces["terror"]
 need(all(p["values"]==(0,) for p in tr["returns"]),"actual error return zero")
 need(all(e["target"] and e["target"][1] in ("getw","putw") for e in tr["events"]),"error helper only word accesses")
 need(all(e["arguments"][1]==0 for e in events(tr,"putw")),"error writes confined to fixed status header")
 rows["terror"]=dict(return_value=0,status_word=0)
 return rows

def readonly_closure(definitions,resolutions,exports):
 todo=[exports[n] for n in READERS];seen=set();rows=[]
 while todo:
  key=todo.pop()
  if key in seen:continue
  seen.add(key);_,_,_,blocks=body_parse(definitions[key]);callees=set()
  for label,(_,lines) in blocks.items():
   for line in lines:
    m=ASSIGN.fullmatch(line)
    if not m:continue
    op=m[2]
    if op=="call":
     target=resolutions[(key,json.loads(m[4])["function"])];callees.add(target);todo.append(target)
    else:
     allowed=op in ("const","select","buffer.load","buffer.len","borrow.read","loan.end") or op.startswith(("int.","bit.","compare.","bool."))
     need(allowed,"read-only closure contains no writer/allocation primitive "+str(key)+" "+op)
  rows.append(dict(unit=key[0],function=key[1],**pin(definitions[key]),callees=[list(k) for k in sorted(callees)]))
 return dict(status="PASS_COMPLETE_READ_ONLY_CALL_CLOSURE",functions=len(seen),members=sorted(rows,key=lambda r:(r["unit"],r["function"])))

def check_state_init(trace):
 s=("buffer",0);slots=("parameter",1);cap=("parameter",2);base=expr("int.add.wrap",expr("int.mul.wrap",slots,512),128)
 expected=[(s,0,3616476577615795272),(s,8,2),(s,16,slots),(s,24,cap),(s,32,1),(s,48,1),(s,base,0),(s,expr("int.add.wrap",base,8),cap)]
 need([e["arguments"] for e in trace["events"]]==expected and all(e["target"][1]=="so_uput" for e in trace["events"]),"exact storage header and initial extent-row writes")
 need(trace["return_paths"]==1 and trace["returns"][0]["values"]==(0,),"complete state initializer return")
 return dict(status="PASS_CONDITIONAL_STORAGE_HEADER_INITIALIZATION",header_word_offsets=[0,8,16,24,32,48],extent_words="128+512*slots and +8",nonintersection="For slots>=1, all written intervals end below so_data_base(slots)=144+552*slots.")

def prove(unit_raw,projected,aggregate,manifest_raw):
 need(hashlib.sha256(projected).hexdigest()==ACTUAL and hashlib.sha256(aggregate).hexdigest()==FULL,"actual fixed NG complete sources")
 definitions,resolutions,exports,unit_rows,call_rows=linked(unit_raw,manifest_raw)
 projected_defs,_,_,_=__import__("ssa_paths").unit_parse(projected)
 need(len(projected_defs)==3747,"exact projected population")
 for name,body in projected_defs.items():need(name in exports and definitions[exports[name]]==body,"whole projected/compiled body identity "+name)
 vm=Trace(definitions,resolutions);traces={};lemmas=[]
 def run(name,overrides=None,label=None):
  tr=vm.run(exports[name],overrides);traces[label or name]=tr;return tr
 ro=readonly_closure(definitions,resolutions,exports)
 for row in ro["members"]:
  key=(row["unit"],row["function"]);vm.type_proofs[key]=type_proof(key,definitions[key],definitions,resolutions)
 primitive_traces={n:run(n,{3:0} if n in ("memory_fill","so_fill_range") else None) for n in PRIMITIVES}
 lemmas.append(dict(theorem="exact-memory-primitives",results=check_primitives(primitive_traces)))
 lemmas.append(check_state_init(run("so_state_init")))
 lemmas.append(check_alloc(run("alloc")))
 lemmas.append(check_page(run("descriptor_page",{1:("interval",0,65535,"valid_node_id")})))
 for name in sorted(CONSTRUCTORS):
  if name=="history_snapshot":lemmas.append(check_constructor(run(name)))
  else:
   index=2 if name=="public_f64_empty_descriptor" else 1
   for rank in range(5):lemmas.append(check_constructor(run(name,{index:rank},name+"-rank"+str(rank))))
   if name!="public_f64_empty_descriptor":
    tr=run(name,{index:("interval",5,MAX,"out_of_range_rank")},name+"-invalid-rank-domain")
    need(not events(tr,"putw") and not events(tr,"memory_fill") and not events(tr,"so_uput"),"complete invalid-rank domain reaches no descriptor write")
    lemmas.append(dict(status="PASS_INVALID_RANK_DOMAIN_NO_DESCRIPTOR_WRITE",function=name,rank_domain=[5,MAX]))
 for name in sorted(WRAPPERS):lemmas.append(check_wrapper(run(name)))
 lemmas.append(check_transfer(run("history_transfer_role")))
 lemmas.append(check_capture(run("history_capture")))
 lemmas.append(check_migration(run("so_state_migrate")))
 lemmas.append(check_clone(run("clone_state")))
 direct_callees={tuple(e["target"]) for t in traces.values() for e in t["events"] if e["target"]}
 selected={exports[t["function"]] for t in traces.values()}|direct_callees
 unproved=sorted({r["function"] for lemma in lemmas for r in lemma.get("callee_contracts",[])})
 return dict(schema="heptatorch-conditional-descriptor-init-copy-v1",status="PASS_CONDITIONAL_DESCRIPTOR_INIT_COPY_SUBLEMMAS",projected=pin(projected),aggregate=pin(aggregate),manifest=pin(manifest_raw),compiled_units=unit_rows,unit_local_definitions=len(definitions),distinct_names=len({n for u,n in definitions}),selected_function_pins=[dict(unit=k[0],function=k[1],**pin(definitions[k])) for k in sorted(selected)],read_only_closure=ro,whole_ssa_type_maps=[v for k,v in sorted(vm.type_proofs.items())],model_limits=dict(path_states_per_projection=200000,instructions_per_path=12000,usize_bits=64,arithmetic_bits=64,original_source33_budgets_unchanged=True),global_premises=GLOBAL_PREMISES,remaining_modular_contracts=[dict(function=n,contract=CALLEE_CONTRACTS[n]) for n in unproved],lemmas=lemmas,complete_finite_projections=traces,local_trace_count=len(traces),native_executed=False,global_kind_invariant_proved=False,general_address_isolation_proved=False,source33_admitted=False,whole_original35_qualified=False,original_assertions_modified=False)

def check_migration(trace):
 allowed={"so_rget","so_state_init","so_fill_range","so_uput","so_copy_range","so_data_base","so_extent_release"}
 need(all(e["operation"]=="call" and e["target"][1] in allowed for e in trace["events"]),"whole migration memory/call effects covered")
 s=("buffer",0);d=("buffer",1);ns=("parameter",2);nc=("parameter",3)
 os=("read","so_rget",s,16,0);oc=("read","so_rget",s,24,0);count=("read","so_rget",s,32,0)
 add=lambda a,b:expr("int.add.wrap",a,b)
 mul=lambda a,b:expr("int.mul.wrap",a,b)
 copies=events(trace,"so_copy_range")
 expected=[(d,s,add(mul(mul(k,ns),64),128),add(mul(mul(k,os),64),128),mul(os,64)) for k in range(8)]
 expected += [(d,s,add(mul(ns,512),128),add(mul(os,512),128),mul(count,16)),(d,s,add(mul(ns,552),144),add(mul(os,552),144),oc)]
 need([e["arguments"] for e in copies]==expected,"eight complete row-kind copies, extent list, and complete original data arena")
 for path in trace["returns"]:
  seq=[trace["events"][i] for i in path["events"]]
  path_copies=[e for e in seq if e["target"][1]=="so_copy_range"]
  need([e["arguments"] for e in path_copies]==expected,"every complete path copies all ten exact intervals in order")
  init_index=next(i for i,e in enumerate(seq) if e["target"][1]=="so_state_init")
  data_index=seq.index(path_copies[-1])
  need(init_index<data_index,"header initialization precedes data copy")
  need(all(i>data_index for i,e in enumerate(seq) if e["target"][1]=="so_extent_release"),"new free extent recorded after complete old data copy")
 initialized=events(trace,"so_state_init");need(len(initialized)==1 and initialized[0]["arguments"]==(d,ns,nc),"actual new geometry initialization")
 extensions=events(trace,"so_extent_release");need(len(extensions)==1 and extensions[0]["arguments"]==(d,oc,expr("int.sub.wrap",nc,oc)),"new free extent begins after the copied old arena")
 need(all(e["arguments"][1] in (32,40) for e in events(trace,"so_uput")),"migration's own header writes are storage-owner offsets, not descriptor offsets")
 fills=events(trace,"so_fill_range");need(len(fills)==1 and fills[0]["arguments"]==(d,add(mul(ns,512),128),mul(add(ns,1),16),0),"new extent-list zeroing interval")
 need(len(copies)==10 and len(trace["events"])==22,"no extra migration call effects")
 return dict(status="PASS_CONDITIONAL_WHOLE_DATA_ARENA_MIGRATION",row_kinds=8,copy_events=10,data_relation="new[139264+(552*new_slots+144)+r] = old[139264+(552*old_slots+144)+r] for all 0 <= r < old_capacity",premises=["1 <= old_slots <= new_slots","0 <= old_capacity <= new_capacity","0 <= free_extent_count <= old_slots+1","Every retained 672-byte descriptor is contained in the original data arena","All lengths/addresses are within bounds and do not wrap","so_extent_release and metadata writes do not modify the old copied data range"],callee_contracts=obligations(trace))

def check_clone(trace):
 need(all(e["operation"]=="buffer.copy_range" or e["operation"]=="call" and e["target"][1] in {"so_rget","so_state_migrate"} for e in trace["events"]),"whole clone memory/call effects covered")
 copies=events(trace,operation="buffer.copy_range");need(len(copies)==2,"exact clone alternatives")
 s=("buffer",0);d=("buffer",1)
 need([e["arguments"] for e in copies]==[(d,s,0,0,139264),(d,s,0,0,("buffer_length",s))] or [e["arguments"] for e in copies]==[(d,s,0,0,("buffer_length",s)),(d,s,0,0,139264)],"unchanged full owner or fixed runtime prefix")
 migrations=events(trace,"so_state_migrate");need(len(migrations)==1 and migrations[0]["arguments"]==(s,d,("parameter",2),("parameter",3)),"migration receives actual old/new owners and requested geometry")
 for p in trace["returns"]:
  seq=[trace["events"][i] for i in p["events"]];cc=[e for e in seq if e["operation"]=="buffer.copy_range"]
  need(len(cc)==1,"exactly one copy per clone path")
  if cc[0]["arguments"][-1]==139264:
   need(seq.index(cc[0])<seq.index(migrations[0]),"prefix copied before migration")
  else:need(not any(e["target"] and e["target"][1]=="so_state_migrate" for e in seq),"same-geometry clone has no migration")
 return dict(status="PASS_CONDITIONAL_CLONE_KIND_PRESERVATION",same_geometry="all original bytes copied unchanged",different_geometry="fixed 139264-byte prefix copied, then actual data arena mapping proved above",callee_contracts=obligations(trace))
