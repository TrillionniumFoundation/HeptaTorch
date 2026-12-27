import ast,base64,hashlib,json,os,pathlib,re,stat,sys,traceback,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watched={}
def read(e):
 p=pathlib.Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 need(pin(b)==ident(e),"complete input pin "+str(p));watched[str(p)]=e;return b
def put(name,value):
 b=value if isinstance(value,bytes)else enc(value);p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole written readback");return {"path":str(p),**pin(b)}
raw=sys.stdin.buffer.read();q=json.loads(raw);O=pathlib.Path(q["output"]);need(not O.exists()and not any(p.is_symlink()for p in(O,*O.parents)),"new separate cold output");O.mkdir(parents=True);put("REQUEST.raw.json",raw);read(q["controller"])
a=q["static_authority"];small={k:read(e)for k,e in a["six"].items()};ex=json.loads(small["exit.json"]);w=json.loads(small["exit.witness.json"]);rq=json.loads(small["request.json"])
for v in(ex,w,rq):need(v["job_id"]==a["job_id"]and v["launch_nonce"]==a["nonce"],"actual static job/nonce")
need(ex["exit_code"]==0 and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and small["stderr.log"]==b"","complete static full0")
need(w["exit_sha256"]==pin(small["exit.json"])["sha256"],"actual static witness")
need(rq["args"]==["-I","-S","-B",q["static_controller"]["path"],q["static_request"]["path"]]and rq["timeout_seconds"]==120 and rq["memory_max_bytes"]==1073741824 and rq["env"]=={},"original static control")
need(a["input_state"]["omitted"]and not(pathlib.Path(rq["job_dir"])/"stdin.bin").exists(),"original stdin omission")
read(q["static_controller"]);sq=json.loads(read(q["static_request"]));H=json.loads(read(q["static_handoff"]))
need(json.loads(small["stdout.log"])["handoff"]==q["static_handoff"]and H["controller"]==q["static_controller"],"static handoff")
B=json.loads(read(H["parent_index"]));A=json.loads(read(H["source_index"]));F=json.loads(read(H["whole_functions"]));M=json.loads(read(H["manifest_inverse"]))
before={r:read(e) for r,e in B["source82"].items()};after={r:read(e) for r,e in A["source82"].items()}
need(len(before)==len(after)==82 and set(before)==set(after),"complete source82 membership")
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json"
forward=dict(before);reverse=dict(after)
need(M["before_utf8"].encode()==before[MR] and M["after_utf8"].encode()==after[MR] and pin(before[MR])==M["before"] and pin(after[MR])==M["after"],"complete manifest inverse")
forward[MR]=after[MR];reverse[MR]=before[MR]
for n,v in F.items():
 b=base64.b64decode(v["whole_before_base64"],validate=True);z=base64.b64decode(v["whole_after_base64"],validate=True);owner=v["owner"]
 need(pin(b)==v["before"] and pin(z)==v["after"],"whole HIA function pins")
 for p in(RR,owner):
  need(forward[p].count(b)==1 and reverse[p].count(z)==1,"unique complete function inverse")
  forward[p]=forward[p].replace(b,z,1);reverse[p]=reverse[p].replace(z,b,1)
for owner,decls in M["added_imports"].items():
 additions=b"".join(x.encode() for x in decls)
 if additions:
  at=forward[owner].index(b"\nfn ")+1;forward[owner]=forward[owner][:at]+additions+forward[owner][at:]
  need(reverse[owner].count(additions)==1,"unique import header inverse");reverse[owner]=reverse[owner].replace(additions,b"",1)
need(forward==after and reverse==before,"complete source82 whole byte inverse")
CI=json.loads(read(H["whole_client"]));need(CI["relative_path"]=="heptatorch/_tensor.py","matching transport file")
for key in("canonical_client14","client14"):
 need(len(A[key])==len(B[key])==14 and set(A[key])==set(B[key]),"complete original client membership")
 for rel,e in A[key].items():
  cb=read(B[key][rel]);ca=read(e);ast.parse(ca,rel)
  if key=="client14" and rel==CI["relative_path"]:
   need(base64.b64decode(CI["whole_before_base64"],validate=True)==cb and base64.b64decode(CI["whole_after_base64"],validate=True)==ca and pin(cb)==CI["before"] and pin(ca)==CI["after"],"whole client endpoints")
   inv=ca
   for f in reversed(sq["client_fragments"]):
    n=f["after"].encode();b=f["before"].encode();need(inv.count(n)==1,"exact transport fragment inverse");inv=inv.replace(n,b,1)
   need(inv==cb,"matching only native owned-node transport/lifetime routes")
  else:need(ca==cb,"all other client bytes unchanged")
builder="tools/current_runtime/build.py";need(before[builder]==after[builder]and pin(after[builder])==sq["builder"],"original builder")
m=types.ModuleType("direct_seed_rank_original64_builder");m.__file__=A["source82"][builder]["path"];sys.modules[m.__name__]=m;exec(compile(after[builder],m.__file__,"exec"),m.__dict__)
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";bp=m.parse_source(before[RR]);ap=m.parse_source(after[RR])
need(bp["signatures"]==ap["signatures"]and set(bp["definitions"])==set(ap["definitions"]),"runtime ABI")
need({n for n in bp["definitions"]if bp["definitions"][n]!=ap["definitions"][n]}==set(F)==set(H["changed_functions"])and len(F)==1,"one saved permutation graph body only")
for name,v in F.items():
 b=base64.b64decode(v["whole_before_base64"],validate=True);n=base64.b64decode(v["whole_after_base64"],validate=True);owner=v["owner"]
 need(b==bp["definitions"][name]and n==ap["definitions"][name]and pin(b)==v["before"]and pin(n)==v["after"],"whole function inverse")
 need(m.parse_source(before[owner],unit=True)["definitions"][name]==b and m.parse_source(after[owner],unit=True)["definitions"][name]==n,"whole owner/runtime agreement")
for name,p in sq["bound_dependencies"].items():need(bp["definitions"][name]==ap["definitions"][name]and pin(ap["definitions"][name])==ident(p),"bound unchanged dependency")
need(m.LIMITS==B["limits"]==A["limits"]==H["fixed_limits"]==q["limits"]and len(m.LIMITS)==14,"all original limits")
for p in(q["compiler"],q["linker"],q["parent_native"]):read(p)
need(q["compiler"]["sha256"]==m.COMPILER and q["linker"]["sha256"]==m.LINKER and q["parent_native"]==H["parent_native"],"fixed toolchain and parent")
parent=json.loads(read(q["parent_build"]));need(parent["native_sha256"]==q["parent_native"]["sha256"]and parent["native_bytes"]==q["parent_native"]["bytes"]and parent["status"]=="PASS_NATIVE_BUILD_ONLY","actual parent cold")
need(q["comparison_source_index"]==H["parent_index"],"actual immediate source parent")
PH=json.loads(read(q["parent_cold_handoff"]))
need(PH["source_index"]==H["parent_index"] and PH["native"]==q["parent_native"] and PH["original65"]==q["parent_build"],"exact actual parent cold binding")
PA=json.loads(read(PH["actual_authority"]));ps={n:read(e) for n,e in PA["six"].items()}
pe=json.loads(ps["exit.json"]);pw=json.loads(ps["exit.witness.json"]);pr=json.loads(ps["request.json"])
for z in(pe,pw,pr):need(z["job_id"]==PA["job_id"]==PH["actual_job"]["job_id"] and z["launch_nonce"]==PA["nonce"]==PH["actual_job"]["nonce"],"parent actual job and nonce")
need(pe["exit_code"]==0 and pe["output_complete"] and pe["output_durable"] and not pe["timed_out"] and not pe["cancelled"] and ps["stderr.log"]==b"" and pw["exit_sha256"]==pin(ps["exit.json"])["sha256"],"parent complete actual full0")
need(pr["executable"]=="/usr/bin/python3" and pr["args"]==["-I","-S","-B","-c",read(PH["controller"]).decode()] and pr["timeout_seconds"]==600 and pr["memory_max_bytes"]==4294967296 and pr["env"]=={},"parent original cold controls")
need(ps["stdin.bin"]==read(PH["request"]),"parent complete original stdin")
PR=json.loads(read(PH["report"]));parent_stdout=[json.loads(line) for line in ps["stdout.log"].splitlines() if line.strip()]
need(len(parent_stdout)==2,"complete parent builder and final stdout records");pb,po=parent_stdout
need(pb["status"]=="PASS_NATIVE_BUILD_ONLY" and pb["functions"]==B["functions"] and pb["units_planned"]==64 and pb["native_sha256"]==q["parent_native"]["sha256"] and pb["source_sha256"]==pin(before[RR])["sha256"] and pb["runtime_qualified"]is False and po["status"]==PH["status"],"both actual parent stdout objects")
need(po["report"]==PH["report"] and po["native"]==PR["native"]==q["parent_native"] and PR["source_index"]==H["parent_index"] and PR["original65"]==q["parent_build"],"parent actual result and source")
read(sq["prior_precompiler_failure_record"]);read(q["prior_cold_control_failure"])
need(len(parent["units"])==64 and len(parent["processes"])==65 and parent["limits"]==m.LIMITS and parent["objects_reused"]is False and parent["complete_core_bodies_matched"]==B["functions"] and parent["all_inputs_unchanged"],"actual complete parent original64 build")
need(all(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and not p.get("timed_out",False) and p["stderr_bytes"]==0 for p in parent["processes"]),"parent65 actual full0")
unit_prefix="tools/current_runtime/source/units/";expected_changed_objects=[]
for row,p in zip(parent["units"],parent["processes"][:64]):
 rel=unit_prefix+row["name"]+".hepta";b=before[rel]
 need(row["name"]==p["name"] and row["source_sha256"]==pin(b)["sha256"] and {"bytes":p["input_bytes"],"sha256":p["input_sha256"]}==pin(b),"parent objects bind exact source")
 if b!=after[rel]:expected_changed_objects.append(row["name"])
need(set(expected_changed_objects)=={pathlib.Path(v["owner"]).stem for v in F.values()} and len(expected_changed_objects)==1,"one changed query owner")
composition_fact=put("EXACT_PARENT_PERMUTE_QUERY_COMPOSITION.json",{"parent_index":H["parent_index"],"parent_native":q["parent_native"],"parent_actual_cold":q["parent_cold_handoff"],"combined_index":H["source_index"],"whole_function_delta":H["whole_functions"],"whole_client_delta":H["whole_client"],"unchanged_runtime_functions":len(bp["definitions"])-1,"changed_functions":sorted(F),"added_functions":[],"expected_changed_objects":expected_changed_objects,"all_original_ABI_unchanged":True,"all_source82_read":True,"prior_source_envelope_failure":sq["prior_precompiler_failure_record"],"new_qualification_inherited":False})
children=[]
def audit(event,args):
 if event=="subprocess.Popen":
  i=len(children);p=str(O/"cold"/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  need(i<65 and args[0]==p and list(args[1])==[p]and args[3]=={"PATH":""},"only original 64+1 children")
  children.append({"executable":p,"argv":list(args[1]),"cwd":str(args[2]),"env":args[3]})
 if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise ValueError("unexpected cold side effect")
sys.addaudithook(audit)
R={"status":"RUNNING","composition_fact":composition_fact,"historical_native_source_index":q["comparison_source_index"],"static_handoff":q["static_handoff"],"source_index":H["source_index"],"counts":H["counts"],"all14limits":m.LIMITS,"native_executed":False,"Torch_executed":False,"compiler_executed":True,"parent_native":q["parent_native"],"whole_source_inverse":H["whole_source_inverse"],"whole_function_inverse":H["whole_functions"]}
try:
 root=pathlib.Path(A["source82"][MR]["path"]).parent
 rc=m.main(["--manifest",str(root/"manifest.json"),"--source-root",str(root),"--compiler",q["compiler"]["path"],"--linker",q["linker"]["path"],"--output",str(O/"cold")]);need(rc==0,"original builder result")
 b=(O/"cold"/"build.json").read_bytes();result=json.loads(b)
 need(result["status"]=="PASS_NATIVE_BUILD_ONLY"and result["all_inputs_unchanged"]and result["objects_reused"]is False and len(result["processes"])==len(children)==65 and len(result["units"])==result["units_planned"]==64,"complete cold result")
 need(all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in result["processes"]),"all child complete0")
 need(result["limits"]==m.LIMITS and result["complete_core_bodies_matched"]==H["counts"]["functions"]==A["functions"] and result["link_exit"]==0,"all original contracts")
 changed=[]
 for x,y in zip(parent["units"],result["units"]):
  need(x["name"]==y["name"],"same unit order")
  if x["object_sha256"]!=y["object_sha256"]:changed.append(x["name"])
 need(set(changed)==set(expected_changed_objects),"exact changed objects against the actual da2d parent")
 p=O/"cold"/"heptatorch";native={"path":str(p),**pin(p.read_bytes())}
 need(ident(native)=={"bytes":result["native_bytes"],"sha256":result["native_sha256"]},"native exact identity")
 R.update(status="PASS_LOW_RANK_PERMUTE_ORIGINAL64_COLD_BUILD_ONLY",native=native,original65={"path":str(O/"cold"/"build.json"),**pin(b)},changed_objects=changed,unchanged_objects=64-len(changed),composition_fact=composition_fact,all65_original_child_records_preserved=True)
except BaseException as error:R.update(status="FAIL_LOW_RANK_PERMUTE_COLD",error={"type":type(error).__name__,"text":str(error)},traceback=traceback.format_exc())
R["children"]=children
for e in list(watched.values()):read(e)
R["watched_inputs"]=watched;rf=put("REPORT.json",R)
print(json.dumps({"status":R["status"],"report":rf,"native":R.get("native"),"changed_objects":R.get("changed_objects"),"error":R.get("error")}),flush=True)
raise SystemExit(0 if R["status"]=="PASS_LOW_RANK_PERMUTE_ORIGINAL64_COLD_BUILD_ONLY"else 1)
