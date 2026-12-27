import ast,hashlib,json,lzma,pathlib,re,sys,time,traceback
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
q=json.loads(sys.argv[1]);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 b=pathlib.Path(p["path"]).read_bytes()
 assert pin(b)=={k:p[k]for k in("bytes","sha256")},p["path"]
 return b
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 return {"path":str(p),**pin(b)}
def module(raw,name):
 ast.parse(raw,filename=name);d={"__name__":name};exec(compile(raw,name,"exec"),d);return d
def functions(raw):
 text=raw.decode("ascii")
 matches=list(re.finditer(r"(?ms)^fn (\w+)\([^\n]*entry\([^\n]*\n.*?^end\n",text))
 assert len(matches)==len({m[1]for m in matches})
 return {m[1]:m[0]for m in matches}
started=time.monotonic()
put("REQUEST.json",q);put("CONTROLLER.py",sys.orig_argv[-2].encode("ascii"))
try:
 S=json.loads(read(q["controls"]["PATCH_SPEC.json"]))
 T=module(read(q["controls"]["TRANSFORM.py"]),"rename_transform")
 V=module(read(q["controls"]["INDEPENDENT_VERIFY.py"]),"rename_independent_verify")
 oldq=q["frozen_model_request"]
 PS=json.loads(read(oldq["controls"]["PATCH_SPEC.json"]))
 PV=module(read(oldq["controls"]["INDEPENDENT_VERIFY.py"]),"frozen_exact_verify")
 PT=module(read(oldq["controls"]["TRANSFORM.py"]),"frozen_exact_transform")
 M=module(read(oldq["controls"]["MODEL.py"]),"frozen_model")
 E=json.loads(read(oldq["controls"]["SOURCE_EVIDENCE.json"]))
 assert S["whole_before"]==PS["whole_after"]
 assert T["forward"](S["whole_before"],S)==S["whole_after"]
 assert T["inverse"](S["whole_after"],S)==S["whole_before"]
 prior_proof=PV["verify"](PS)
 proof=V["verify"](S)
 I=json.loads(read(S["parent_source_index"]))
 owner=read(S["owner_before"])
 assert owner==read(I["source82"][S["owner"]])
 after=T["forward_owner"](owner,S)
 assert T["inverse_owner"](after,S)==owner
 assert len(re.findall(rb"(?m)^fn ",owner))==len(re.findall(rb"(?m)^fn ",after))==256
 old_defs=functions(owner);new_defs=functions(after)
 assert old_defs.keys()==new_defs.keys()
 assert [n for n in old_defs if old_defs[n]!=new_defs[n]]==[S["name"]]
 owner_rows=[]
 for n in old_defs:
  a=V["declaration_census"](old_defs[n]);b=V["require_unique"](new_defs[n])
  assert (bool(a["duplicates"]))==(n==S["name"])
  owner_rows.append({"name":n,"before":pin(old_defs[n].encode()),"after":pin(new_defs[n].encode()),
    "before_declarations":a["declarations"],"before_unique":a["unique"],
    "after_declarations":b["declarations"],"after_unique":b["unique"],"after_duplicates":b["duplicates"]})
 runtime=read(I["source82"]["tools/current_runtime/source/runtime.hepta"])
 assert runtime.count(S["whole_before"].encode())==1
 runtime_after=runtime.replace(S["whole_before"].encode(),S["whole_after"].encode(),1)
 assert runtime_after.replace(S["whole_after"].encode(),S["whole_before"].encode(),1)==runtime
 rbefore=functions(runtime);rafter=functions(runtime_after)
 assert len(rbefore)==len(rafter)==4455 and rbefore.keys()==rafter.keys()
 assert [n for n in rbefore if rbefore[n]!=rafter[n]]==[S["name"]]
 runtime_census=[]
 for n,body in rafter.items():
  c=V["require_unique"](body)
  assert c["highest_distinct_index"]<=2047
  runtime_census.append({"name":n,"declarations":c["declarations"],"unique":c["unique"],"highest_distinct_index":c["highest_distinct_index"]})
 pi=json.loads(read(PS["parent_index"]))
 old_runtime=read(pi["source82"]["tools/current_runtime/source/runtime.hepta"])
 assert len(functions(old_runtime))==4453
 cumulative=json.loads(json.dumps(PS))
 cumulative["whole_after"]=S["whole_after"];cumulative["after"]=S["after"]
 a,b=cumulative["exact_edits"][0];x,y=S["exact_edits"][0]
 assert b.count(x)==1
 cumulative["exact_edits"]=[[a,b.replace(x,y,1)]]
 assert cumulative["whole_before"].replace(*cumulative["exact_edits"][0],1)==cumulative["whole_after"]
 model_input=put("MODEL_INPUT_WITH_EXACT_ALPHA_RENAME.json",cumulative)
 finite=M["verify"](cumulative,E,read(oldq["original_model"]),read(oldq["wire"]))
 assert enc(finite)==read(q["prior_finite_proof"])
 owners=[]
 for item in oldq["owners"]:
  raw=lzma.decompress(read(item["raw"]));census=read(item["census"])
  assert pin(raw)==item["decoded"]
  owners.append({"case_id":item["case_id"],"targets":item["targets"],"raw":raw,"census_raw":census,"decoded_pin":item["decoded"],"census_pin":{k:item["census"][k]for k in("bytes","sha256")}})
 actual=M["verify_actual_graph"](cumulative,old_runtime.decode("ascii"),read(oldq["owner_vm"]),owners)
 prior_actual=json.loads(read(q["prior_owner_proof"]))
 pa=json.loads(json.dumps(prior_actual));aa=json.loads(json.dumps(actual))
 old_cut=pa.pop("cutpoint_model");new_cut=aa.pop("cutpoint_model")
 assert pa==aa
 assert old_cut["whole"].count(x)==1 and old_cut["whole"].replace(x,y,1)==new_cut["whole"]
 assert old_cut["scope"]==new_cut["scope"]
 assert pin(new_cut["whole"].encode())==new_cut["pin"]
 for n,p in actual["transitive_write_cut"]["all_source_pins"].items():
  assert pin(rbefore[n].encode())==p,n
 for n,v in actual["helper_bodies"].items():
  assert rbefore[n]==v["whole"] and pin(rbefore[n].encode())==v["pin"],n
 build=read(S["failed_cold"]["build"]);B=json.loads(build)
 last=B["processes"][-1]
 assert len(B["processes"])==30 and all(p["exit_code"]==0 for p in B["processes"][:-1])
 assert last["name"]=="scan3920v1_28" and last["exit_code"]==2
 assert last["input_bytes"]==len(owner) and last["input_sha256"]==pin(owner)["sha256"]
 assert last["stdout_bytes"]==last["stderr_bytes"]==0 and last["stdout_EOF"]and last["stderr_EOF"]
 artifacts={
  "source_proof":put("COMPLETE_DECLARATION_ALPHA_PROOF.json",proof),
  "frozen_source_proof":put("PRIOR_SOURCE_PROOF.json",prior_proof),
  "owner_census":put("OWNER_ALL95_DECLARATIONS.json",owner_rows),
  "runtime_census":put("RUNTIME_ALL4455_DECLARATIONS.json",runtime_census),
  "bounded_model":put("BOUNDED_DISPATCH_PROOF.json",finite),
  "owner_model":put("ERROR_ROLLBACK_OWNER_PROOF.json",actual),
  "model_input":model_input,"failed_build":put("FAILED_BUILD.original.json",build)}
 R={"status":"PASS_READONLY_LOCAL_ALPHA_RENAME_WITH_ORIGINAL_BOUNDED_AND_OWNER_MODELS_ONLY",
    "parent_index":S["parent_source_index"],"failed_source":S["owner_before"],
    "old_whole_owner":pin(owner),"new_whole_owner":pin(after),
    "old_runtime":pin(runtime),"new_runtime":pin(runtime_after),
    "changed_function":S["name"],"changed_block":S["changed_block"],
    "unchanged_definitions_in_owner":len(old_defs)-1,"owner_signatures":256,
    "owner_instructions_before":owner.count(b" = "),"owner_instructions_after":after.count(b" = "),
    "runtime_definitions":4455,"all_runtime_declarations_unique":True,
    "max_runtime_highest_distinct_index":max(c["highest_distinct_index"]for c in runtime_census),
    "finite_proof_byte_identical_to_frozen":True,
    "owner_model_only_alpha_fragment_changes":True,
    "owner_model_helpers_bound_to_joint_runtime":True,
    "failed_native_process_exact":last,"controls":q["controls"],"artifacts":artifacts,
    "elapsed_seconds":time.monotonic()-started,
    "scope":"Read-only original source/artifacts plus Python structural verification and original bounded Owner models. No source gate, compiler, linker, Torch or native process.",
    "source_gate":None,"cold":None,"native":None}
 rp=put("REPORT.json",R);print(json.dumps({"status":R["status"],"report":rp,"new_owner":R["new_whole_owner"],"new_runtime":R["new_runtime"],"source_proof":artifacts["source_proof"]},sort_keys=True))
except BaseException as exc:
 put("FAILURE.json",{"status":"FAIL_READONLY_ALPHA_PROOF","type":type(exc).__name__,"error":str(exc),"traceback":traceback.format_exc(),"request":q,"elapsed_seconds":time.monotonic()-started,"source_gate":None,"cold":None,"native":None})
 raise
