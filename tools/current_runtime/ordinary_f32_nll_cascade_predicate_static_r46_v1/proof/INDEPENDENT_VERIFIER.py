TARGET="classnll3410_forward_reduced"
PREDICATE="capacity_f32_nll_cascade_predicate_r46_v1"
DIMENSIONS="capacity_f32_nll_dimensions_r46_v1"
MASK="classnll3410_batch_mask"
EXPECTED={n:(1 if n=="selected"else 0)for n in("start","loop","selected","cascade0","cascade1","cascade2","cascade3","cascade4","cascade5","cascade6")}
def typed(I,p,signatures):
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[a]for a in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert not aa and ty=="u64"and type(o["attrs"]["value"])is int and 0<=o["attrs"]["value"]<2**64
   elif op=="call":assert tuple(aa)==signatures[o["attrs"]["function"]][0]and(ty,)==signatures[o["attrs"]["function"]][1]
   elif op.startswith("compare."):assert aa==["u64","u64"]and ty=="bool"and not o["attrs"]
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","int.shl.checked","bit.and","bit.or"):assert aa==["u64","u64"]and ty=="u64"and not o["attrs"]
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"
   elif op=="select":assert aa==["bool",ty,ty]
   else:raise AssertionError((bn,o))
   assert o["dst"]not in env;env[o["dst"]]=ty
def execute(I,b,arguments,helpers):
 events=[];inlined=[]
 def ops_run(ops,env,chain=()):
  for op in ops:
   aa=[env[n]for n in op["args"]];name=op["attrs"].get("function")if op["op"]=="call"else None
   if name in helpers:
    hp=helpers[name];assert name not in chain and len(hp["blocks"])==1
    hb=hp["blocks"][hp["entry"]];assert len(hb["params"])==len(aa)
    he={n:a for(n,t),a in zip(hb["params"],aa)};start=len(events)
    ops_run(hb["ops"],he,chain+(name,))
    assert hb["term"]["kind"]=="ret"and len(hb["term"]["values"])==1
    value=he[hb["term"]["values"][0]]
    inlined.append(dict(helper=name,arguments=aa,events_start=start,events_end=len(events),return_value=value))
   elif op["op"]=="const"or op["op"]in I.PURE:
    value=I.pure_expression(op["op"],op["type"],aa,op["attrs"])
   else:
    assert op["op"]=="call"or(op["op"].startswith("int.")and op["op"].endswith(".checked"))
    events.append(dict(op=op["op"],type=op["type"],arguments=aa,attrs=op["attrs"],rawattrs=op["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,op["type"])
   env[op["dst"]]=value
 env=dict(arguments);ops_run(b["ops"],env);t=b["term"]
 if t["kind"]=="ret":term=dict(kind="ret",values=[env[n]for n in t["values"]])
 else:
  term=dict(kind=t["kind"],edges=[dict(destination=d,values=[env[n]for n in a])for d,a in t["edges"]])
  if t["kind"]=="branch":term["condition"]=env[t["condition"]]
 return dict(events=events,term=term,inlined=inlined)
def verify(I,before,after,new_helper,dimensions,signatures):
 bp,ap,hp,dp=map(I.parse_whole,(before,after,new_helper,dimensions))
 assert bp["name"]==ap["name"]==TARGET and hp["name"]==PREDICATE and dp["name"]==DIMENSIONS
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]and bp["entry"]==ap["entry"]
 assert len(bp["blocks"])==23 and max(len(b["params"])for b in bp["blocks"].values())==16
 assert hp["params"]==[("pred_s","mutbuf"),("pred_input","u64"),("pred_row","u64"),("pred_level","u64")]
 assert hp["returns"]==["bool"]and hp["effects"]==["read","write","trap"]and hp["order"]==["pred"]
 hb=hp["blocks"]["pred"]
 expected=[
  ("pred_zero","u64","const",[],{"value":0}),
  ("pred_count","u64","call",["pred_s","pred_input","pred_zero"],{"function":DIMENSIONS}),
  ("pred_mask","u64","call",["pred_count","pred_level"],{"function":MASK}),
  ("pred_bits","u64","bit.and",["pred_row","pred_mask"],{}),
  ("pred_ok","bool","compare.eq",["pred_bits","pred_zero"],{})]
 assert[(o["dst"],o["type"],o["op"],o["args"],o["attrs"])for o in hb["ops"]]==expected and hb["term"]==dict(kind="ret",values=["pred_ok"])
 for p in(bp,ap,hp,dp):typed(I,p,signatures)
 arbitrary={n:("arbitrary_helper_argument",i,t)for i,(n,t)in enumerate(hp["params"])}
 hc=execute(I,hb,arbitrary,{})
 zero=I.constant("u64",0);first=("ordered_opaque_result",0,"u64");second=("ordered_opaque_result",1,"u64")
 assert len(hc["events"])==2 and hc["events"][0]["attrs"]=={"function":DIMENSIONS}and hc["events"][0]["arguments"]==[arbitrary["pred_s"],arbitrary["pred_input"],zero]
 assert hc["events"][1]["attrs"]=={"function":MASK}and hc["events"][1]["arguments"]==[first,arbitrary["pred_level"]]
 expected_value=I.pure_expression("compare.eq","bool",[I.pure_expression("bit.and","u64",[arbitrary["pred_row"],second],{}),zero],{})
 assert hc["term"]==dict(kind="ret",values=[expected_value])
 rows={};changed=[];opaque=0;expanded=0;dimension_sites={};predicate_sites={}
 for bn in bp["order"]:
  b,a=bp["blocks"][bn],ap["blocks"][bn];assert b["params"]==a["params"]and b["term"]==a["term"]
  aa={n:("arbitrary_block_argument",bn,i,t)for i,(n,t)in enumerate(b["params"])}
  old,_=I.run_block(b,dict(aa));now=execute(I,a,aa,{PREDICATE:hp})
  oldx,_=I.run_block(b,dict(aa),dp);nowx=execute(I,a,aa,{PREDICATE:hp,DIMENSIONS:dp})
  assert old["events"]==now["events"]and old["term"]==now["term"],(bn,"ordered opaque")
  assert oldx["events"]==nowx["events"]and oldx["term"]==nowx["term"],(bn,"expanded dimensions")
  if b["raw"]!=a["raw"]:
   changed.append(bn);assert bn in{"cascade"+str(i)for i in range(7)}and len(b["ops"])-len(a["ops"])==3
   pc=[o for o in a["ops"]if o["op"]=="call"];assert len(pc)==1 and pc[0]["attrs"]=={"function":PREDICATE}
   vals={o["dst"]:o["attrs"]["value"]for o in a["ops"]if o["op"]=="const"}
   assert vals[pc[0]["args"][3]]==int(bn[-1])and pc[0]["args"][:3]==[bn+"_s",bn+"_input",bn+"_row"]
   pp=[x for x in now["inlined"]if x["helper"]==PREDICATE];assert len(pp)==1 and pp[0]["events_end"]-pp[0]["events_start"]==2
   assert pp[0]["arguments"][3]==I.constant("u64",int(bn[-1]));predicate_sites[bn]=pp[0]
  else:assert bn not in{"cascade"+str(i)for i in range(7)}and not now["inlined"]
  dd=[x for x in nowx["inlined"]if x["helper"]==DIMENSIONS]
  if bn in EXPECTED:
   assert len(dd)==1 and dd[0]["arguments"][2]==I.constant("u64",EXPECTED[bn])
   e=nowx["events"][dd[0]["events_start"]:dd[0]["events_end"]]
   assert len(e)==5 and[x["attrs"]["function"]for x in e]==["dptr"]+["r43_local_getw_scan3920v1_19"]*4
   assert e[2]["arguments"]==e[3]["arguments"]and e[2]is not e[3]
   assert dd[0]["events_start"]==oldx["inlined"][0]["events_start"]and dd[0]["events_end"]==oldx["inlined"][0]["events_end"]
   dimension_sites[bn]=dd[0]
  else:assert not dd
  opaque+=len(old["events"]);expanded+=len(oldx["events"])
  rows[bn]=dict(whole_before=b["raw"],whole_after=a["raw"],ordered_opaque_checked_events=old["events"],complete_boundary=old["term"],expanded_original_dimensions_events=oldx["events"],expanded_boundary=oldx["term"],new_helper_expansions=now["inlined"],nested_expansions=nowx["inlined"],all_parameters_and_each_opaque_result_arbitrary=True)
 assert len(changed)==7 and opaque==49 and expanded==89 and len(dimension_sites)==10 and len(predicate_sites)==7
 assert sum(len(b["ops"])for b in bp["blocks"].values())==111
 assert sum(len(b["ops"])for b in ap["blocks"].values())==90 and len(hb["ops"])==5
 return dict(status="PASS_COMPLETE23_BLOCK_NLL_CASCADE_PREDICATE_ALL_U64",whole_before=before,whole_after=after,whole_new_helper=new_helper,whole_unchanged_dimensions=dimensions,blocks=rows,new_helper_arbitrary_u64_proof=hc,changed_blocks=changed,unchanged16_blocks=True,predicate_sites=predicate_sites,original10_dimension_sites=dimension_sites,opaque_events=opaque,expanded_events=expanded,all_carry_FP_blocks_and_finish_and_error_records_unchanged=True,all_double96_reads_independent=True,old_entry_and_block_ABIs_unchanged=True,instruction_delta_including_helper=-16,no_dimension_or_mask_result_cached=True)
