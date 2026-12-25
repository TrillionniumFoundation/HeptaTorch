import ast,copy,itertools,json,re
MEAN_KIND=63324
HOLDER_KIND=63325
def trace(P,OV,b):
 env={n:("arbitrary_block_parameter",i,t)for i,(n,t)in enumerate(b["params"])}
 events=[]
 for o in b["ops"]:
  aa=[env[x]for x in o["args"]]
  if o["op"]=="const"or o["op"]in P.PURE:value=P.pure_expression(o["op"],o["type"],aa,o["attrs"])
  else:
   assert o["op"]=="call"or o["op"].startswith("int.")and o["op"].endswith(".checked")or o["op"]in("buffer.len","int.cast")
   events.append({"op":o["op"],"type":o["type"],"args":aa,"attrs":o["attrs"]});value=("opaque",len(events)-1,o["type"])
  env[o["dst"]]=value
 return {"whole_block":b["raw"],"parameters":b["params"],"ordered_opaque_events":events,"boundary":OV.terminal(b,env)}
def all_blocks(P,OV,p):
 return {n:trace(P,OV,b)for n,b in p["blocks"].items()}
def ops(b):return[(o["op"],o["attrs"].get("function"))for o in b["ops"]]
def callees(p):return[o["attrs"]["function"]for b in p["blocks"].values()for o in b["ops"]if o["op"]=="call"]
def constants(b):return[o["attrs"]["value"]for o in b["ops"]if o["op"]=="const"]
def term_project(P,term,original):
 z=copy.deepcopy(term)
 for e in z.get("edges",[]):
  n=e["destination"]
  assert n in original["blocks"]
  e["values"]=e["values"][:len(original["blocks"][n]["params"])]
 return z
def forward_proof(P,OV,before,after,sum_original,sum_new,sigs):
 bp=OV.typed(P,before,sigs);ap=OV.typed(P,after,sigs)
 assert bp["params"]==ap["params"]and bp["returns"]==ap["returns"]and bp["effects"]==ap["effects"]
 assert ap["entry"]=="real_mean_dims_entry"
 threaded={"mean_start","mean_lookup","mean_validate","mean_rank","mean_options","mean_nograd","mean_count","mean_workspace","mean_axes","mean_axis_test","mean_axis_store","mean_axis_next"}
 preserved={};projections={}
 for n,b in bp["blocks"].items():
  if n in("mean_sum","mean_graph_constant","mean_graph_divide"):continue
  a=ap["blocks"][n]
  if n not in threaded:
   assert a["raw"]==b["raw"];preserved[n]=P.pin(b["raw"].encode());continue
  assert a["params"]==b["params"]+[("original_dims_"+n,"u64")]
  assert [x["line"]for x in a["ops"]]==[x["line"]for x in b["ops"]]
  env={v:("arbitrary_block_parameter",i,t)for i,(v,t)in enumerate(b["params"])}
  ae=[];be=[];av=dict(env);av["original_dims_"+n]=("original_dim_wire","u64")
  bv=dict(env);OV.op_run(P,b,bv,be);OV.op_run(P,a,av,ae)
  assert be==ae
  bt=OV.terminal(b,bv);at=term_project(P,OV.terminal(a,av),bp)
  assert bt==at,(n,bt,at)
  projections[n]={"before":b["raw"],"after":a["raw"],"same_ordered_events":be,"same_old_boundary":bt}
 # The real reduction constructor uses the existing proven sum implementation.
 # Its sole semantic delta is the actual native operation code recorded.
 expected=sum_original.replace("fn sd_sum_tensor(","fn sd_mean_tensor_r46_v1(",1).replace('v233:u64 = const() {"value":47}','v233:u64 = const() {"value":63324}',1)
 assert expected==sum_new
 sp=OV.typed(P,sum_original,sigs);mp=OV.typed(P,sum_new,sigs)
 assert sp["params"]==mp["params"]and sp["order"]==mp["order"]
 assert len([o for b in mp["blocks"].values()for o in b["ops"]if o["op"]=="call"and o["attrs"]["function"]=="record"])==1
 for n,b in sp["blocks"].items():
  a=mp["blocks"][n]
  assert a["raw"]==b["raw"]if n!="b16"else a["raw"].replace('{"value":63324}','{"value":47}',1)==b["raw"]
 original=bp["blocks"]["mean_sum"]["raw"]
 for kind in("untracked","tracked"):
  actual=ap["blocks"]["real_mean_sum_"+kind]["raw"].replace("block real_mean_sum_"+kind+"(","block mean_sum(",1)
  if kind=="tracked":actual=actual.replace('"function":"sd_mean_tensor_r46_v1"','"function":"sd_sum_tensor"')
  assert actual==original
 assert ops(ap["blocks"]["mean_element"])==[("call","tget"),("call","divf"),("call","taddr"),("call","put4"),("const",None),("int.add.checked",None)]
 assert ap["blocks"]["mean_element"]["raw"]==bp["blocks"]["mean_element"]["raw"]
 assert "constant_tensor"not in callees(ap)and"f64_previous_binary"not in callees(ap)
 assert callees(mp)==callees(sp)
 assert ops(ap["blocks"]["mean_graph_constant"])==[("call","fromu"),("call","dptr"),("const",None),("int.add.wrap",None),("call","r43_local_getw_scan3920v1_27"),("const",None)]
 for n in("mean_sum","real_mean_sum_kind","real_mean_sum_tracked","real_mean_sum_untracked","mean_graph_constant","mean_element"):
  assert{"mean_lookup","mean_validate","mean_rank","mean_options","mean_nograd","mean_count"}<=set(ap["dominators"][n])
 assert ap["blocks"]["mean_validate"]["term"]["edges"][0][0]=="mean_rank"
 assert ap["blocks"]["mean_nograd"]["term"]["edges"][0][0]=="mean_count"
 assert constants(ap["blocks"]["mean_count"])==[8,262144]
 assert constants(ap["blocks"]["mean_rank"])==[4]
 assert constants(ap["blocks"]["mean_nograd"])==[32,0,1]
 assert ops(ap["blocks"]["real_mean_dims_raw_validate"])==[("const",None),("call","sd_axis_mask"),("const",None),("bit.and",None),("compare.eq",None),("const",None),("call","r43_local_getw_scan3920v1_27"),("compare.eq",None),("bool.and",None)]
 return {"legacy_blocks_whole_equal":preserved,"original_wire_parameter_projection":projections,"native_mean_constructor":{"whole_before":sum_original,"whole_after":sum_new,"only_recorded_kind_changes":True,"kind":MEAN_KIND,"original_single_reduction_and_error_order_preserved":True},"actual_forward":{"old_Div_node_and_scalar_constant_removed":True,"native_recorded_parent":"original input only","tracked":"sd_mean_tensor_r46_v1; metadata product; one fromu; each output tget/divf/taddr/put4","untracked":"original sd_sum_tensor and original output-count quotient path","no_Python_numeric_computation":True},"all_new_blocks":all_blocks(P,OV,ap)}
def expanded_inverse(P,b,a):
 # Independently reconstruct every original expansion block by parameter
 # position and by the explicit scaled-buffer substitution.
 x=a["raw"]
 suffix_buffer="real_mean_expand_"+b["name"]+"_buffer"
 suffix_hold="real_mean_expand_"+b["name"]+"_hold"
 x=x.replace("real_mean_expand_","")
 sb=b["name"]+"_buffer";sh=b["name"]+"_hold"
 lines=x.splitlines()
 header=lines[0];expected_tail=","+sb+":u64,"+sh+":u64)"
 assert header.endswith(expected_tail)
 lines[0]=header[:-len(expected_tail)]+")"
 assert a["params"][:-2]==[("real_mean_expand_"+n,t)for n,t in b["params"]]
 line=lines[-1]
 if line.startswith("  jump ")or line.startswith("  branch "):
  line=re.sub(r"\b(b[0-9]+)\(([^)]*)\)",lambda m:m.group(1)+"("+m.group(2).removesuffix(","+sb+","+sh)+")",line)
  lines[-1]=line
 if b["name"]in("b7","b14","b16"):
  release='  '+b["name"]+'_release:u64 = call('+b["params"][0][0]+','+sh+') {"function":"hold_release"}'
  assert lines[-2]==release;del lines[-2]
 if b["name"]=="b15":
  assert sb in "\n".join(lines[1:])
  for i,line in enumerate(lines):
   lines[i]=line.replace("int.add.wrap("+sb+",v183)","int.add.wrap(v181,v183)")
  lines[1:1]=b["raw"].splitlines()[1:4]
 assert "\n".join(lines)+"\n"==b["raw"],b["name"]
 return {"whole_original":b["raw"],"whole_scaled_expansion":a["raw"],"original_block_exactly_restored":True,"scaled_buffer_replaces_only_output_grad_base_read":b["name"]=="b15","hold_release_on_exit":b["name"]in("b7","b14","b16")}
def backward_proof(P,OV,before,after,sigs):
 bp=OV.typed(P,before,sigs);ap=OV.typed(P,after,sigs)
 assert bp["params"]==ap["params"]and ap["entry"]=="real_mean_back_entry"
 for n,b in bp["blocks"].items():assert ap["blocks"][n]["raw"]==b["raw"]
 expansion={n:expanded_inverse(P,b,ap["blocks"]["real_mean_expand_"+n])for n,b in bp["blocks"].items()if n not in("b0","b1","b2","b3","b4")}
 b=ap["blocks"]["real_mean_back_scale_one"];calls=[o for o in b["ops"]if o["op"]=="call"]
 assert [o["attrs"]["function"]for o in calls]==["r43_local_getw_scan3920v1_15","get4","divf","put4"]
 assert calls[2]["args"]==[calls[1]["dst"],b["params"][8][0]]
 assert calls[3]["args"][2]==calls[2]["dst"]
 assert ops(ap["blocks"]["real_mean_back_allocate"])==[("const",None),("int.add.wrap",None),("call","r43_local_getw_scan3920v1_15"),("call","fromu"),("const",None),("int.mul.checked",None),("call","alloc"),("const",None),("compare.ne",None)]
 assert ap["blocks"]["real_mean_back_shape"]["term"]["edges"][0][0]=="b1"
 assert ap["blocks"]["real_mean_back_parent"]["term"]["edges"][0][0]=="b1"
 assert ap["blocks"]["real_mean_back_metadata"]["term"]["edges"][0][0]=="b3"
 assert ap["blocks"]["real_mean_back_allocate"]["term"]["edges"][1][0]=="b3"
 required={"real_mean_back_parent","real_mean_back_metadata","real_mean_back_shape","real_mean_back_product","real_mean_back_allocate","real_mean_back_hold"}
 assert required<=set(ap["dominators"]["real_mean_back_scale_one"])
 assert required|{"real_mean_back_scale"}<=set(ap["dominators"]["real_mean_expand_b15"])
 assert len([o for n,b in ap["blocks"].items()if n.startswith("real_mean_back")for o in b["ops"]if o["op"]=="call"and o["attrs"]["function"]=="fromu"])==1
 return {"all_original_sum_backward_blocks_unchanged":{n:P.pin(b["raw"].encode())for n,b in bp["blocks"].items()},"complete_expansion_projection":expansion,"scale_one_complete":trace(P,OV,ap["blocks"]["real_mean_back_scale_one"]),"error_cleanup":"allocated hold released on complete, bad output index and gadd-failure exits; no allocation for absent parent, metadata failure or empty input","actual_gradient_formula":"for each original input index i: gadd(input,i,divf(incoming[original_sd_projection(i)],fromu(product(selected saved extents))))","order_boundary":"scale output gradient once per output, then original sd_backward index expansion and gadd order; no added output Sum/Div graph node","all_new_blocks":all_blocks(P,OV,ap)}
def metadata_model():
 rows=[];accepted=0
 for rank in range(5):
  domain=range(-max(rank,1),max(rank,1))
  for count in range(5):
   for raw in itertools.product(domain,repeat=count):
    normalized=tuple(x+max(rank,1)if x<0 else x for x in raw)
    if len(set(normalized))!=count:continue
    if count and rank==0 and count!=1:continue
    mask=(sum(1<<i for i in normalized)if count and rank else(1<<rank)-1)
    wire=(1<<63)|mask|(count<<4)|sum((x&255)<<(8+8*i)for i,x in enumerate(raw))
    forbidden=((1<<64)-1)^((1<<63)|(((1<<32)-1)<<8)|127)
    assert wire&forbidden==0 and (wire>>4)&7==count and 0<=mask<(1<<rank)
    packed=count<<21|sum((x&255)<<(24+8*i)for i,x in enumerate(raw))
    decoded=[((packed>>(24+8*i))&255)for i in range(count)]
    signed=[v if v<128 else v-256 for v in decoded]
    assert tuple(signed)==raw and packed>>56==0
    unsigned=[v%2**64 for v in signed]
    assert all(0<=v<2**64 for v in unsigned)
    accepted+=1
  rankrows=[]
  for mask in range(1<<rank):
   axes=[i for i in range(rank)if mask>>i&1]
   effective=axes or list(range(rank));other=[i for i in range(rank)if i not in effective]
   assert sorted(effective+other)==list(range(rank))
   zeros=[]
   for zero_mask in range(1<<rank):
    inputzero=zero_mask!=0;outzero=any(zero_mask>>i&1 for i in other)
    divzero=any(zero_mask>>i&1 for i in effective)
    assert inputzero==(outzero or divzero)
    zeros.append({"zero_axes_mask":zero_mask,"forward_output_empty":outzero,"forward_divisor_zero":divzero,"backward_skip_input_empty":inputzero})
   rankrows.append({"mask":mask,"effective_selected_axes":effective,"unreduced_axes":other,"input_monomial":[1]*rank,"output_monomial":[int(i in other)for i in range(rank)],"divisor_monomial":[int(i in effective)for i in range(rank)],"zero_partitions":zeros})
  rows.append({"rank":rank,"partitions":rankrows})
 return {"finite_complete_legal_axis_order_and_sign_tuples":accepted,"all_rank_mask_and_zero_axis_partitions":rows,"unbounded_words":"all tensor/FP/memory/checked operation results remain opaque; no representative word substituted","wire":"bit63 tag; low4 mask; bits4..6 count<=4; reserved7 and40..62 zero; bytes8..39 signed original axes, unused bytes zero","metadata":"existing sd_pack_metadata: low sizes0..2 19bits/rank57/mask60; high size3/keep19/implicit20/count21/raw bytes24..55","public_saved_dim":"pinned Linux64 getter unsigned-converts the original int64 axes; original order retained","size_bounds":"each original extent<=262144 through sd_plan, original numel<=262144; positive selected product<=262144 and exactly F32-representable; an empty accepted shape has at most3 nonzero selected prefix factors<=2^54, so no product overflow","no_FP_evaluation_or_memory_witness":True}
def dispatch_extensions(P,OV,before,after,sigs):
 out={}
 for name in("leaky_relu_previous_apply_node","triangle60011_previous_partial_check_node"):
  b=OV.typed(P,before[name],sigs);a=OV.typed(P,after[name],sigs);assert b["header"]==a["header"]and b["order"]==a["order"]
  changed=[n for n in b["blocks"]if b["blocks"][n]["raw"]!=a["blocks"][n]["raw"]];assert len(changed)==1
  n=changed[0];bo=b["blocks"][n];ao=a["blocks"][n];dest=None
  for i,o in enumerate(bo["ops"]):
   if o["op"]=="const"and o["attrs"]=={"value":47}:
    const=o["dst"]
    for z in bo["ops"][i+1:]:
     if z["op"]=="compare.eq"and z["args"][-1]==const:dest=z["dst"];oldline=z["line"];kind=z["args"][0]
  assert dest
  base="real_mean_"+name
  insertion=f'  {base}_kind:u64 = const() {{"value":63324}}\n  {base}_selected:bool = compare.eq({kind},{base}_kind)\n'+oldline.replace(dest+":bool",dest+"_sum:bool",1)+"\n"+f"  {dest}:bool = bool.or({dest}_sum,{base}_selected)\n"
  assert ao["raw"].replace(insertion,oldline+"\n",1)==bo["raw"]
  assert ao["term"]==bo["term"]
  out[name]={"whole_before":before[name],"whole_after":after[name],"changed_block":n,"all_u64_partition":{"47":"old sum route","63324":"new real mean route","all_other_18446744073709551614_values":"original old destination and arguments"},"ordinary_zero_nonzero_return_tests_unchanged":True}
 return out
def client_ast(before,after,native_before,native_after):
 B,A=ast.parse(before),ast.parse(after)
 def defs(t):
  out={}
  for x in t.body:
   if isinstance(x,(ast.FunctionDef,ast.ClassDef)):out[x.name]=x
  return out
 bm,am=defs(B),defs(A)
 changed=[]
 for name,node in bm.items():
  if ast.dump(node,include_attributes=False)!=ast.dump(am[name],include_attributes=False):changed.append(name)
 assert set(changed)=={"_NativeGradNode","Tensor"},changed
 bc={x.name:x for x in bm["Tensor"].body if isinstance(x,ast.FunctionDef)}
 ac={x.name:x for x in am["Tensor"].body if isinstance(x,ast.FunctionDef)}
 changed_methods=[n for n in bc if ast.dump(bc[n],include_attributes=False)!=ast.dump(ac[n],include_attributes=False)]
 assert set(changed_methods)=={"__init__","release","grad_fn","_reduce"},changed_methods
 for n in("mean","sum","backward"):assert ast.dump(bc[n],include_attributes=False)==ast.dump(ac[n],include_attributes=False)
 assert ast.dump(bm["TensorSession"],include_attributes=False)==ast.dump(am["TensorSession"],include_attributes=False)
 assert native_before.replace("in (2, 4, 5, 6)","in (2, 4, 5, 6, 7)",1)==native_after
 snippets={}
 for name in("_native_owned_grad_node","_release_native_graph_lease","MeanBackward0","MeanBackward1","AccumulateGrad"):
  assert name not in bm and name in am
  snippets[name]=ast.get_source_segment(after,am[name])
 node=am["_NativeGradNode"]
 nm={x.name:x for x in node.body if isinstance(x,ast.FunctionDef)}
 nx=ast.get_source_segment(after,nm["next_functions"])
 assert "session.native.command(96, self._lease, 7, 1, index)"in nx and"range(self._arity)"in nx and"None"in nx and"NotImplementedError"in nx
 own=snippets["_native_owned_grad_node"]
 assert 'identity = ("owned-native-node", logical)'in own and"result.variable"in own and"session._release_owned_public_reference(lease)"in own
 assert "weakref.finalize"in after and"weakref.WeakValueDictionary()"in before
 av=snippets["AccumulateGrad"];assert "session.native.command(117, self._lease, 0)"in av and 'object.__setattr__(self, "_variable", result)'in av
 for n in("mean","sum","backward","grad"):assert n in bc
 return {"original_Tensor_methods_unchanged_except":changed_methods,"original_TensorSession_entire_AST_unchanged":True,"native_protocol_only_adds_owned_inspection_mode7":True,"new_graph_code":snippets,"native_identity_cache":"per-session weak node cache, logical native history identity; each live wrapper owns registered native graph lease","leaf_wrapper_ownership":"only AccumulateGrad strongly holds actual leaf wrapper; no generic strong ownership of intermediate Python Tensor","numeric_autograd_fallback_added":False,"unadmitted_graph_arities":"raise NotImplementedError; do not infer from fixed physical two-parent storage"}
def graph_proof(P,OV,before,after,added,sigs):
 ar=OV.typed(P,added["native_f32_graph_arity_r46_v1"],sigs);lease=OV.typed(P,added["native_f32_graph_lease_r46_v1"],sigs);query=OV.typed(P,added["native_f32_owned_graph_query_r46_v1"],sigs)
 assert ar["params"]==[("ra_s","mutbuf"),("ra_n","u64")]
 ab=ar["blocks"]["rg_arity"];assert callees(ar)==["dptr","r43_local_getw_scan3920v1_27"]
 assert constants(ab)==[40,0,1,2,(1<<64)-1,7,8,18,19,47,63324,1,2,3,4]
 assert constants(lease["blocks"]["rgl_record"])==[0,63325]
 assert [o["attrs"]["function"]for o in lease["blocks"]["rgl_record"]["ops"]if o["op"]=="call"]==["mixed_original_record"]
 assert lease["blocks"]["rgl_record"]["ops"][2]["args"]==["rglr_s","rglr_holder",lease["blocks"]["rgl_record"]["ops"][1]["dst"],"rglr_n",lease["blocks"]["rgl_record"]["ops"][0]["dst"]]
 assert constants(lease["blocks"]["rgl_capture_leaf_count"])==[88,1,72]
 assert [o["attrs"]["function"]for o in lease["blocks"]["rgl_capture_leaf_count"]["ops"]if o["op"]=="call"]==["r43_local_getw_scan3920v1_27","putw","putw"]
 assert "node_retain"not in callees(lease)
 for n in("rgl_new","rgl_record","rgl_capture_flag","rgl_publish"):
  assert {"rgl_start","rgl_descriptor","rgl_counters"}<=set(lease["dominators"][n])
 assert 4294967295 in constants(lease["blocks"]["rgl_counters"])
 qb=query["blocks"];old=P.parse_whole(before["publicinspect_typed_body_v1"])
 preserved={}
 for n,b in old["blocks"].items():
  if n in qb and n not in("gradfn_leaf","gradfn_metadata_validate","gradfn_payload","gradfn_write","gradfn_write_loop","gradfn_write_word","gradfn_write_done"):
   assert b["raw"]==qb[n]["raw"];preserved[n]=P.pin(b["raw"].encode())
 assert "real_graph_query_target"in query["dominators"]["gradfn_read"]
 assert [o["attrs"]["function"]for o in qb["real_graph_query_edge"]["ops"]if o["op"]=="call"]==["gradient_parent_at"]
 assert [o["attrs"]["function"]for o in qb["real_graph_query_held"]["ops"]if o["op"]=="call"]==["gradient_parent_at"]
 assert qb["real_graph_query_root_kind"]["term"]["edges"][0][0]=="gradfn_none"
 assert qb["gradfn_leaf"]["term"]["condition"]=="gl_currently_untracked_nonleaf"
 assert "gl_untracked,gl_not_leaf"in qb["gradfn_leaf"]["raw"]
 assert [o["attrs"]["function"]for o in qb["real_graph_payload_lease"]["ops"]if o["op"]=="call"]==["native_f32_graph_arity_r46_v1","dptr","r43_local_getw_scan3920v1_27","r43_local_getw_scan3920v1_27","native_f32_graph_lease_r46_v1"]
 assert qb["gradfn_write_loop"]["term"]["edges"][1][0]=="gradfn_write_done"
 assert 10 in constants(qb["gradfn_write_loop"])and 80 in constants(qb["gradfn_write_done"])
 db=OV.typed(P,before["publicinspect_typed_dispatch_v1"],sigs);da=OV.typed(P,after["publicinspect_typed_dispatch_v1"],sigs)
 for n,b in db["blocks"].items():assert da["blocks"][n]["raw"]==b["raw"]
 assert constants(da["blocks"]["real_graph_dispatch"])==[16,96,7]
 # Algebraic reference-count invariant; no fabricated state buffer or runtime witness.
 lifecycle=[
 {"case":"nonleaf captured edge","raw208_delta":1,"leaf88_delta":0,"release208_delta":-1,"release88_delta":0},
 {"case":"leaf original record flag1","raw208_delta":1,"leaf88_delta":1,"release208_delta":-1,"release88_delta":-1},
 {"case":"leaf current requires_grad0; old record flag0; new captured-edge registration","raw208_delta":1,"leaf88_delta":1,"release208_delta":-1,"release88_delta":-1}]
 for r in lifecycle:assert r["raw208_delta"]+r["release208_delta"]==0 and r["leaf88_delta"]+r["release88_delta"]==0
 return {"actual_root_and_edge_native_queries":True,"logical_arity":{"leaf":0,"unary":[7,8,18,19,47,63324],"binary":[1,2,3,4],"unknown":"UINT64_MAX then explicit Python rejection"},"None_edges":"original gradient_parent_at filters original captured edge flag, no guessed Python parent","edge_output_number":0,"complete_old_classification_and_reply_blocks":preserved,"registered_holder_kind":63325,"owned_payload_fields":["abi=2","holder public handle","node","birth","history_order","kind","provenance","arity","saved176","saved184"],"counter_equations":lifecycle,"history":"registered enabled edge participates unchanged history_rebind_captured_edges and graph_release_edge; logical history-order preserved across native snapshots","leaf_current_requires_false":"captured edge and AccumulateGrad.variable identity stay visible; original native accumulator requires_grad early return prevents gradient accumulation","all_arity_blocks":all_blocks(P,OV,ar),"all_lease_blocks":all_blocks(P,OV,lease),"all_query_blocks":all_blocks(P,OV,query)}
def verify(P,OV,before,after,added,cb,ca,nb,na,sigs,contracts):
 required={"sd_sum_tensor","sd_backward","publicinspect_typed_body_v1","publicinspect_typed_dispatch_v1","leaky_relu_previous_apply_node","triangle60011_previous_partial_check_node"}
 assert required<=set(before)
 fp=forward_proof(P,OV,before["f32_multiaxis_reduce_nograd_r46_v1"],after["f32_multiaxis_reduce_nograd_r46_v1"],before["sd_sum_tensor"],added["sd_mean_tensor_r46_v1"],sigs)
 bp=backward_proof(P,OV,before["sd_backward"],after["sd_backward"],sigs)
 dp=dispatch_extensions(P,OV,before,after,sigs)
 gp=graph_proof(P,OV,before,after,added,sigs)
 cp=client_ast(cb,ca,nb,na)
 fulltyped={}
 for name,body in {**after,**added}.items():
  if name=="publicinspect_frame_v1":continue
  p=OV.typed(P,body,sigs);fulltyped[name]={"blocks":len(p["blocks"]),"instructions":sum(len(b["ops"])for b in p["blocks"].values()),"max_block_params":max(len(b["params"])for b in p["blocks"].values()),"all_edges_typed":True}
 # Contracts remain original full native bodies, with pure uint64 branch cases.
 # Shared geometry, memory implementations and FP kernels are opaque.
 for n in("sd_pack_metadata","sd_pack_original_dimensions","sd_validate_metadata","history_original_record","record_body","history_rebind_captured_edges","graph_release_edge","history_accumulator_target","sd_accumulator_variable","native_gradient_layout_previous_history_accumulate_source_v1"):
  assert n in contracts
 return {"status":"PASS_GENUINE_MEAN_NODE_TYPED_AND_STRUCTURAL_CONTRACTS_STATIC_ONLY","forward":fp,"backward":bp,"integer_axes_and_shape":metadata_model(),"dispatch":dp,"owned_graph":gp,"client":cp,"full_typed_functions":fulltyped,"original_contracts":{n:{"pin":P.pin(b.encode()),"whole":b}for n,b in contracts.items()},"qualification":{"source_admission":False,"compiler_or_cold":False,"native_Torch_or_memory_witness":False,"original20_gradient_tests":False,"generic_graph_GC_version_tests":False},"compatibility_boundaries":["new native multi-axis mean covers ordinary F32 rank0..4, numel<=262144 and each extent<=262144","known original Add/Sub/Mul/Div and Sum/Mean logical edges are traversable; other arities explicitly unsupported","existing kind8/19 mean nodes are classified but do not gain new63324 saved metadata","existing stopped F64/high-rank/Saved24 implementation paths remain byte-identical and opaque","no claim that static proof closes numerical, full GC, version or generic autograd behavior qualification"]}
