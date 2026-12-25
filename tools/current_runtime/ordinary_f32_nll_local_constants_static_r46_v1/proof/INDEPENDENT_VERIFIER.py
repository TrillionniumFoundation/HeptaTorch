TARGET="classnll3410_forward_reduced"
HELPER="capacity_f32_nll_dimensions_r46_v1"
EXPECTED_BLOCKS={"start","selected","cascade0","cascade1","cascade2","cascade3","cascade4","cascade5","cascade6"}
EXPECTED_MODES={n:(1 if n=="selected"else 0)for n in("start","loop","selected","cascade0","cascade1","cascade2","cascade3","cascade4","cascade5","cascade6")}
def instruction_types(p,signatures):
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert not aa and ty=="u64"
   elif op=="call":
    sig=signatures[o["attrs"]["function"]];assert tuple(aa)==sig[0]and(ty,)==sig[1]
   elif op.startswith("compare."):assert aa==["u64","u64"]and ty=="bool"and not o["attrs"]
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","int.shl.checked","bit.and","bit.or"):assert aa==["u64","u64"]and ty=="u64"and not o["attrs"]
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"
   elif op=="select":assert aa==["bool",ty,ty]
   else:raise AssertionError((bn,o))
   env[o["dst"]]=ty
 return True
def verify(I,before,after,helper,signatures):
 bp,ap,hp=map(I.parse_whole,(before,after,helper))
 assert bp["name"]==ap["name"]==TARGET and hp["name"]==HELPER
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]and bp["entry"]==ap["entry"]
 assert len(bp["blocks"])==23 and max(len(b["params"])for b in bp["blocks"].values())==16
 for p in(bp,ap,hp):instruction_types(p,signatures)
 rows={};changed=[];calls_before=[];calls_after=[];opaque=0;expanded=0;modes={}
 for bn in bp["order"]:
  b,a=bp["blocks"][bn],ap["blocks"][bn];assert b["params"]==a["params"]
  args={n:("arbitrary_block_argument",bn,i,t)for i,(n,t)in enumerate(b["params"])}
  br,_=I.run_block(b,dict(args));ar,_=I.run_block(a,dict(args))
  bx,_=I.run_block(b,dict(args),hp);ax,_=I.run_block(a,dict(args),hp)
  assert br["events"]==ar["events"]and br["term"]==ar["term"],(bn,"opaque boundary")
  assert bx["events"]==ax["events"]and bx["term"]==ax["term"],(bn,"expanded ordered reads")
  if b["raw"]!=a["raw"]:
   changed.append(bn)
   assert bn in EXPECTED_BLOCKS and len(b["ops"])-len(a["ops"])==1
   assert sum(o["op"]=="const"for o in b["ops"])-sum(o["op"]=="const"for o in a["ops"])==1
  else:assert bn not in EXPECTED_BLOCKS
  nonconst_before=[(o["op"],o["type"],o["attrs"],len(o["args"]))for o in b["ops"]if o["op"]!="const"]
  nonconst_after=[(o["op"],o["type"],o["attrs"],len(o["args"]))for o in a["ops"]if o["op"]!="const"]
  assert nonconst_before==nonconst_after
  calls_before.extend(o["attrs"]for o in b["ops"]if o["op"]=="call")
  calls_after.extend(o["attrs"]for o in a["ops"]if o["op"]=="call")
  if bn in EXPECTED_MODES:
   assert len(bx["inlined"])==len(ax["inlined"])==1
   old,new=bx["inlined"][0],ax["inlined"][0]
   assert old["mode"]==new["mode"]==EXPECTED_MODES[bn]
   assert old["events_start"]==new["events_start"]and old["events_end"]==new["events_end"]
   assert new["events_end"]-new["events_start"]==5
   ev=ax["events"][new["events_start"]:new["events_end"]]
   assert [e["attrs"]["function"]for e in ev]==["dptr"]+["r43_local_getw_scan3920v1_19"]*4
   assert ev[2]["arguments"]==ev[3]["arguments"]and ev[2]is not ev[3]
   modes[bn]=dict(before=old,after=new,duplicate96_read_results_independent=True)
  else:assert not bx["inlined"]and not ax["inlined"]
  opaque+=len(br["events"]);expanded+=len(bx["events"])
  rows[bn]=dict(whole_before=b["raw"],whole_after=a["raw"],ordered_opaque_checked_events=br["events"],complete_boundary=br["term"],expanded_original_helper_events=bx["events"],expanded_complete_boundary=bx["term"],all_block_parameters_and_each_opaque_result_arbitrary=True)
 assert set(changed)==EXPECTED_BLOCKS and calls_before==calls_after and len(calls_before)==47
 assert opaque==49 and expanded==89 and set(modes)==set(EXPECTED_MODES)
 assert sum(len(b["ops"])for b in bp["blocks"].values())==120
 assert sum(len(b["ops"])for b in ap["blocks"].values())==111
 return dict(status="PASS_COMPLETE23_BLOCK_ALL_U64_CONSTANT_REUSE_EQUIVALENCE",whole_before=before,whole_after=after,whole_unchanged_helper=helper,blocks=rows,unchanged14_blocks=True,original10_helper_calls=modes,all47_calls_and2_checked_events_preserved=True,ordered_events=opaque,expanded_events=expanded,no_read_stability_fixed_input_rank_or_fixed_data_assumptions=True,old_ABI_and_all_block_parameters_preserved=True,all_typed_edges_returns_FP_errors_and_Saved_semantics_preserved=True)
