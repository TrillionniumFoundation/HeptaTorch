import ast,hashlib,json,lzma,pathlib,re,sys,time,traceback
q=json.loads(sys.argv[1]);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 b=pathlib.Path(p["path"]).read_bytes()
 assert pin(b)=={k:p[k]for k in("bytes","sha256")},p["path"]
 return b
def put(name,b):
 if not isinstance(b,bytes):b=encode(b)
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 return {"path":str(p),**pin(b)}
started=time.monotonic();put("REQUEST.json",q);put("CONTROLLER.py",sys.orig_argv[-2].encode())
try:
 files={n:read(p)for n,p in q["controls"].items()}
 S=json.loads(files["PATCH_SPEC.json"]);E=json.loads(files["SOURCE_EVIDENCE.json"])
 I=json.loads(read(S["parent_index"]));runtime_raw=read(I["source82"]["tools/current_runtime/source/runtime.hepta"]);runtime=runtime_raw.decode("ascii")
 assert pin(runtime_raw)=={k:E["runtime"][k]for k in("bytes","sha256")}
 functions={m[1]:m[0]for m in re.finditer(r"(?ms)^fn (\w+)\([^\n]*entry\([^\n]*\n.*?^end\n",runtime)}
 assert len(functions)==4453
 for n,e in E["functions"].items():
  b=e["text"].encode("ascii");assert pin(b)==e["pin"] and functions[n]==e["text"],n
  unit=read(I["source82"][e["owner"]]);assert unit.count(b)==1,n
 for role,key in(("canonical","canonical_client14"),("matching","client14")):
  b=read(I[key]["heptatorch/_tensor.py"])
  assert pin(b)==E["clients"][role]["whole_file"]
  for n,e in E["clients"][role]["methods"].items():assert b.count(e["text"].encode("ascii"))==1 and pin(e["text"].encode("ascii"))==e["pin"],n
 modules={}
 for n in("TRANSFORM.py","INDEPENDENT_VERIFY.py","MODEL.py"):
  ast.parse(files[n],filename=n);ns={"__name__":"exact_followup_"+n.replace(".","_")};exec(compile(files[n],n,"exec"),ns);modules[n]=ns
 T=modules["TRANSFORM.py"];V=modules["INDEPENDENT_VERIFY.py"];M=modules["MODEL.py"]
 proof=V["verify"](S)
 assert T["forward"](S["whole_base"],S)==S["whole_after"]
 assert T["forward"](S["whole_before"],S,"mode7")==S["whole_after"]
 assert T["inverse"](S["whole_after"],S)==S["whole_base"]
 assert T["inverse"](S["whole_after"],S,"mode7")==S["whole_before"]
 owner=read(S["owner_before"]);after=T["forward_owner"](owner,S);assert T["inverse_owner"](after,S)==owner
 old=S["whole_base"].encode();new=S["whole_after"].encode();assert runtime_raw.count(old)==1
 runtime_after=runtime_raw.replace(old,new,1);assert runtime_after.count(new)==1 and runtime_after.replace(new,old,1)==runtime_raw
 assert b'{"function":"complex_ad_graph_state_r46_v1"}'not in after
 assert owner.count(b'{"function":"complex_ad_graph_state_r46_v1"}')==1
 headers=lambda b:re.findall(rb"(?m)^fn [^\n]+",b)
 assert len(headers(owner))==len(headers(after))==256
 rawdag=read(q["dag"]);dag=json.loads(rawdag)
 assert dag["index"]==S["parent_index"]and dag["owner"]==S["owner_before"]and dag["candidate_edge_acyclic"]is True
 assert list(dag["owner_direct_complex_graph_callers"])==[S["name"]]
 assert dag["owner_unused_imports"]==[]
 original_model=read(q["original_model"]);wire=read(q["wire"])
 finite=M["verify"](S,E,original_model,wire)
 vm_raw=read(q["owner_vm"]);owners=[]
 for item in q["owners"]:
  raw=lzma.decompress(read(item["raw"]));census=read(item["census"])
  assert pin(raw)==item["decoded"]
  owners.append({"case_id":item["case_id"],"targets":item["targets"],"raw":raw,"census_raw":census,"decoded_pin":item["decoded"],"census_pin":{k:item["census"][k]for k in("bytes","sha256")}})
 actual=M["verify_actual_graph"](S,runtime,vm_raw,owners)
 prior_failure=json.loads(read(E["failed_v1_model"]));assert prior_failure["status"]=="FAIL_READONLY_SOURCE_MODEL"
 effects=json.loads(read(E["graph_effect_census"]));assert actual["transitive_write_cut"]["all_source_pins"]==effects["all_source_pins"]
 source=put("EXACT_SOURCE_PROOF.json",proof);bounded=put("BOUNDED_DISPATCH_PROOF.json",finite);ownerproof=put("ERROR_ROLLBACK_OWNER_PROOF.json",actual)
 body=S["whole_after"]
 declared=set(re.findall(r"(?m)^  (\w+):",body))
 for line in body.splitlines():
  if line.startswith("fn ")or line.startswith("block "):
   params=line.split("(",1)[1].split(")",1)[0]
   declared.update(x.split(":")[0]for x in params.split(",")if x)
 R={"status":"PASS_READONLY_TWO_STAGE_DISPATCH_SOURCE_MODEL_ONLY","controls":q["controls"],"parent_index":S["parent_index"],
    "source_proof":source,"bounded_dispatch_proof":bounded,"unchanged_graph_owner_proof":ownerproof,
    "whole_owner_before":pin(owner),"whole_owner_after":pin(after),"runtime_before":pin(runtime_raw),"runtime_after":pin(runtime_after),
    "owner_signatures_before":256,"owner_signatures_after":256,"owner_instructions_before":owner.count(b" = "),"owner_instructions_after":after.count(b" = "),
    "refusal_declared_value_names":len(declared),"refusal_highest_value_id":max(0,len(declared)-1),
    "readonly_module_census":q["dag"],"elapsed_seconds":time.monotonic()-started,
    "scope":"Python source validators and bounded HIA interpretation over original immutable Owner snapshots only. No HIA source gate, native tool, Torch, reference or comparer executed.",
    "source_gate":None,"cold":None,"native":None}
 rp=put("REPORT.json",R)
 print(json.dumps({"status":R["status"],"report":rp,"source_proof":source,"bounded_dispatch_proof":bounded,"owner_proof":ownerproof},sort_keys=True))
except BaseException as exc:
 put("FAILURE.json",{"status":"FAIL_READONLY_SOURCE_MODEL","type":type(exc).__name__,"error":str(exc),"traceback":traceback.format_exc(),"request":q,"elapsed_seconds":time.monotonic()-started,"source_gate":None,"cold":None,"native":None})
 raise
