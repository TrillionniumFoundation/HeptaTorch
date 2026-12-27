"""Verify an exact post-generic complex-leaf layer and reconstruct its original contract.
This module reads source and original receipts only. It never executes a compiler,
linker, native tensor process, Torch, or a historical job.
"""
import hashlib,json,pathlib,sys,types,zlib
RT="tools/current_runtime/source/runtime.hepta"
OW="tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta"
MF="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
NAME="complex_ad_backward_r46_v1"
COUNTS=("functions","blocks","instructions","external_calls","unit_count")
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
PINS={
"parent_index":{"bytes":39952,"sha256":"935d43b658dfb78ca8c16d54c66ad5eba5bbe069a1f562a914885eedfb3b2174"},
"index":{"bytes":38317,"sha256":"a7b010ebc3507af3bf490c4d87c81f94ec44d28c7c1805897082e159a92f8b00"},
"report":{"bytes":70245,"sha256":"dc53dca01d14dd99c0968a1d8f871988a0cbdbb1c2b099a02ff17eabc66bd849"},
"proof":{"bytes":176746,"sha256":"fadfc7aa7465173153738e02d042895ca005081518da40dbf40590ac9504f442"},
"inverse":{"bytes":5473154,"sha256":"2b2272c8c394faa539a6e34f556a8d4483f4b3a3fbf3e092542be57b3545301f"},
"decoded_inverse":{"bytes":33027010,"sha256":"1bb52df9d422a3e5e7cf0560bf460c4f17edb8472a9eee132c4ca775a2fa42c1"},
"controller":{"bytes":13045,"sha256":"c23f1eb2801520d9c9d9ddbb76baaf26ebb81050577b92e69f6b40fff4d25764"},
"inputs":{"bytes":3012,"sha256":"9862e2c18f9f3d0a2cb8e5dc68d2184578f82c5340111113ce75efc0195d8b24"},
"transform":{"bytes":19807,"sha256":"5e2ff29f3694bfd36dff7b4df63cf8baab02ad13095cb7b2235cad28241c34be"},
"verifier":{"bytes":10296,"sha256":"27e2d064de87bff0d4b5c02e3fed22eed827f750e967e3588fa7699a21feef02"},
"apply":{"bytes":3210,"sha256":"c774d1b11b7191feb55fcf45bc3ee32c1e8a4b57a8974b8d5b270d85560e2163"},
"body_before":{"bytes":8678,"sha256":"cad5f94ab5c24d3c6bdf29cf841b9efb05acc59c1ae3e4ca6330c6a42d991957"},
"body_after":{"bytes":9781,"sha256":"48fd7cb8ba680c627bd66ac651be3bf12a05f391dded659cee5666c69105ef63"},
"receipt":{"bytes":3156,"sha256":"208736c00f7fb555b3a7aa5fb8cc70524671c2afff533e0870107b9476d3cde2"},
"operator_verifier":{"bytes":12847,"sha256":"f304a0a38af02ecd9a00e7f5ce192654c1ad5b0128176ab27588621c0876f532"}}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"unique JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def locked(read,e,p=None):
 b=read(e);need(pin(b)==ident(e),"whole input "+e["path"])
 if p is not None:need(pin(b)==p,"fixed complete input "+e["path"])
 return b
def module(read,e,p,name):
 b=locked(read,e,p);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def restore(read,q,leaf_index,leaf_groups,builder):
 need(q["schema"]=="r47.post-generic.complex-leaf-layer.v1","explicit leaf layer")
 raw={n:locked(read,q[n],PINS[n])for n in("parent_index","index","report","proof","inputs","controller","inverse","body_before","body_after")}
 parent,I,R,P,cfg=(parse(raw[n])for n in("parent_index","index","report","proof","inputs"))
 need(I==leaf_index and I["schema"]=="r47.current-generic.complex-leaf-version-source.v1","exact current leaf index")
 need(parent["schema"]=="r47.generic-tocopy-nograd-fill.source-index.v1","exact frozen generic parent")
 need(I["parent_index"]==q["parent_index"]==cfg["source_index"]==R["parent_index"],"full parent identity")
 need(cfg["source_only"]is True and cfg["source_schema"]==parent["schema"],"unchanged source-only input")
 need(I["limits"]==parent["limits"]==cfg["limits"]==builder.LIMITS and len(I["limits"])==14,"original fourteen limits")
 need(I["unit_count"]==parent["unit_count"]==64,"original sixty-four units")
 need(R["status"]=="PASS_CURRENT_GENERIC_COMPLEX_LEAF_SOURCE_ONLY"and R["index"]==q["index"]and R["proof"]==q["proof"],"original successful source report")
 need(R["inverse"]==dict(file=q["inverse"],decoded=PINS["decoded_inverse"]),"whole inverse pointers")
 for k in("complete82_forward_inverse","complete28_unchanged","all64_original14_passed"):need(R[k]is True,"original source assertion "+k)
 for k in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[k]is False,"source-only boundary "+k)
 need(R["actual_cold"]is None and R["actual_native"]is None and I["actual_cold"]is None and I["actual_native"]is None,"no inherited native result")
 dc=zlib.decompressobj();decoded=dc.decompress(raw["inverse"])+dc.flush()
 need(dc.eof and not dc.unused_data and not dc.unconsumed_tail and pin(decoded)==PINS["decoded_inverse"],"one complete fixed inverse stream")
 X=parse(decoded)
 need(X["schema"]=="r47.current-generic.complex-leaf.complete82-client28.v1"and X["parent_index"]==q["parent_index"]and X["all28_unchanged"]is True,"complete82/28 inverse schema")
 need(set(leaf_groups)==set(GROUPS),"all three exact groups")
 for group,count in GROUPS.items():
  values=leaf_groups[group]
  need(len(values)==len(I[group])==len(parent[group])==count and values.keys()==I[group].keys()==parent[group].keys(),"complete population "+group)
  need(all(pin(b)==ident(I[group][n])for n,b in values.items()),"actual complete leaf group "+group)
  if group!="source82":
   need({n:pin(b)for n,b in values.items()}==X[group]=={n:ident(e)for n,e in parent[group].items()},"unchanged complete client14 "+group)
 after=leaf_groups["source82"];before=dict(after)
 need(set(X["changed"])=={RT,OW,MF}==set(R["changed_files"])and R["changed_functions"]==[NAME],"exact one function and three source files")
 need(X["after82"]=={n:pin(b)for n,b in after.items()}and X["before82"]=={n:ident(e)for n,e in parent["source82"].items()},"all82 before/after pins")
 for n,row in X["changed"].items():
  a,b=row["before_utf8"].encode(),row["after_utf8"].encode()
  need(pin(a)==row["before"]==X["before82"][n]and pin(b)==row["after"]==X["after82"][n]and b==after[n],"whole changed source bytes "+n)
  before[n]=a
 need({n:pin(b)for n,b in before.items()}==X["before82"],"all82 restored original bytes")
 forward=dict(before)
 for n,row in X["changed"].items():need(forward[n]==row["before_utf8"].encode(),"full forward preimage");forward[n]=row["after_utf8"].encode()
 need(forward==after and {n for n in before if before[n]!=after[n]}==set(X["changed"]),"all82 exact forward/reverse")
 need(pin(before[BP])==pin(after[BP])==cfg["builder"],"original complete builder unchanged")
 T=module(read,q["transform"],PINS["transform"],"_post_generic_leaf_transform")
 V=module(read,q["verifier"],PINS["verifier"],"_post_generic_leaf_verifier")
 A=module(read,q["apply"],PINS["apply"],"_post_generic_leaf_apply")
 C=module(read,q["controller"],PINS["controller"],"_post_generic_original_leaf_controller")
 names={"transform":"TRANSFORM.py","verifier":"INDEPENDENT_VERIFIER.py","apply":"APPLY_FUNCTION_INCREMENT.py","body_before":"FUNCTION_BEFORE.hepta","body_after":"FUNCTION_AFTER.hepta"}
 for key,name in names.items():need(ident(q[key])==cfg["donor"][name],"original declared donor "+name)
 need(T.NAME==NAME,"one original target function")
 # The original builder receives whole runtime/unit envelopes only.
 old=builder.parse_source(before[RT]);new=builder.parse_source(after[RT])
 need(old["definitions"][NAME]==raw["body_before"]and new["definitions"][NAME]==raw["body_after"],"whole before/after target body")
 need(T.apply(raw["body_before"])==raw["body_after"]and T.inverse(raw["body_after"])==raw["body_before"],"whole transform forward/reverse")
 source_root=pathlib.Path(parent["source82"][MF]["path"]).parent
 reproduced,baseproof=A.apply(before,builder,T,V,source_root,parent["limits"])
 need(reproduced==after and A.inverse(after,before,builder,T,V,source_root,parent["limits"])==before,"original full82 apply and inverse")
 need(all(P[k]==v for k,v in baseproof.items()),"original complete independent proof recomputed")
 need(old["signatures"]==new["signatures"]and set(old["definitions"])==set(new["definitions"]),"all original function ABIs")
 need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}=={NAME},"only one full function changed")
 delta=dict(functions=0,blocks=2,instructions=12,external_calls=4,unit_count=0)
 for k in COUNTS:
  need(I[k]-parent[k]==delta[k]and R["counts_before"][k]==parent[k]and R["counts_after"][k]==I[k],"complete count "+k)
 for k in("functions","blocks","instructions"):need(old[k]==parent[k]and new[k]==I[k],"whole runtime count "+k)
 expected=dict(parent)
 expected.update(schema="r47.current-generic.complex-leaf-version-source.v1",status="PASS_STATIC_SOURCE_CANDIDATE_NATIVE_NOT_RUN",parent_index=q["parent_index"],source82=I["source82"],client14=I["client14"],canonical_client14=I["canonical_client14"],blocks=parent["blocks"]+2,instructions=parent["instructions"]+12,external_calls=parent["external_calls"]+4,actual_source=None,actual_cold=None,actual_native=None)
 need(expected==I,"full current index transformation, not a substituted old index")
 all_inputs={}
 for e in R["all_inputs"]:
  b=locked(read,e);need(e["path"]not in all_inputs,"unique original input index");all_inputs[e["path"]]=pin(b)
 need(all_inputs[q["inputs"]["path"]]==PINS["inputs"]and all_inputs[q["parent_index"]["path"]]==PINS["parent_index"],"original report all-input custody")
 intake=parse(locked(read,cfg["intake"]))
 rules={"complex_ad_leaf_state_r44_v1":("sz","f1",8),"typed_descriptor":("v13","v11",0),"unifiedhalf2876_previous_typed_descriptor":("v10","v8",0)}
 need(set(intake["changed_contracts"])==set(rules)and len(intake["contracts"])==61,"original61 complete native dependency population")
 contracts={};projections=[];restored_runtime=before[RT]
 for name,row in intake["contracts"].items():
  current=locked(read,row["current"]);original=locked(read,row["original"])
  need(old["definitions"][name]==current,"current full dependency "+name)
  if name in rules:
   projections.append(dict(name=name,**C.constant_projection(original,current,*rules[name])))
   need(restored_runtime.count(current)==1,"unique full dependency inverse")
   restored_runtime=restored_runtime.replace(current,original,1)
  else:need(current==original,"unchanged complete native dependency "+name)
  contracts[name]=dict(current=row["current"],original=row["original"],whole_equal=current==original)
 need(P["current_contracts"]==contracts and P["current_dependency_constant_projections"]==projections,"complete recorded dependency proof")
 restored=builder.parse_source(restored_runtime)
 need(restored["signatures"]==old["signatures"]and restored["instructions"]==old["instructions"]+3 and restored["blocks"]==old["blocks"],"three dependency constants exact whole-envelope inverse")
 need({n for n in old["definitions"]if old["definitions"][n]!=restored["definitions"][n]}==set(rules),"only exact dependency projection bodies")
 refs={}
 for name,e in intake["official_headers"].items():
  need(not e.get("missing"),"fixed official source available")
  b=locked(read,e["file"]);o=e["original"]
  need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==o["git_blob"]and o["fixed_commit"]==cfg["fixed_torch_commit"],"fixed official complete source blob")
  refs[name]=e
 need(refs==P["fixed_official_sources"],"whole fixed official-source record")
 need(b"clone_obey_contract(new_grad, variable)"in locked(read,refs["accumulate_grad.h"]["file"]),"original AccumulateGrad clone branch")
 need(b".copy_(new_grad)"in locked(read,refs["grad_layout_contract.h"]["file"]),"original dense gradient copy")
 bads={
 "wrong_leaf":raw["body_after"].replace(b"compare.eq(civ_kind,civ_zero)",b"compare.ne(civ_kind,civ_zero)",1),
 "wrong_binding":raw["body_after"].replace(b"compare.eq(civ_grad,civ_empty)",b"compare.ne(civ_grad,civ_empty)",1),
 "wrong_bump_target":raw["body_after"].replace(b"call(civ2_s,civ2_in)",b"call(civ2_s,civ2_node)",1),
 "accept_failed_bump":raw["body_after"].replace(b"compare.eq(civ_bumped,civ_one)",b"compare.ne(civ_bumped,civ_one)",1)}
 rejected={}
 for name,bad in bads.items():
  need(bad!=raw["body_after"],"actual mutation")
  try:V.verify(raw["body_before"],bad,old["signatures"])
  except(AssertionError,ValueError,KeyError)as e:rejected[name]=dict(rejected=True,error_type=type(e).__name__,text=str(e),body=pin(bad))
  else:raise ValueError("invalid mutation accepted "+name)
 need(rejected==P["negative_controls"],"original four complete negative controls")
 need(P["old_native_qualification_transferred"]is False and P["compiler_executed"]is False and P["native_executed"]is False,"independent proof boundary")
 OR=module(read,q["operator_verifier"],PINS["operator_verifier"],"_exact_leaf_source_operator_records")
 RR=parse(locked(read,q["receipt"],PINS["receipt"]))
 expected_source=q["expected_source"]
 need(expected_source["task_kind"]=="source"and expected_source["command"]==cfg["stage"]["command"],"actual original source command")
 need(expected_source["cwd"]==str(pathlib.Path(q["controller"]["path"]).parent)and expected_source["controller"]==q["controller"],"original source cwd/controller")
 need(expected_source["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and expected_source["stdin"]is None,"actual exact source child environment and no stdin")
 need(expected_source["timeout_seconds"]==180 and expected_source["memory_max_bytes"]==2147483648 and expected_source["exit_code"]==0,"actual original source gate budget")
 need(expected_source["unit"]==cfg["stage"]["unit"]and expected_source["supervisor_environment_mode"]=="exact-recorded-inherited-source-v1","one fixed original source unit/environment variant")
 fact=OR.verify(read,dict(receipt=q["receipt"],observer=q["observer"]),expected_source)
 stdout=locked(read,RR["stdout"]);stderr=locked(read,RR["stderr"])
 need(not stderr and len(stdout.splitlines())==1,"whole actual source streams")
 printed=parse(stdout)
 need(printed["index"]==q["index"]and printed["counts"]==R["counts_after"]and printed["status"]==R["status"],"whole original source stdout result")
 handoff=parse(locked(read,q["handoff"]))
 need(printed["handoff"]==q["handoff"]and handoff["index"]==q["index"]and handoff["report"]==q["report"]and handoff["inverse"]==R["inverse"]and handoff["proof"]==q["proof"],"complete original source handoff")
 restored_groups=dict(leaf_groups);restored_groups["source82"]=before
 return parent,restored_groups,dict(schema="r47.post-generic.complex-leaf-record-check.v1",status="PASS_COMPLETE_LEAF_LAYER_RECORDS_ONLY",parent_index=q["parent_index"],source_index=q["index"],inverse=q["inverse"],inverse_decoded=PINS["decoded_inverse"],complete82_forward_reverse=True,complete28_unchanged=True,changed_functions=[NAME],changed_files=sorted(X["changed"]),counts_before=R["counts_before"],counts_after=R["counts_after"],original_limits=I["limits"],independent_control_partitions=P["control_partitions_count"],negative_controls=rejected,complete_native_dependencies=61,original_report_input_count=len(all_inputs),actual_source_receipt=fact,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,inherited_native_qualification=False,actual_cold=None,actual_native=None)
