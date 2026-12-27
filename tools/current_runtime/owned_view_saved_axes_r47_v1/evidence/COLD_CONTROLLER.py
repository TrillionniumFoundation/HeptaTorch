import ast,base64,hashlib,json,os,pathlib,re,stat,sys,traceback,types,zlib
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

def module(name,raw,path):
 x=types.ModuleType(name);x.__file__=str(path);sys.modules[name]=x;exec(compile(raw,str(path),"exec"),x.__dict__);return x
def authority(a,controller,input_file=None,argv_kind="literal",stdin_omitted=False):
 bs={n:read(e)for n,e in a["six"].items()}
 expected={"request.json","stdout.log","stderr.log","exit.json","exit.witness.json"}
 if not stdin_omitted:expected.add("stdin.bin")
 need(set(bs)==expected,"all actual original authority members")
 if "whole_six_utf8"in a:need(all(b==a["whole_six_utf8"][n].encode()for n,b in bs.items()),"whole actual authority equality")
 run=json.loads(bs["request.json"]);ex=json.loads(bs["exit.json"]);w=json.loads(bs["exit.witness.json"])
 for v in(run,ex,w):need(v["job_id"]==a["job_id"]and v["launch_nonce"]==a["nonce"],"actual original job/nonce")
 need(ex["exit_code"]==0 and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and not bs["stderr.log"],"actual full0 terminal")
 need(w["exit_sha256"]==pin(bs["exit.json"])["sha256"],"actual terminal witness")
 for name,label in(("stdout.log","stdout"),("stderr.log","stderr")):
  need(ex["log_bytes"][label]["seen"]==ex["log_bytes"][label]["stored"]==len(bs[name])and ex["log_synced"][label]and not ex["log_truncated"][label]and ex["log_errors"][label]is None,"complete durable original stream")
 c=read(controller)
 args=["-I","-S","-B","-c",c.decode()]if argv_kind=="literal"else["-I","-S","-B",controller["path"],input_file["path"]]
 need(run["executable"]=="/usr/bin/python3"and run["args"]==args,"actual exact complete control")
 for k,v in dict(timeout_seconds=120,memory_max_bytes=1073741824,cpu_quota_percent=None,cwd=None,default_cwd="/home/qq",env={},nice=0).items():need(run[k]==v,"unchanged original static resource "+k)
 if stdin_omitted:
  need("stdin_path"not in run and not(pathlib.Path(run["job_dir"])/"stdin.bin").exists(),"actual omitted stdin retained")
 else:need(bs["stdin.bin"]==read(input_file)and run["stdin_path"]==a["six"]["stdin.bin"]["path"],"actual complete original stdin")
 return bs,json.loads(bs["stdout.log"].splitlines()[-1])
pbi=json.loads(read(q["parent_binding_control_inverse"]))
need(pbi["whole_before_utf8"].encode()==read(q["historical_parent_binding"])and pbi["whole_after_utf8"].encode()==read(q["parent_binding"]),"whole source/cold parent adapter endpoints")
pf=pbi["whole_before_utf8"]
for e in pbi["edits"]:
 need(pf.count(e["before"])==1,"one exact parent source/cold adapter edit");pf=pf.replace(e["before"],e["after"],1)
need(pf==pbi["whole_after_utf8"],"whole parent adapter forward")
pr=pbi["whole_after_utf8"]
for e in reversed(pbi["edits"]):
 if e["after"]:need(pr.count(e["after"])==1,"one exact parent adapter inverse");pr=pr.replace(e["after"],e["before"],1)
 else:
  marker=' q=json.loads(read(bq["root_cold_request"]))';need(pr.count(marker)==1,"complete removed historical entry location");pr=pr.replace(marker,e["before"]+marker,1)
need(pr==pbi["whole_before_utf8"],"whole parent adapter inverse")
failed=json.loads(read(q["preserved_precompiler_failure"]));fs={n:read(e)for n,e in failed["six"].items()}
need(all(b==failed["whole_six_utf8"][n].encode()for n,b in fs.items()),"complete original failed cold six retained")
fe=json.loads(fs["exit.json"]);fw=json.loads(fs["exit.witness.json"]);fr=json.loads(fs["request.json"])
need(fe["exit_code"]==1 and fe["job_id"]==fr["job_id"]==failed["job_id"]and fe["launch_nonce"]==fr["launch_nonce"]==failed["nonce"]and not fs["stdout.log"],"original precompiler failure not qualification")
need(fw["exit_sha256"]==pin(fs["exit.json"])["sha256"]and b"TensorBase.h"in fs["stderr.log"],"original dependency failure cause and witness")
parent_request=json.loads(read(q["parent_binding_request"]))
PB=module("saved_axes_complete_380a_parent",read(q["parent_binding"]),q["parent_binding"]["path"])
pm,PI,parent_fact=PB.verify(read,parent_request)
need(PI==json.loads(read(q["comparison_source_index"]))and q["comparison_source_index"]==parent_request["source_index"]and q["parent_native"]==parent_request["native"],"full actual 380a source/client/cold parent")
foundation={n:read(e)for n,e in PI["source82"].items()}
VH=json.loads(read(q["storage_handoff"]));VI=json.loads(read(VH["source_index"]))
need(VH["source_parent"]==q["comparison_source_index"]and VI["parent_index"]==VH["source_parent"],"explicit 380a to saved-axis storage link")
VA=json.loads(read(VH["original_static_authority"]));vbs,vterm=authority(VA,VH["controller"],VH["request"])
need(vterm["handoff"]==VH["original_static_handoff"]and vterm["compiler_executed"]is False and vterm["native_executed"]is False,"original storage static output")
VQ=json.loads(read(VH["request"]));oldVH=json.loads(read(VH["original_static_handoff"]))
need(VQ["controller"].encode()==read(VH["controller"])and VQ["transform"].encode()==read(VH["transform"])and VQ["verifier"].encode()==read(VH["verifier"]),"exact original storage controller/T/V")
need(VQ["source_index"]==VH["source_parent"]and VQ["constant_reuse_handoff"]==VH["constant_reuse_parent"],"storage exact original parent requests")
MI=json.loads(read(VH["metadata_and_producer_inverse"]))
need(len(MI["metadata"])==3 and MI["original_products_unchanged"]and MI["all_forward_reverse"],"complete explicit count-only correction")
for row,e0,e1 in zip(MI["metadata"],(oldVH["source_index"],oldVH["report"],VH["original_static_handoff"]),(VH["source_index"],VH["report"],VH["corrected_core"])):
 need(row["before_utf8"].encode()==read(e0)and row["after_utf8"].encode()==read(e1)and row["before"]==ident(e0)and row["after"]==ident(e1),"whole metadata correction endpoints")
 old=json.loads(row["before_utf8"]);new=json.loads(row["after_utf8"]);f=json.loads(row["before_utf8"]);r=json.loads(row["after_utf8"])
 for p in row["changed_paths"]:
  keys=p.split(".");fv=f;rv=r;ov=old;nv=new
  for k in keys[:-1]:fv=fv[k];rv=rv[k];ov=ov[k];nv=nv[k]
  fv[keys[-1]]=nv[keys[-1]];rv[keys[-1]]=ov[keys[-1]]
 need(f==new and r==old,"complete metadata forward/reverse")
pc=MI["producer"];need(pc["whole_before_utf8"].encode()==read(VH["controller"])and pc["whole_after_utf8"].encode()==read(VH["unexecuted_replay_producer"])and pc["executed"]is False,"original producer remains original")
c=pc["whole_before_utf8"];r=pc["whole_after_utf8"]
for e in pc["edits"]:need(c.count(e["before"])==1 and r.count(e["after"])==1,"unique count correction");c=c.replace(e["before"],e["after"],1);r=r.replace(e["after"],e["before"],1)
need(c==pc["whole_after_utf8"]and r==pc["whole_before_utf8"],"whole producer correction inverse")
cbs,cterm=authority(q["storage_metadata_authority"],VH["metadata_correction_controller"],VH["metadata_correction_request"])
need(cterm["handoff"]==q["storage_handoff"]and cterm["index"]==VH["source_index"],"actual corrected final metadata output")
CH=json.loads(read(VH["constant_reuse_parent"]))
CT=module("saved_axes_original_constant_transform",read(CH["transform"]),CH["transform"]["path"])
CV=module("saved_axes_original_constant_verifier",read(CH["verifier"]),CH["verifier"]["path"])
def decoded(e):
 b=zlib.decompress(read(e["file"]));need(pin(b)==e["decoded"],"whole decoded original proof");return json.loads(b)
CS=decoded(CH["complete_functions"]);SP=json.loads(read(VH["spec"]))
T=module("saved_axes_original_transform",read(VH["transform"]),VH["transform"]["path"])
V=module("saved_axes_original_verifier",read(VH["verifier"]),VH["verifier"]["path"])
RPATH="tools/current_runtime/source/runtime.hepta";MPATH="tools/current_runtime/source/manifest.json"
baseparsed=pm.parse_source(foundation[RPATH]);cproof=CV.verify(CS,baseparsed["signatures"])
need(cproof==decoded(VH["constant_reuse_proof"]),"complete original CSE proof reproduced")
cse=CT.apply(foundation,CS,pm);saved=T.apply(cse,SP,pm)
need(CT.apply(cse,CS,pm,True)==foundation and T.apply(saved,SP,pm,True)==cse,"complete two-stage source inverses")
need(CT.apply(T.apply(foundation,SP,pm),CS,pm)==saved,"complete two forward orders")
need(T.apply(CT.apply(saved,CS,pm,True),SP,pm,True)==foundation,"complete opposite inverse")
need(saved=={n:read(e)for n,e in VI["source82"].items()},"all82 candidate source bytes")
contexts=decoded(VH["reader_lifecycle_contracts"])
contracts={n:v["whole_utf8"].encode()for n,v in contexts["functions"].items()}
cparsed=pm.parse_source(cse[RPATH])
need(all(cparsed["definitions"][n]==b for n,b in contracts.items()),"all complete reader and lifecycle contracts")
proof=V.verify(cse,saved,SP,pm,CV,contracts);need(proof==decoded(VH["independent_proof"]),"complete saved-axis independent proof reproduced")
INV=decoded(VH["whole_inverse"]);need(set(INV["source82"])==set(foundation),"all82 whole inverse entries")
for n,row in INV["source82"].items():
 for key,bs in(("original",foundation[n]),("constant_reuse",cse[n]),("saved_axes",saved[n])):
  need(row[key+"_utf8"].encode()==bs and row[key]==pin(bs),"complete three-stage whole source endpoint")
for role in("client14","canonical_client14"):
 need(set(VI[role])==set(PI[role])==set(INV["client28"][role])and len(VI[role])==14,"complete unchanged fourteen clients")
 for n,e in VI[role].items():
  b=read(e);row=INV["client28"][role][n]
  need(b==read(PI[role][n])==row["whole_utf8"].encode()and row["pin"]==pin(b)and row["unchanged"],"complete client whole inverse")
del INV
need(VI["external_calls"]==VH["counts"]["external_calls"]==24975,"corrected external calls, distinct from all calls")
CF=json.loads(read(VH["count_and_query_facts"]));need(CF["source_index"]==VH["source_index"]and CF["external_calls"]==24975 and CF["original_aggregate_all_calls"]==51704,"original count facts")
for e in(VH["layout_contract"],VH["helper_whole"],VH["root_query_whole"]):read(e)
small,terminal=authority(q["static_authority"],q["static_controller"],q["static_request"],"path",True)
sq=json.loads(read(q["static_request"]));H=json.loads(read(q["static_handoff"]))
need(terminal["handoff"]==q["static_handoff"]and H["controller"]==q["static_controller"]and H["parent_index"]==VH["source_index"],"root query exact static stage")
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

need(before==saved,"root query complete saved-axis preimage")
need(m.COMPILER==pm.COMPILER and m.LINKER==pm.LINKER and after["tools/current_runtime/build.py"]==foundation["tools/current_runtime/build.py"],"same original compiler builder")
for p in(q["compiler"],q["linker"],q["parent_native"]):read(p)
need(q["compiler"]["sha256"]==m.COMPILER and q["linker"]["sha256"]==m.LINKER,"fixed compiler/linker pins")
parent_cold=json.loads(read(parent_request["cold_report"]));parent=json.loads(read(parent_cold["original65"]))
need(parent["native_sha256"]==q["parent_native"]["sha256"]and parent["native_bytes"]==q["parent_native"]["bytes"]and parent["status"]=="PASS_NATIVE_BUILD_ONLY","actual380a comparison image")
need(len(parent["units"])==64 and len(parent["processes"])==65 and parent["limits"]==m.LIMITS and parent["objects_reused"]is False,"complete parent original65")
expected_changed_objects=[]
for row,p in zip(parent["units"],parent["processes"][:64]):
 rel="tools/current_runtime/source/units/"+row["name"]+".hepta"
 need(row["name"]==p["name"]and row["source_sha256"]==pin(foundation[rel])["sha256"]and ident(dict(bytes=p["input_bytes"],sha256=p["input_sha256"]))==pin(foundation[rel]),"every parent object source")
 if foundation[rel]!=after[rel]:expected_changed_objects.append(row["name"])
need(set(expected_changed_objects)=={"scan3920v1_01","scan3920v1_04","scan3920v1_27","alpha_f64_partition_r39_v1","f32_f64_fill_joint_partition_r40_v1_extra_1"},"exact five changed owners")
fullbefore=m.parse_source(foundation[RPATH]);fullafter=m.parse_source(after[RPATH])
need(all(fullafter["signatures"][n]==s for n,s in fullbefore["signatures"].items()),"all original global ABI unchanged")
changed_functions=sorted(n for n,b in fullbefore["definitions"].items()if fullafter["definitions"][n]!=b)
added_functions=sorted(set(fullafter["definitions"])-set(fullbefore["definitions"]))
need(set(changed_functions)==set(CS["functions"])|set(SP["functions"])|set(F)and added_functions==[SP["helper"]["name"]],"complete37CSE plus8storage plus1query and1helper")
root=pathlib.Path(A["source82"][MR]["path"]).parent
def typed_read(p,expected):
 b=p.read_bytes();need(hashlib.sha256(b).hexdigest()==expected,"complete final typed input");return b
_,typed_units,typed_summary=m.check_sources(json.loads(after[MR]),root,typed_read)
external=sum(sum(x.decode()not in u["definitions"]for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',b))for _,b,u in typed_units)
need(len(typed_units)==64 and external==A["external_calls"]==H["counts"]["external_calls"]==24990,"all64 and actual final external calls")
for k in("functions","blocks","instructions"):need(typed_summary[k]==A[k]==H["counts"][k],"complete final counts "+k)
composition_fact=put("EXACT_PARENT_SAVED_AXES_QUERY_COMPOSITION.json",{
 "parent_index":q["comparison_source_index"],"parent_native":q["parent_native"],"parent_cold_report":parent_request["cold_report"],
 "storage_handoff":q["storage_handoff"],"storage_index":VH["source_index"],"storage_whole_inverse":VH["whole_inverse"],
 "storage_original_static_authority":VH["original_static_authority"],"storage_metadata_correction_authority":q["storage_metadata_authority"],
 "storage_actual_proof":VH["independent_proof"],"storage_actual_CSE_proof":VH["constant_reuse_proof"],
 "query_handoff":q["static_handoff"],"query_actual_static_authority":q["static_authority"],
 "combined_index":H["source_index"],"whole_function_delta":H["whole_functions"],"whole_client_delta":H["whole_client"],
 "changed_functions":changed_functions,"added_functions":added_functions,"expected_changed_objects":expected_changed_objects,
 "all_original_ABI_unchanged":True,"all_source82_read":True,"all_client28_read":True,
 "both_storage_orders_and_inverses_complete":True,"root_query_full_inverse":True,"canonical_client14_unchanged":True,
 "counts":H["counts"],"original14limits":m.LIMITS,"original_parent_binding_fact":parent_fact,
 "new_qualification_inherited":False})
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
 R.update(status="PASS_SAVED_AXES_ORIGINAL64_COLD_BUILD_ONLY",native=native,original65={"path":str(O/"cold"/"build.json"),**pin(b)},changed_objects=changed,unchanged_objects=64-len(changed),composition_fact=composition_fact,all65_original_child_records_preserved=True)
except BaseException as error:R.update(status="FAIL_SAVED_AXES_COLD",error={"type":type(error).__name__,"text":str(error)},traceback=traceback.format_exc())
R["children"]=children
for e in list(watched.values()):read(e)
R["watched_inputs"]=watched;rf=put("REPORT.json",R)
print(json.dumps({"status":R["status"],"report":rf,"native":R.get("native"),"changed_objects":R.get("changed_objects"),"error":R.get("error")}),flush=True)
raise SystemExit(0 if R["status"]=="PASS_SAVED_AXES_ORIGINAL64_COLD_BUILD_ONLY"else 1)
