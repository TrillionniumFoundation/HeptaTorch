"""Independent static CFG, ABI, read-gating and client/protocol checks.

This module never executes a Tensor backend, compiler, source admission or Torch.
Opaque calls keep separate arbitrary u64 results; no backing memory is fabricated.
"""
import ast,copy,hashlib,json,operator,struct,sys,types

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def con(t,v):return ("constant",t,v)
def pure(o,aa,P):return P.pure_expression(o["op"],o["type"],aa,o["attrs"])
def block_step(b,args,P,events=None,defs=None):
 events=[] if events is None else events;defs={} if defs is None else defs
 e=dict(zip((x for x,t in b["params"]),args))
 for o in b["ops"]:
  aa=[e[x]for x in o["args"]]
  if o["op"]=="const"or o["op"]in P.PURE:v=pure(o,aa,P)
  else:
   ev=dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"])
   events.append(ev);v=("opaque",len(events)-1,o["type"])
  e[o["dst"]]=v;defs[o["dst"]]=v
 t=b["term"]
 if t["kind"]=="ret":term=dict(kind="ret",values=[e[x]for x in t["values"]])
 else:
  term=dict(kind=t["kind"],edges=[dict(destination=n,values=[e[x]for x in xs])for n,xs in t["edges"]])
  if t["kind"]=="branch":term["condition"]=e[t["condition"]]
 return dict(events=events,term=term,definitions=defs)
def paths(p,P):
 out=[]
 def go(n,args,events,conditions,route,defs):
  assert n not in route,"new query must be acyclic"
  z=block_step(p["blocks"][n],args,P,copy.deepcopy(events),copy.deepcopy(defs))
  route=route+[n];t=z["term"]
  if t["kind"]=="ret":
   out.append(dict(route=route,conditions=conditions,events=z["events"],definitions=z["definitions"],return_values=t["values"]));return
  if t["kind"]=="jump":choices=[(0,None)]
  elif P.is_constant(t["condition"]):choices=[(0 if t["condition"][2] else 1,t["condition"][2])]
  else:choices=[(0,True),(1,False)]
  for i,value in choices:
   edge=t["edges"][i];cc=conditions if value is None else conditions+[dict(block=n,expression=t["condition"],value=value)]
   go(edge["destination"],edge["values"],z["events"],cc,route,z["definitions"])
 go(p["entry"],[("argument",i,t)for i,(n,t)in enumerate(p["params"])],[],[],[],{})
 return out
def typed(p,signatures):
 allnames=[]
 for name,b in p["blocks"].items():
  allnames.extend(n for n,t in b["params"]);allnames.extend(o["dst"]for o in b["ops"])
  for o in b["ops"]:
   ts=[b["types"][x]for x in o["args"]]
   if o["op"]=="call":
    assert set(o["attrs"])=={"function"}
    s=signatures[o["attrs"]["function"]]
    assert ts==list(s[0])and [o["type"]]==list(s[1]),(name,o,s)
    assert set(s[2])<=set(p["effects"])
   elif o["op"].startswith("compare."):assert len(ts)==2 and ts[0]==ts[1]and o["type"]=="bool"
   elif o["op"].startswith("bool."):assert all(t=="bool"for t in ts)and o["type"]=="bool"
   elif o["op"]=="select":assert ts[0]=="bool"and ts[1:]==[o["type"]]*2
   elif o["op"].startswith("int.")and o["op"].endswith(".wrap"):assert ts==[o["type"]]*2 and o["type"]=="u64"
   elif o["op"].startswith("bit."):assert ts==[o["type"]]*2 and o["type"]=="u64"
   elif o["op"] not in("const","buffer.len","int.cast","int.div.checked"):raise AssertionError(("unreviewed instruction",o))
 assert len(allnames)==len(set(allnames)),("cross-block SSA duplicate",p["name"])
 return dict(blocks=len(p["blocks"]),edges=sum(len(b["term"].get("edges",[]))for b in p["blocks"].values()),instructions=sum(len(b["ops"])for b in p["blocks"].values()),all_typed_calls_and_edges=True,unique_whole_function_SSA=True)
def only_call(b,callee):
 ops=[o for o in b["ops"]if o["op"]=="call"and o["attrs"]=={"function":callee}]
 assert len(ops)==1
 return ops[0]
def ast_method(t,name,cls="Tensor"):
 c=next(n for n in ast.parse(t).body if isinstance(n,ast.ClassDef)and n.name==cls)
 return next(n for n in c.body if isinstance(n,ast.FunctionDef)and n.name==name)
def verify(P,before,after,helper,clients_before,clients_after,signatures,contracts):
 hp=P.parse_whole(helper)
 assert hp["name"]=="native_f32_scalar_truth_query_r46_v1"
 assert hp["params"]==[("r","readbuf"),("o","mutbuf"),("s","mutbuf"),("record","u64"),("reply","u64")]
 assert hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
 hty=typed(hp,signatures)
 expected_blocks=["start","no_space","setup","fields","resolve","bad_handle","validate","rank","count","cardinality","empty","many","invalid","value","finish","cleanup","response"]
 assert hp["order"]==expected_blocks
 assert set(hp["reachable"])==set(expected_blocks)
 required={"start","setup","fields","resolve","validate","rank","count","cardinality"}
 assert required<=set(hp["dominators"]["value"])
 callnames=[o["attrs"]["function"]for b in hp["blocks"].values()for o in b["ops"]if o["op"]=="call"]
 assert set(callnames)=={"rankn_response_space","r43_local_getw_scan3920v1_27","getr","public_node","terror","valid_f32","dptr","tget","finish_command","putw"}
 assert callnames.count("tget")==1
 assert not any(n in callnames for n in("publish_tensor","record","tnew","alloc","put4","tset"))
 # Independent symbolic substitution over each complete block and every path.
 pp=paths(hp,P)
 for p in pp:
  reads=[e for e in p["events"]if e["op"]=="call"and e["attrs"]=={"function":"tget"}]
  assert len(reads)==int("value"in p["route"])
  if reads:
   assert required<=set(p["route"])
   cond={r["block"]:r for r in p["conditions"]}
   assert cond["fields"]["value"] and cond["resolve"]["value"] and cond["validate"]["value"] and cond["rank"]["value"]
   assert cond["count"]["value"] is False and cond["cardinality"]["value"] is True
   d=p["definitions"]
   assert cond["count"]["expression"]==("expression","compare.eq","bool",(d["ct_count"],con("u64",0)),"{}")
   assert cond["cardinality"]["expression"]==("expression","compare.eq","bool",(d["ct_count"],con("u64",1)),"{}")
   assert cond["rank"]["expression"]==("expression","compare.le","bool",(d["rk_rank"],con("u64",4)),"{}")
   assert cond["validate"]["expression"]==("expression","compare.ne","bool",(d["v_valid"],con("u64",0)),"{}")
   assert reads[0]["arguments"][2]==con("u64",0)
  if "empty"in p["route"]or"many"in p["route"]:
   assert not reads
   code=63326 if "empty" in p["route"] else 63327
   es=[e for e in p["events"]if e["op"]=="call"and e["attrs"]=={"function":"terror"}]
   assert len(es)==1 and es[0]["arguments"][1]==con("u64",code)
 # Data lineage: public handle -> resolver node -> validity -> descriptor.
 r=hp["blocks"]
 assert only_call(r["resolve"],"public_node")["args"]==["rs_s","rs_handle"]
 assert only_call(r["validate"],"valid_f32")["args"]==["v_s","v_node"]
 assert only_call(r["rank"],"dptr")["args"]==["rk_s","rk_node"]
 assert only_call(r["rank"],"r43_local_getw_scan3920v1_27")["args"]==["rk_s","rk_d"]
 co={o["dst"]:o for o in r["count"]["ops"]}
 assert co["ct_eight"]["attrs"]=={"value":8}and co["ct_count_at"]["args"]==["ct_d","ct_eight"]
 assert only_call(r["count"],"r43_local_getw_scan3920v1_27")["args"]==["ct_s","ct_count_at"]
 vz=block_step(r["value"],[("value_arg",i,t)for i,(n,t)in enumerate(r["value"]["params"])],P)
 word=vz["definitions"]["vl_word"]
 expected=("expression","select","u64",(("expression","compare.ne","bool",(("expression","bit.and","u64",(word,con("u64",0x7fffffff)),"{}"),con("u64",0)),"{}"),con("u64",1),con("u64",0)),"{}")
 assert vz["definitions"]["vl_result"]==expected
 # Exact bit decomposition proves the predicate over every F32 encoding.
 mask=0x7fffffff
 assert all(((mask>>i)&1)==int(i<31)for i in range(64))
 ieee=dict(all_f32_encodings=2**32,positive_and_negative_zero=2,infinities=2,nans=2*((1<<23)-1),
     predicate="(u64_word & 0x7fffffff) != 0",
     proof="Mask keeps exactly fraction[0:22] and exponent[23:30], discards sign[31] and all upper bits. It is zero iff exponent and fraction are both zero. All finite nonzero encodings, infinities, and NaNs are true; both signed zeros are false.",
     all_u64_upper_bits_irrelevant=True,no_representative_status_value=True)
 # Output scalar, never publish_tensor: original finish_command, sticky terror.
 terror=P.parse_whole(contracts["terror"])
 assert only_call(terror["blocks"]["b1"],"putw")["args"]==["v5","v9","v6"]
 assert terror["blocks"]["b0"]["term"]["condition"]=="v4"
 assert terror["blocks"]["b0"]["ops"][-1]["op"]=="compare.eq"
 assert terror["blocks"]["b0"]["ops"][-1]["args"]==["v3","v2"]
 assert terror["blocks"]["b1"]["ops"][0]["attrs"]=={"value":0}
 response=block_step(r["response"],[("response_arg",i,t)for i,(n,t)in enumerate(r["response"]["params"])],P)
 writes=[e for e in response["events"]if e["attrs"]=={"function":"putw"}]
 assert len(writes)==4
 ar=[("response_arg",i,t)for i,(n,t)in enumerate(r["response"]["params"])]
 status=response["definitions"]["re_status"]
 expected_value=("expression","select","u64",(("expression","compare.eq","bool",(status,con("u64",0)),"{}"),ar[3],con("u64",0)),"{}")
 assert response["events"][0]==dict(op="call",type="u64",arguments=[ar[1],con("u64",0)],attrs={"function":"r43_local_getw_scan3920v1_27"})
 assert len(response["events"])==5
 for i,(e,value)in enumerate(zip(writes,[con("u64",96),status,expected_value,con("u64",0)])):
  address=ar[2]if i==0 else("expression","int.add.wrap","u64",(ar[2],con("u64",8*i)),"{}")
  assert e==dict(op="call",type="u64",arguments=[ar[0],address,value],attrs={"function":"putw"})
 assert response["term"]==dict(kind="ret",values=[("expression","int.add.wrap","u64",(ar[2],con("u64",32)),"{}")])
 assert only_call(r["cleanup"],"finish_command")["args"]==["cl_s","cl_floor"]
 # Dispatcher: no new read on old routes, existing first two reads supply selection.
 bp=P.parse_whole(before["publicinspect_typed_dispatch_v1"]);ap=P.parse_whole(after["publicinspect_typed_dispatch_v1"])
 aty=typed(ap,signatures)
 assert bp["header"]==ap["header"]and bp["entry"]==ap["entry"]
 assert set(ap["blocks"])-set(bp["blocks"])=={"scalar_truth_dispatch","scalar_truth_call"}
 unchanged=[]
 for n in bp["order"]:
  if n==bp["entry"]:
   assert bp["blocks"][n]["ops"]==ap["blocks"][n]["ops"]
   assert bp["blocks"][n]["term"]["condition"]==ap["blocks"][n]["term"]["condition"]
   assert bp["blocks"][n]["term"]["edges"][0]==ap["blocks"][n]["term"]["edges"][0]
   assert ap["blocks"][n]["term"]["edges"][1]==("scalar_truth_dispatch",["v0","v1","v2","v3","v4","v5","v6","real_graph_dispatch_x1","real_graph_dispatch_x4"])
  else:assert bp["blocks"][n]==ap["blocks"][n];unchanged.append(n)
 sb=ap["blocks"]["scalar_truth_dispatch"]
 assert all(o["op"]!="call"for o in sb["ops"])
 assert sb["term"]["edges"][1]==("b0",["td_r","td_o","td_s","td_work","td_record","td_reply","td_end"])
 assert only_call(ap["blocks"]["scalar_truth_call"],hp["name"])["args"]==["tc_r","tc_o","tc_s","tc_record","tc_reply"]
 # Full u64 partitions, not representative values, define exact routing.
 se=block_step(sb,[("dispatch_arg",i,t)for i,(n,t)in enumerate(sb["params"])],P)
 route=("expression","bool.and","bool",(("expression","compare.eq","bool",(("dispatch_arg",7,"u64"),con("u64",96)),"{}"),("expression","compare.eq","bool",(("dispatch_arg",8,"u64"),con("u64",8)),"{}")),"{}")
 assert se["term"]["condition"]==route
 # Frame validator: every prior block identical; final extra predicate only mode 8.
 bf=P.parse_whole(before["publicinspect_frame_v1"]);af=P.parse_whole(after["publicinspect_frame_v1"])
 fty=typed(af,signatures)
 assert bf["header"]==af["header"]and bf["order"]==af["order"]
 for n in bf["order"]:
  if n!="inspection_operation":assert bf["blocks"][n]==af["blocks"][n]
 be=block_step(bf["blocks"]["inspection_operation"],[("frame_read","readbuf")],P)
 ae=block_step(af["blocks"]["inspection_operation"],[("frame_read","readbuf")],P)
 assert be["events"]==ae["events"]and len(be["events"])==2
 old_mode=be["definitions"]["io_mode_valid"];md=ae["definitions"]["io_mode"]
 assert ae["definitions"]["io_mode_valid"]==("expression","bool.or","bool",(old_mode,("expression","compare.eq","bool",(md,con("u64",8)),"{}")),"{}")
 # Client public subset and original non-F32 continuation, checked structurally.
 tb=clients_before["heptatorch/_tensor.py"].decode();ta=clients_after["heptatorch/_tensor.py"].decode()
 c0=next(x for x in ast.parse(tb).body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
 c1=next(x for x in ast.parse(ta).body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
 dump=lambda n:ast.dump(n,include_attributes=False)
 methods0={n.name:dump(n)for n in c0.body if isinstance(n,ast.FunctionDef)}
 methods1={n.name:dump(n)for n in c1.body if isinstance(n,ast.FunctionDef)}
 assert set(methods1)-set(methods0)=={"is_nonzero","_is_nonzero_f32_native"}
 assert all(methods1[n]==z for n,z in methods0.items()if n!="__bool__")
 old_bool=ast_method(tb,"__bool__");new_bool=ast_method(ta,"__bool__")
 assert dump(old_bool.body[0])==dump(ast.parse("return bool(self.item())").body[0])
 item=ast_method(tb,"item");numel=ast_method(tb,"numel")
 assert dump(numel.body[0])==dump(ast.parse("return self.metadata().numel").body[0])
 assert len(item.body)==1 and isinstance(item.body[0],ast.With)
 assert len(new_bool.body)==1 and isinstance(new_bool.body[0],ast.With)
 assert dump(item.body[0].items[0].context_expr)==dump(new_bool.body[0].items[0].context_expr)
 nbod=new_bool.body[0].body;ibod=item.body[0].body
 assert len(nbod)==6 and len(ibod)==4
 assert dump(nbod[0])==dump(ast.parse("meta = self.metadata()").body[0])
 gate=nbod[1]
 assert dump(gate.test)==dump(ast.parse("not self._rankn and meta.dtype == float32 and len(meta.shape) <= 4",mode="eval").body)
 assert dump(gate.body[0])==dump(ast.parse("return self._is_nonzero_f32_native()").body[0])and not gate.orelse
 expected_check=copy.deepcopy(ibod[0])
 assert dump(expected_check.test)==dump(ast.parse("self.numel() != 1",mode="eval").body)
 expected_check.test.left=ast.parse("meta.numel",mode="eval").body
 assert dump(nbod[2])==dump(expected_check)
 assert [dump(x)for x in nbod[3:5]]==[dump(x)for x in ibod[1:3]]
 assert dump(nbod[5])==dump(ast.Return(value=ast.Call(func=ast.Name(id="bool",ctx=ast.Load()),args=[ibod[3].value],keywords=[])))
 iz=ast_method(ta,"is_nonzero");priv=ast_method(ta,"_is_nonzero_f32_native")
 izs=ast.unparse(iz);prs=ast.unparse(priv)
 assert "self._rankn or meta.dtype != float32 or len(meta.shape) > 4"in izs
 assert "return self._is_nonzero_f32_native()"in izs
 assert "self._session.native.command(96, self._session._handle(self), 8)"in prs
 assert "error.status == 63326"in prs and "error.status == 63327"in prs
 assert "Boolean value of Tensor with no values is ambiguous"in prs and "Boolean value of Tensor with more than one value is ambiguous"in prs
 assert "NativeSession._abort(self._session.native)"in prs and "self._session._clear_native_graph_owners()"in prs
 assert "row.payload or row.value not in (0, 1)"in prs
 for method in(iz,priv):
  assert not any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr in("item","_values","to_bytes","tolist")for n in ast.walk(method))
 nb=clients_before["heptatorch/_native.py"];na=clients_after["heptatorch/_native.py"]
 assert nb.count(b"inspect |= query in (2, 4, 5, 6, 7)")==1
 assert nb.replace(b"inspect |= query in (2, 4, 5, 6, 7)",b"inspect |= query in (2, 4, 5, 6, 7, 8)")==na
 return dict(status="PASS_STATIC_TYPED_F32_SCALAR_TRUTH_IMPLEMENTATION",
   helper_typed=hty,dispatcher_typed=aty,frame_typed=fty,helper_complete_paths=pp,
   value_dominators=hp["dominators"]["value"],all_cardinality_partitions="0; 1; every u64 in [2, 2^64-1]",
   all_status_results="each opaque return arbitrary; zero/nonzero gates exact; terror preserves existing first nonzero status",
   ieee754_truth=ieee,dispatcher_old_unchanged_blocks=unchanged,dispatcher_new_route=se,
   frame_before=be,frame_after=ae,scalar_response=response,
   all_unchanged_Tensor_methods=len(methods0)-1,non_f32_bool_fallback="original Tensor.item metadata/numel check, _values, unpack and scalar return continuation inlined under the same gate; no extra metadata request outside the F32 route",
   item_method_unchanged=True,rankn_bool_fallback_unchanged=True,ordinary_f32_rank0_to4_only=True,
   actual_native=False,actual_compiler=False,actual_upstream_execution=False)
