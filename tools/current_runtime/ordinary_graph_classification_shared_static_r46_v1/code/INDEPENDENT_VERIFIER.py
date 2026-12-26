"""Independent complete-body checker for shared ordinary graph classification.

The 239 original instructions are compared as exact ordered HIA bytes.
Only the finite three-boolean transport is interpreted; its complete domain
is exhausted without sampling tensor inputs or opaque read return values.
"""
import hashlib,itertools,json,re
TARGETS=("publicinspect_typed_body_v1","native_f32_owned_graph_query_r46_v1")
HELPER="capacity_graph_classification_shared_r46_v1"
BOOLS=("gcl_f64_group","gcl_sum_selected","gcl_selection_float")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def frozen_function(raw,name,M):
 parsed=M.parse_source(raw,unit=True)
 assert name in parsed["definitions"]
 return parsed["definitions"][name].decode()
def verify_owner(before,after,M,P):
 a=M.parse_source(before,unit=True);b=M.parse_source(after,unit=True)
 assert len(a["definitions"])==113 and len(b["definitions"])==114
 assert set(b["definitions"])-set(a["definitions"])=={HELPER}
 assert {n for n,v in a["definitions"].items()if b["definitions"][n]!=v}==set(TARGETS)
 assert b["imports"]==a["imports"] and list(b["imports"])==list(a["imports"])
 assert all(b["signatures"][n]==v for n,v in a["signatures"].items())
 assert list(b["signatures"])==list(a["signatures"])+[HELPER]
 assert b["exports"]==a["exports"]+[HELPER]
 assert b["signatures"][HELPER]==((b"mutbuf",b"u64",b"u64",b"u64",b"u64",b"bool",b"u64"),(b"u64",b"u64",b"u64"),(b"read",b"trap",b"write"))
 hp=P.parse_whole(b["definitions"][HELPER].decode());assert hp["order"]==["gradfn_classify"]
 hb=hp["blocks"]["gradfn_classify"];assert len(hb["ops"])==244
 assert hb["term"]["kind"]=="ret"and hb["term"]["values"]==["gcl_class12","gcl_prov9","r46_class_flags"]
 assert hp["effects"]==["read","write","trap"] and hp["returns"]==["u64","u64","u64"]
 assert len(hp["params"])==7
 records=[];all_flag_rows=None;original_block=None;actual_wrapper=None
 for name in TARGETS:
  old=P.parse_whole(a["definitions"][name].decode());new=P.parse_whole(b["definitions"][name].decode())
  for key in("name","header","entry","params","returns","effects","order","reachable","dominators"):assert old[key]==new[key],(name,key)
  ob=old["blocks"]["gradfn_classify"];nb=new["blocks"]["gradfn_classify"]
  assert ob["params"]==nb["params"]and ob["term"]==nb["term"]
  if original_block is None:original_block=ob["raw"];actual_wrapper=nb["raw"]
  else:assert original_block==ob["raw"]and actual_wrapper==nb["raw"]
  for bn in old["order"]:
   if bn!="gradfn_classify":assert old["blocks"][bn]["raw"]==new["blocks"][bn]["raw"],(name,bn)
  assert len(ob["ops"])==239 and len(nb["ops"])==10
  assert [o["line"]for o in hb["ops"][:239]]==[o["line"]for o in ob["ops"]]
  defined=set();outer=set()
  for o in ob["ops"]:
   outer.update(set(o["args"])-defined);defined.update(n for n,t in o["outputs"])
  assert outer=={n for n,t in hp["params"]}
  original_types=dict(ob["params"]);assert all(original_types[n]==t for n,t in hp["params"])
  call=nb["ops"][0]
  assert call["op"]=="call"and call["attrs"]=={"function":HELPER}
  assert call["args"]==[n for n,t in hp["params"]]
  assert call["outputs"]==[("gcl_class12","u64"),("gcl_prov9","u64"),("r46_class_return_flags","u64")]
  assert hp["returns"]==[t for n,t in call["outputs"]]
  constant_defs={o["outputs"][0][0]:o["attrs"]["value"]for o in ob["ops"]if o["op"]=="const"}
  assert all(constant_defs[k]==v for k,v in{"gcl_zero":0,"gcl_one":1,"gcl_two":2,"gcl_four":4}.items())
  flag_rows=[]
  for booleans in itertools.product((False,True),repeat=3):
   env={k:constant_defs[k]for k in("gcl_zero","gcl_one","gcl_two","gcl_four")}
   env.update(zip(BOOLS,booleans))
   def evaluate(o):
    assert len(o["outputs"])==1 and set(o["args"])<=set(env)
    aa=[env[x]for x in o["args"]];kind=o["op"];dest,ty=o["outputs"][0]
    if kind=="const":
     assert not aa and set(o["attrs"])=={"value"}and type(o["attrs"]["value"])is int
     value=o["attrs"]["value"]
    else:
     assert o["attrs"]=={}
     if kind=="select":
      assert len(aa)==3 and type(aa[0])is bool and type(aa[1])is int and type(aa[2])is int
      value=aa[1]if aa[0]else aa[2]
     elif kind in("bit.and","bit.or"):
      assert len(aa)==2 and all(type(x)is int and 0<=x<2**64 for x in aa)
      value=aa[0]&aa[1]if kind=="bit.and"else aa[0]|aa[1]
     elif kind=="compare.eq":
      assert len(aa)==2 and all(type(x)is int for x in aa);value=aa[0]==aa[1]
     else:raise AssertionError(("new flag instruction may read, call or trap",kind))
    assert(ty=="u64"and type(value)is int and 0<=value<2**64)or(ty=="bool"and type(value)is bool)
    env[dest]=value
   for o in hb["ops"][239:]:evaluate(o)
   packed=env[hb["term"]["values"][2]];assert 0<=packed<8
   env[call["outputs"][2][0]]=packed
   for o in nb["ops"][1:]:evaluate(o)
   assert tuple(env[v]for v in BOOLS)==booleans
   flag_rows.append(dict(input_booleans=list(booleans),packed=packed,decoded=[env[v]for v in BOOLS]))
  if all_flag_rows is None:all_flag_rows=flag_rows
  else:assert flag_rows==all_flag_rows
  events=[o for o in ob["ops"]if o["op"]=="call"or o["op"].endswith(".checked")]
  assert [e["op"]for e in events]==["call","call","int.shr.checked","call","call"]
  assert [e["attrs"]for e in events if e["op"]=="call"]==[{"function":"dptr"}]+[{"function":"r43_local_getw_scan3920v1_27"}]*3
  records.append(dict(function=name,whole_before=a["definitions"][name].decode(),whole_after=b["definitions"][name].decode(),
   blocks_before=len(old["order"]),blocks_after=len(new["order"]),unchanged_blocks=[bn for bn in old["order"]if bn!="gradfn_classify"],
   original_block=ob["raw"],actual_wrapper=nb["raw"],ordered_opaque_events=events,
   original_branch=ob["term"],new_branch=nb["term"],all239_original_instruction_lines_unchanged=True))
 assert sum(r["blocks_before"]for r in records)==154
 assert sum(len(r["unchanged_blocks"])for r in records)==152
 assert after.count(('{"function":"'+HELPER+'"}').encode())==2
 reverse=after.decode();helper=b["definitions"][HELPER].decode();assert reverse.endswith(helper)
 reverse=reverse[:-len(helper)]
 for name in TARGETS:
  new=b["definitions"][name].decode();old=a["definitions"][name].decode();assert reverse.count(new)==1
  reverse=reverse.replace(new,old)
 old_export=before.decode().splitlines()[1];new_export=after.decode().splitlines()[1]
 assert new_export==old_export[:-1]+","+HELPER+")"and reverse.count(new_export)==1
 reverse=reverse.replace(new_export,old_export);assert reverse.encode()==before
 counts={}
 for label,raw,p in(("before",before,a),("after",after,b)):
  counts[label]=dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(raw))
 assert counts["before"]==dict(functions=113,signatures=241,blocks=1644,instructions=7501,source_bytes=643064)
 assert counts["after"]==dict(functions=114,signatures=242,blocks=1645,instructions=7287,source_bytes=630572)
 return dict(status="PASS_COMPLETE_GRAPH_CLASSIFICATION_SHARING_STATIC_ONLY",before=pin(before),after=pin(after),helper=pin(b["definitions"][HELPER]),
  all154_original_blocks_preserved_by_exact_local_expansion=True,all152_other_blocks_unchanged=True,unchanged_original_functions=111,
  whole_owner_inverse=True,existing_three_result_ABI=True,full_boolean_domain=all_flag_rows,records=records,counts=counts,original14_limits=M.LIMITS,
  original239_instruction_bytes_preserved=True,independent_opaque_returns_preserved=True,first_checked_trap_order_preserved=True,
  extra_native_call_stack_not_qualified=True,new_source_admission=False,compiler_executed=False,full65_cold=False,native_executed=False,
  Torch=False,GC=False,link=False,whole_image_capacity_closed=False,composed_with_other_optimizations=False)
