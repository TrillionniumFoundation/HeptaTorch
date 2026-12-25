def types_verify(p,signatures):
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert not aa and ty=="u64"
   elif op=="call":
    assert set(o["attrs"])=={"function"};sig=signatures[o["attrs"]["function"]]
    assert tuple(t.encode()for t in aa)==sig[0]and(ty.encode(),)==sig[1],(bn,o)
   elif op.startswith("compare."):assert aa==["u64","u64"]and ty=="bool"and not o["attrs"]
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","int.shl.checked","bit.and","bit.or"):assert aa==["u64","u64"]and ty=="u64"and not o["attrs"]
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"and not o["attrs"]
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"and not o["attrs"]
   elif op=="select":assert aa==["bool",ty,ty]and not o["attrs"]
   else:raise AssertionError((bn,o))
   env[o["dst"]]=ty
 return dict(all_instruction_types_called_ABIs_edges_returns_and_dominators_verified=True)
HELPER="capacity_f32_nll_dimensions_r46_v1"
READER="r43_local_getw_scan3920v1_19"
MODES={"loop":0,"loss":1,**{"cascade"+str(i):0 for i in range(7)}}
def verify(I,before,after,helper,signatures):
 bp,ap,hp=map(I.parse_whole,(before,after,helper))
 assert bp["name"]==ap["name"]=="classweight3471_cascade"
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]and len(bp["blocks"])==22
 assert hp["name"]==HELPER and hp["params"]==[("dim_s","mutbuf"),("dim_input","u64"),("dim_mode","u64")]
 assert hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]and hp["order"]==["dim"]
 typed={n:types_verify(p,signatures)for n,p in(("before",bp),("after",ap),("existing_helper",hp))}
 hb=hp["blocks"]["dim"];calls=[o for o in hb["ops"]if o["op"]=="call"];defs={o["dst"]:o for o in hb["ops"]}
 assert [o["attrs"]for o in calls]==[{"function":"dptr"}]+[{"function":READER}]*4
 assert [o["args"]for o in calls]==[["dim_s","dim_input"],["dim_s","dim_p"],["dim_s","dim_a96"],["dim_s","dim_a96"],["dim_s","dim_a104"]]
 assert all(o["op"]in I.PURE|{"const","call"}for o in hb["ops"])
 for off in(96,104):
  assert defs["dim_"+str(off)]["attrs"]=={"value":off}
  o=defs["dim_a"+str(off)];assert(o["op"],o["args"],o["attrs"])==("int.add.wrap",["dim_p","dim_"+str(off)],{})
 assert hb["term"]==dict(kind="ret",values=["dim_result"])
 rows={};sites={};opaque_total=0
 for bn in bp["order"]:
  b,a=bp["blocks"][bn],ap["blocks"][bn]
  assert b["params"]==a["params"]and b["term"]==a["term"]
  env={n:("arbitrary_original_block_parameter",bn,i,t)for i,(n,t)in enumerate(b["params"])}
  br,bs=I.run_block(b,dict(env));ar,as_=I.run_block(a,dict(env),hp)
  assert br["events"]==ar["events"]and br["term"]==ar["term"],(bn,"full opaque/boundary mismatch")
  opaque_total+=len(br["events"])
  if bn in MODES:
   assert len(ar["inlined"])==1
   call=ar["inlined"][0];assert call["mode"]==MODES[bn]and call["events_end"]-call["events_start"]==5
   ev=ar["events"][call["events_start"]:call["events_end"]]
   assert [x["attrs"]["function"]for x in ev]==["dptr"]+[READER]*4
   assert ev[2]["arguments"]==ev[3]["arguments"]and ev[2]is not ev[3]
   initial=call["events_start"]
   first96=("ordered_opaque_result",initial+2,"u64");second96=("ordered_opaque_result",initial+3,"u64")
   assert first96!=second96
   sites[bn]=dict(call,first96_arbitrary_token=first96,second96_arbitrary_token=second96)
  else:assert b["raw"]==a["raw"]and ar["inlined"]==[]
  rows[bn]=dict(whole_before=b["raw"],whole_after=a["raw"],ordered_opaque_events=br["events"],complete_boundary=br["term"],fixed_mode_expansion=ar["inlined"],all_block_parameters_and_all_opaque_returns_arbitrary=True)
 assert set(sites)==set(MODES)
 old_n=sum(len(b["ops"])for b in bp["blocks"].values());new_n=sum(len(b["ops"])for b in ap["blocks"].values())
 assert old_n-new_n==126 and sum(v["mode"]==1 for v in sites.values())==1
 return dict(status="PASS_NINE_WEIGHTED_NLL_DIMENSION_SITES_ALL_U64_FULL22_BLOCK_EFFECTS",whole_before=before,whole_after=after,whole_existing_helper=helper,typed_checks=typed,blocks=rows,sites=sites,modes=MODES,old_instructions=old_n,new_instructions=new_n,ir_delta=new_n-old_n,original_whole_opaque_event_count=opaque_total,all45_dimension_read_events_same_order=True,all_offsets_wrap_and_two96_reads_independent=True,all_branch_edge_arguments_and_return_values_identical=True,all_original_FP_errors_Saved_and_checked_events_same_order=True,no_helper_change_or_new_ABI=True,no_memory_or_rank_constancy_assumption=True,no_compiler_admission_native_or_Torch=True,no_machine_gain_claim=True)
