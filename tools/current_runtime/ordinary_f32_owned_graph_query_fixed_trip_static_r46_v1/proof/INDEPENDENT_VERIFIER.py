import hashlib,json,re
REGIONS=(
 ("gradfn_graph","gradfn_metadata_validate",("gradfn_graph","gradfn_metadata_loop","gradfn_metadata_read"),"r43_local_getw_scan3920v1_27",6),
 ("gradfn_write","gradfn_write_done",("gradfn_write","gradfn_write_loop","gradfn_write_word"),"putw",10))
def content_pin(text):
 raw=text.encode();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def run_region(P,p,entry,stop):
 params=p["blocks"][entry]["params"]
 values=[("arbitrary_input",name,ty)for name,ty in params]
 name=entry;events=[];visits=[];steps=0;branch_decisions=[]
 while name!=stop:
  steps+=1;assert steps<=64,("unexpected region cycle",entry)
  b=p["blocks"][name];assert len(values)==len(b["params"])
  env=dict(zip([n for n,t in b["params"]],values));visits.append(name)
  for op in b["ops"]:
   aa=[env[n]for n in op["args"]]
   if op["op"]=="call":
    assert set(op["attrs"])=={"function"}
    events.append(dict(op="call",type=op["type"],arguments=aa,attrs=op["attrs"],rawattrs=op["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,op["type"])
   else:
    assert op["op"]=="const"or op["op"]in P.PURE,("no omitted checked/opaque operation",op)
    value=P.pure_expression(op["op"],op["type"],aa,op["attrs"])
   env[op["dst"]]=value
  term=b["term"];assert term["kind"]in("jump","branch")
  edge=0
  if term["kind"]=="branch":
   cond=env[term["condition"]]
   assert P.is_constant(cond)and cond[1]=="bool"and type(cond[2])is bool
   edge=0 if cond[2]else 1
   branch_decisions.append(dict(block=name,condition=cond,selected_edge=edge))
  name,actuals=term["edges"][edge]
  values=[env[n]for n in actuals]
 assert len(values)==len(p["blocks"][stop]["params"])
 return dict(events=events,boundary=dict(destination=name,values=values),steps=steps,visited_blocks=visits,branch_decisions=branch_decisions)
def verify(P,before,after):
 b=P.parse_whole(before);a=P.parse_whole(after)
 assert b["header"]==a["header"]and b["entry"]==a["entry"]
 touched={n for row in REGIONS for n in row[2]}
 removed={"gradfn_metadata_loop","gradfn_metadata_read","gradfn_write_loop","gradfn_write_word"}
 assert len(b["blocks"])==56 and len(a["blocks"])==52
 assert a["order"]==[n for n in b["order"]if n not in removed]
 unchanged={}
 for name,bb in b["blocks"].items():
  if name not in touched:
   assert a["blocks"][name]["raw"]==bb["raw"]
   unchanged[name]=content_pin(bb["raw"])
 assert len(unchanged)==50
 seen=set()
 for block in a["blocks"].values():
  for n,t in block["params"]:
   assert n not in seen,("unique function SSA",n);seen.add(n)
  for op in block["ops"]:
   assert op["dst"]not in seen,("unique function SSA",op["dst"]);seen.add(op["dst"])
 rows=[]
 for entry,stop,original_blocks,callee,count in REGIONS:
  assert a["blocks"][entry]["params"]==b["blocks"][entry]["params"]
  assert a["blocks"][stop]["raw"]==b["blocks"][stop]["raw"]
  original_set=set(original_blocks)
  for name,bb in b["blocks"].items():
   if name in original_set:continue
   for dest,actuals in bb["term"].get("edges",[]):
    assert dest not in original_set-{entry},("no external entry to removed loop body",name,dest)
  old=run_region(P,b,entry,stop);new=run_region(P,a,entry,stop)
  assert set(old["visited_blocks"])==original_set
  assert new["visited_blocks"]==[entry]
  assert len(old["events"])==count
  assert all(e["attrs"]=={"function":callee}for e in old["events"])
  assert old["events"]==new["events"],("ordered opaque effects",entry)
  assert old["boundary"]==new["boundary"],("all arbitrary output values",entry)
  assert all(old["events"][:i]==new["events"][:i]for i in range(count+1))
  rows.append(dict(entry=entry,exit=stop,before=old,after=new,
   all_arguments_are_arbitrary_u64_or_opaque_buffers=True,
   each_opaque_result_is_fresh_and_independent=True,
   no_read_stability_or_no_alias_assumption=True,
   complete_trap_and_error_prefixes_preserved=True,
   all_wrap_addresses_and_payload_values_equal=True))
 return dict(status="PASS_COMPLETE_ALL_U64_FIXED_TRIP_REGION_EQUIVALENCE",
  before=content_pin(before),after=content_pin(after),header=b["header"],
  before_blocks=56,after_blocks=52,whole_unchanged_outer_blocks=unchanged,
  global_SSA_unique=True,functions_abi_and_entry_unchanged=True,
  original_dynamic_read_count=6,original_dynamic_write_count=10,
  fixed_trip_regions=rows,arithmetic_FP_geometry_Saved_and_lifecycle_outside_regions_unchanged=True)
