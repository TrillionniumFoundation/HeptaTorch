import collections,re
def canonical(P,text):
 f=P.parse_whole(text);out={}
 for name,b in f["blocks"].items():
  values={v:("parameter",i,t)for i,(v,t)in enumerate(b["params"])};ops=[]
  for i,x in enumerate(b["ops"]):
   args=[values[v]for v in x["args"]]
   ops.append({"ordinal":i,"type":x["type"],"opcode":x["op"],"arguments":args,"raw_attributes":x["rawattrs"]})
   values[x["dst"]]=("instruction",i,x["type"])
  t=b["term"]
  if t["kind"]=="ret":term={"kind":"ret","arguments":[values[v]for v in t["values"]]}
  else:
   term={"kind":t["kind"],"edges":[{"destination":n,"arguments":[values[v]for v in a]}for n,a in t["edges"]]}
   if t["kind"]=="branch":term["condition"]=values[t["condition"]]
  out[name]={"parameter_types":[t for v,t in b["params"]],"operations":ops,"terminator":term}
 return f,out
def verify(P,before,after,sigs):
 a,ca=canonical(P,before);b,cb=canonical(P,after)
 assert a["header"]==b["header"]and a["entry"]==b["entry"]and a["params"]==b["params"]and a["effects"]==b["effects"]and a["returns"]==b["returns"]
 assert ca==cb and set(a["blocks"])==set(b["blocks"])and a["reachable"]==b["reachable"]and a["dominators"]==b["dominators"]
 assert b["order"]==a["order"]
 all_values=[];calls=[]
 for bn,z in b["blocks"].items():
  all_values.extend(v for v,t in z["params"]);all_values.extend(x["dst"]for x in z["ops"])
  for i,x in enumerate(z["ops"]):
   if x["op"]=="call":
    fn=x["attrs"]["function"];assert fn in sigs
    assert [z["types"][v]for v in x["args"]]==sigs[fn][0]and[x["type"]]==sigs[fn][1],(b["name"],bn,fn)
    calls.append({"block":bn,"ordinal":i,"callee":fn,"typed_arguments":[z["types"][v]for v in x["args"]],"return_type":x["type"]})
 assert len(all_values)==len(set(all_values))
 assert len(b["params"])<=16 and max(len(z["params"])for z in b["blocks"].values())<=16 and len(b["blocks"])<=256
 for bn,z in b["blocks"].items():
  for dst,args in z["term"].get("edges",[]):assert dst!=b["entry"],(b["name"],bn)
 return {"function":b["name"],"header":b["header"],"blocks":len(b["blocks"]),"instructions":sum(len(z["ops"])for z in b["blocks"].values()),"all_u64_and_opaque_event_equivalence":"complete block-local SSA position bijection; no arithmetic rewriting, no representative values","complete_original_canonical_blocks":ca,"complete_after_canonical_blocks":cb,"all_typed_calls":calls,"entry_and_original_physical_block_order_unchanged":True,"all_function_value_definitions_unique":True,"no_inbound_entry_edges":True,"all_original_terminator_destinations_and_argument_positions_equal":True,"all_original_reachability_and_dominators_equal":True}
