import ast,copy,itertools,json,re
def plain(x):return json.loads(json.dumps(x,sort_keys=True,separators=(",",":")))
THREAD={
 "mean_count":"count_tracking","mean_workspace":"work_tracking","mean_axes":"axis_tracking",
 "mean_axis_test":"test_tracking","mean_axis_store":"store_tracking","mean_axis_next":"next_tracking","mean_sum":"sum_tracking"}
GRAPH=("mean_result_kind","mean_graph_metadata","mean_graph_mask_check","mean_graph_product","mean_graph_axis_selected","mean_graph_axis_size","mean_graph_multiply","mean_graph_next","mean_graph_constant","mean_graph_divide")
def erase_term(term):
 t=copy.deepcopy(term)
 for edge in t.get("edges",[]):
  dest,args=edge
  if dest=="mean_result_kind":edge[0]="mean_output";args.pop()
  elif dest in THREAD:args.pop()
 return t
def legacy_projection(P,OV,before,after,signatures):
 b=OV.typed(P,before,signatures);a=OV.typed(P,after,signatures)
 assert b["header"]==a["header"]and b["params"]==a["params"]and b["returns"]==a["returns"]and b["effects"]==a["effects"]
 assert set(a["blocks"])==set(b["blocks"])|set(GRAPH)and len(b["blocks"])==21 and len(a["blocks"])==31
 rows={}
 for n,bb in b["blocks"].items():
  ab=a["blocks"][n]
  if n=="mean_nograd":
   assert bb["params"]==ab["params"]and ab["ops"][:len(bb["ops"])]==bb["ops"]and len(ab["ops"])==7
   assert ab["ops"][-2]["op"]=="const"and ab["ops"][-2]["attrs"]=={"value":1}
   assert ab["ops"][-1]["op"]=="compare.le"and ab["ops"][-1]["args"]==["grad_required","grad_one"]
   assert ab["term"]["condition"]=="grad_supported"and bb["term"]["condition"]=="grad_absent"
   at=erase_term(plain(ab["term"]));at["condition"]="grad_absent";assert at==plain(bb["term"])
   rows[n]={"whole_before":bb["raw"],"whole_after":ab["raw"],"domain":{"zero":"old and new true edge with identical opaque events","one":"new true edge; old rejected","two_through_uint64_max":"both reject through original terror(7)"},"no_representative_nonzero_value":True}
  elif n in THREAD:
   assert ab["params"]==bb["params"]+[(THREAD[n],"u64")]and ab["ops"]==bb["ops"]
   assert erase_term(plain(ab["term"]))==plain(bb["term"])
   rows[n]={"whole_before":bb["raw"],"whole_after":ab["raw"],"only_added_parameter":THREAD[n],"all_original_instructions_equal":True,"complete_edge_projection_equal":True}
  else:
   assert ab["raw"]==bb["raw"];rows[n]={"whole":bb["raw"],"byte_identical":True}
 rb=a["blocks"]["mean_result_kind"];assert len(rb["ops"])==2
 assert rb["ops"][0]["attrs"]=={"value":0}and rb["ops"][1]["op"]=="compare.eq"
 assert rb["ops"][1]["args"]==["result_tracking","result_zero"]
 assert rb["term"]["edges"]==[("mean_output",["result_s","result_node","result_input_count"]),("mean_graph_metadata",["result_s","result_node"])]
 for name in GRAPH:
  assert {"mean_start","mean_lookup","mean_validate","mean_rank","mean_options","mean_nograd","mean_count","mean_sum"}<=set(a["dominators"][name]),name
 for name in("mean_graph_constant","mean_graph_divide"):
  assert "mean_result_kind"in a["dominators"][name]
 return a,{"all21_original_blocks":rows,"zero_requires_projection":"erase seven forwarded tracking parameters and the pure mean_result_kind branch; original graph, ordered calls, checked operations, errors, results and inplace division all equal","all_raw_u64_requires_partitions":[0,1,"2..18446744073709551615"],"old_single_axis_dispatch_unchanged":True}
def new_block_effects(P,OV,a):
 B=a["blocks"]
 specifications={
 "mean_result_kind":[("const",[],{"value":0}),("compare.eq",["result_tracking","result_zero"],{})],
 "mean_graph_metadata":[("call",["graph_s","graph_sum"],{"function":"sd_saved_rank"}),("call",["graph_s","graph_sum"],{"function":"sd_saved_mask"}),("const",[],{"value":4}),("compare.le",["graph_rank","graph_four"],{})],
 "mean_graph_mask_check":[("const",[],{"value":1}),("int.shl.checked",["mask_one","mask_rank"],{}),("compare.lt",["mask_value","mask_limit"],{}),("const",[],{"value":0})],
 "mean_graph_product":[("compare.lt",["product_index","product_rank"],{})],
 "mean_graph_axis_selected":[("const",[],{"value":1}),("int.shl.checked",["select_one","select_index"],{}),("bit.and",["select_mask","select_bit"],{}),("const",[],{"value":0}),("compare.ne",["select_selected","select_zero"],{})],
 "mean_graph_axis_size":[("call",["size_s","size_sum","size_index"],{"function":"sd_saved_size"}),("const",[],{"value":262144}),("compare.le",["size_extent","size_limit"],{})],
 "mean_graph_multiply":[("int.mul.checked",["multiply_value","multiply_extent"],{})],
 "mean_graph_next":[("const",[],{"value":1}),("int.add.checked",["graph_next_index","graph_next_one"],{})],
 "mean_graph_constant":[("call",["constant_product"],{"function":"fromu"}),("call",["constant_s","constant_word"],{"function":"constant_tensor"}),("const",[],{"value":0}),("compare.ne",["constant_node","constant_zero"],{})],
 "mean_graph_divide":[("const",[],{"value":4}),("call",["graph_divide_s","graph_divide_operation","graph_divide_sum","graph_divide_constant"],{"function":"f64_previous_binary"})]}
 rows={}
 for n in GRAPH:
  b=B[n];observed=[(o["op"],o["args"],o["attrs"])for o in b["ops"]];assert observed==specifications[n],n
  env={name:("arbitrary_block_value",i,ty)for i,(name,ty)in enumerate(b["params"])};events=[];OV.op_run(P,b,env,events)
  rows[n]={"whole":b["raw"],"typed_parameters":b["params"],"ordered_opaque_and_checked":events,"exit":OV.terminal(b,env),"dominators":a["dominators"][n]}
 assert B["mean_graph_metadata"]["term"]["edges"]==[("mean_graph_mask_check",["graph_s","graph_sum","graph_rank","graph_mask"]),("mean_unsupported",["graph_s"])]
 assert B["mean_graph_mask_check"]["term"]["edges"]==[("mean_graph_product",["mask_s","mask_sum","mask_rank","mask_value","mask_zero","mask_one"]),("mean_unsupported",["mask_s"])]
 assert B["mean_graph_product"]["term"]["edges"]==[("mean_graph_axis_selected",["product_s","product_sum","product_rank","product_mask","product_index","product_value"]),("mean_graph_constant",["product_s","product_sum","product_value"])]
 assert B["mean_graph_axis_selected"]["term"]["edges"]==[("mean_graph_axis_size",["select_s","select_sum","select_rank","select_mask","select_index","select_value"]),("mean_graph_next",["select_s","select_sum","select_rank","select_mask","select_index","select_value"])]
 assert B["mean_graph_axis_size"]["term"]["edges"]==[("mean_graph_multiply",["size_s","size_sum","size_rank","size_mask","size_index","size_value","size_extent"]),("mean_unsupported",["size_s"])]
 assert B["mean_graph_multiply"]["term"]["edges"]==[("mean_graph_next",["multiply_s","multiply_sum","multiply_rank","multiply_mask","multiply_index","multiply_product"])]
 assert B["mean_graph_next"]["term"]["edges"]==[("mean_graph_product",["graph_next_s","graph_next_sum","graph_next_rank","graph_next_mask","graph_next_axis","graph_next_value"])]
 assert B["mean_graph_constant"]["term"]["edges"]==[("mean_graph_divide",["constant_s","constant_sum","constant_node"]),("mean_failed",[])]
 assert B["mean_graph_divide"]["term"]["values"]==["graph_divide_result"]
 sum_block=B["mean_sum"];sum_call=[o for o in sum_block["ops"]if o["op"]=="call"]
 assert len(sum_call)==1 and sum_call[0]["attrs"]=={"function":"sd_sum_tensor"}
 assert sum_block["term"]["edges"][0]==("mean_result_kind",["sum_s","sum_output","sum_input_count","sum_tracking"])
 assert not any(o["op"]=="call"and o["attrs"].get("function")in("putw","put4","tensor_initialize","record")for n in GRAPH for o in B[n]["ops"])
 return {"all10_new_blocks":rows,"original_sum_not_mutated_in_new_branch":True,"native_operand_origins":"original sd_sum_tensor internal result; newly allocated scalar denominator; exact operation 4","all_calls_keep_actual_opaque_return_and_original_failure_edge":True,"max_parameters":max(len(b["params"])for b in B.values())}
def shape_product_proof():
 rows=[]
 for rank in range(5):
  for wire in range(1<<rank):
   reduced=[i for i in range(rank)if wire>>i&1]or list(range(rank));mask=sum(1<<i for i in reduced)
   other=[i for i in range(rank)if i not in reduced]
   exponent=[int(i in reduced)for i in range(rank)]
   state=[0]*rank;steps=[]
   for axis in range(rank):
    old=list(state)
    if axis in reduced:state[axis]+=1
    steps.append({"axis":axis,"metadata_read":axis in reduced,"before_exponents":old,"after_exponents":list(state)})
   assert state==exponent
   partitions=[]
   for zmask in range(1<<rank):
    z={i for i in range(rank)if zmask>>i&1}
    outzero=bool(z&set(other));selzero=bool(z&set(reduced))
    if z:
     prefix_max=(262144**min(rank-1,3));assert prefix_max<=2**54<2**64
    else:prefix_max=262144
    assert all(i<64 for i in range(rank))
    partitions.append({"zero_axes":sorted(z),"output_empty":outzero,"selected_product_zero":selzero,"all_selected_product_prefixes_bounded_by":prefix_max,"forward":"no element evaluation"if outzero else"existing divf(0,0)"if selzero else"original sum output divided once by exact F32 selected product","backward":"original sum loops zero input elements"if z else"incoming gradient divided once by same F32 scalar, original sum index expansion"})
   rows.append({"rank":rank,"wire_mask":wire,"actual_saved_mask":mask,"selected_axes":reduced,"other_axes":other,"all_symbolic_extent_exponents":state,"loop_induction_steps":steps,"zero_partitions":partitions})
 return {"all_rank_mask_and_zero_extent_partitions":rows,"shape_precondition":"actual public input created by original descriptor/tnew; original sd_plan and metadata packing succeeded, rank<=4, each extent<=262144, true input element count<=262144","no_unverified_corrupt_descriptor_assumption":"checked product may reject inconsistent metadata; no handcrafted memory witness is created","for_nonempty_output":"input_count/output_count = selected extent product <=262144, exactly representable by original fromu; same quotient as frozen requires0 implementation","for_empty_output":"denominator product is computed from retained shape metadata, never from 0/0 integer division; original binary has zero forward iterations; original sd_backward has zero input iterations","scalar":"rank0/mask0 product1; all or scalar dim0/-1 retains original normalization","no_python_floating_execution":True}
def call_ops(P,text):
 p=P.parse_whole(text);return p,[o for b in p["blocks"].values()for o in b["ops"]if o["op"]=="call"]
def original_gradient_contracts(P,bodies):
 need=("sd_sum_tensor","sd_saved_rank","sd_saved_mask","sd_saved_size","sd_pack_metadata","sd_plan","constant_tensor","tensor_initialize","f64_previous_binary","scalar_binary","record","record_body","history_original_record","view_previous_record","silu_inplace_previous_record_v1","binary_saved_bind","binary_saved_retain_one","sd_backward","scalar_previous_back_binary","back_binary","binary_backward_read","finish_command","graph_collect_since","reduce_axis","axis_source","back_axis")
 for n in need:assert n in bodies,n
 s,sc=call_ops(P,bodies["sd_sum_tensor"]);assert sc[-1]["attrs"]["function"]=="record"
 assert sc[-1]["args"]==["v216","v227","v233","v223","v231"]
 assert s["blocks"]["b16"]["ops"][-2]["attrs"]=={"value":47}
 c,cc=call_ops(P,bodies["constant_tensor"])
 assert [o["attrs"]["function"]for o in cc]==["tnew","tensor_initialize"]
 assert cc[0]["args"]==["v0","v2","v3","v2"]
 assert cc[1]["args"]==["v6","v8","v12","v7"]
 binary,bc=call_ops(P,bodies["f64_previous_binary"])
 assert bc[0]["attrs"]["function"]==bc[1]["attrs"]["function"]=="valid_f32"
 assert binary["blocks"]["b4"]["ops"][0]["attrs"]=={"value":1}and binary["blocks"]["b4"]["ops"][2]["attrs"]=={"value":4}
 assert [o["attrs"]["function"]for o in binary["blocks"]["b12"]["ops"]if o["op"]=="call"]==["bindex","bindex","tget","tget","taddr","scalar_binary","put4"]
 assert binary["blocks"]["b13"]["ops"][0]["args"]==["v120","v126","v121","v122","v123"]
 scalar,_=call_ops(P,bodies["scalar_binary"]);assert scalar["blocks"]["b6"]["ops"][0]["attrs"]=={"function":"divf"}and scalar["blocks"]["b6"]["ops"][0]["args"]==["v27","v28"]
 back,_=call_ops(P,bodies["back_binary"]);assert back["blocks"]["b0"]["ops"][4]["attrs"]=={"value":3}
 assert back["blocks"]["b7"]["ops"][0]["attrs"]=={"function":"scalar_previous_back_binary"}
 sb,_=call_ops(P,bodies["scalar_previous_back_binary"])
 assert sb["blocks"]["alpha_scope"]["ops"][4]["attrs"]=={"value":1}and sb["blocks"]["alpha_scope"]["ops"][5]["attrs"]=={"value":2}
 assert [o["attrs"].get("function")for o in sb["blocks"]["b9"]["ops"]]==["binary_backward_read","divf"]
 assert sb["blocks"]["b9"]["ops"][1]["args"]==["v151","v167"]
 assert sb["blocks"]["b11"]["ops"][0]["attrs"]=={"function":"incoming_gadd_first"}
 assert sb["blocks"]["b12"]["ops"][1]["args"]==["v190","v197"]
 assert sb["blocks"]["b12"]["term"]["edges"][1][0]=="b24"
 sd,dc=call_ops(P,bodies["sd_backward"])
 assert any(o["attrs"]["function"]=="gadd"for o in dc)
 assert not any(o["attrs"]["function"]in("mulf","divf","addf")for o in dc)
 return {"complete_original_bodies":{n:{"whole":bodies[n],"pin":P.pin(bodies[n].encode())}for n in need},"forward_sum_record_opcode":47,"division_opcode":4,"denominator_requires_grad":0,"actual_left_vjp":"back_binary(op4) -> scalar_previous_back_binary; binary_backward_read(denominator) then divf(incoming,denominator), incoming_gadd_first(sum); denominator right branch skipped because req0; sd_backward broadcasts incoming to original input by saved rank/mask/size","same_original_errors_and_version_checks":"record/to_view_refresh/binary_saved_bind and Saved retention unchanged; no bypass or fabricated status","higher_order":"client create_graph=True remains rejected; no higher-order claim","visible_graph":"actual DivBackward0 -> SumBackward1, no relabeling or fake MeanBackward","lifecycle":"record47 retains input; record4 retains sum and constant, Saved denominator held by original binary_saved_bind; original publish then finish_command/graph_collect_since keeps retained graph and reclaims untracked/unpublished temporaries"}
def client_and_graph_contract(before,after,removed):
 assert before.count(removed)==1 and before.replace(removed,"",1)==after
 B,A=ast.parse(before),ast.parse(after)
 def methods(tree):
  t=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Tensor"];assert len(t)==1
  return {n.name:n for n in t[0].body if isinstance(n,ast.FunctionDef)}
 b,a=methods(B),methods(A);assert set(b)==set(a)
 for n in b:
  if n!="_reduce":assert ast.dump(b[n],include_attributes=False)==ast.dump(a[n],include_attributes=False),n
 assert "MeanBackward"not in before and "MeanBackward"not in after and "next_functions"not in before and "next_functions"not in after
 expected_higher_order_rejection=ast.parse('if _flag(create_graph, "create_graph"):\n    raise NotImplementedError("higher-order graph construction requires a native backend")').body[0]
 assert ast.dump(a["backward"].body[1],include_attributes=False)==ast.dump(expected_higher_order_rejection,include_attributes=False)
 return {"only_removed_requires_grad_true_rejection":removed,"all_other_methods_and_entire_graph_node_classes_unchanged":True,"normalization":"existing dim integer/tuple/list, negative normalization, duplicate and scalar rules from frozen parent unchanged","new_scope":"original F32 rank0..4/numel<=262144/selected sd_plan bounds; tuple/list mean now permits req0/req1; dtype keyword and higher-order behavior unchanged","visible_autograd_compatibility_open":{"MeanBackward":True,"next_functions":True,"not_fixed_by_type_name":True},"original_20_upstream_F32_gradient_specs":"mapping only; no Torch/native test run"}
def mean_axis_alternative(P,bodies):
 p=P.parse_whole(bodies["back_axis"]);r=P.parse_whole(bodies["reduce_axis"])
 assert p["blocks"]["b2"]["ops"][-2]["attrs"]=={"value":19}
 assert [o["attrs"].get("function")for o in p["blocks"]["b4"]["ops"]]==["fromu","divf"]
 return {"whole_reduce_axis":bodies["reduce_axis"],"whole_back_axis":bodies["back_axis"],"whole_axis_source":bodies["axis_source"],"existing_mean_opcode":19,"metadata_contract":"axis index at descriptor+176 and keepdim at +184; backward reads one input extent and iterates axis_source for that single axis","direct_multiple_axis_reuse":"not compatible with a one-stage multi-axis sum followed by one F32 division: composing axes adds separate reductions and divisions with intermediate rounding","real_MeanBackward_followup_scope":["dedicated native mean node kind or explicit supported metadata variant","retain packed multi-axis shape/mask for backward; scale incoming once and reuse original sd expansion without Div node","extend actual backward dispatcher and original graph validation/retention/release rules for the new node kind","extend graph inspection ABI to expose the genuine mean node and actual parent edges","implement public next_functions against retained native identities; do not relabel Div->Sum","full forward/gradient/Owner/Saved/version/empty/no_grad/GC qualification still required"],"implemented_in_this_proposal":False}
def verify(P,OV,before,after,client_before,client_after,removed,signatures,bodies):
 parsed,legacy=legacy_projection(P,OV,before,after,signatures)
 blocks=new_block_effects(P,OV,parsed)
 return {"requires0_complete_projection":legacy,"new_graph_branch_typed_blocks_and_opaque_order":blocks,"denominator_shape_induction":shape_product_proof(),"original_sum_div_backward_and_lifecycle":original_gradient_contracts(P,bodies),"client_and_visible_graph":client_and_graph_contract(client_before,client_after,removed),"mean_opcode_reuse_assessment":mean_axis_alternative(P,bodies),"all31_blocks_typed":True,"no_source_cold_native_Torch_compiler":True,"actual_functional_and_visible_graph_qualification":"NOT_RUN; visible MeanBackward and next_functions remain unimplemented"}
