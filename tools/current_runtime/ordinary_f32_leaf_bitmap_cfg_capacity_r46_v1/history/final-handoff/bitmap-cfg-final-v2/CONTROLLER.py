import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","module")}))
def j(e):return json.loads(read(e["path"],e))
r=q["source"];assert read(r["source_admission"]["path"],r["source_admission"])==q["module"].encode()
S=j(r["source"]);RR=j(q["independent_CFG_root_review"])
assert RR["status"]=="PASS_INDEPENDENT_SOURCE_AND_EXISTING_COLD65_REVIEW"
assert RR["candidate"]["source"]==r["source"]and RR["candidate"]["cold"]==q["cold"]and not RR["native_or_Torch_executed"]
root_inputs=j(RR["complete_inputs_pin"]);assert len(root_inputs)==RR["complete_inputs"]==646
for p,e in root_inputs.items():assert p.startswith("/");read(p,e)
PS=j(RR["candidate"]["parent"]["source"]);PK=j(RR["candidate"]["parent"]["cold"])
CS=Path(S["candidate"]);PC=Path(PS["candidate"]);CT=Path(S["client14"]);PT=Path(PS["client14"])
sourcefiles={p:read(CS/p,e)for p,e in S["after"].items()};parentfiles={p:read(PC/p,e)for p,e in PS["after"].items()}
clients={p:read(CT/p,e)for p,e in S["client_after"].items()};parentclients={p:read(PT/p,e)for p,e in PS["client_after"].items()}
assert len(sourcefiles)==len(parentfiles)==82 and len(clients)==len(parentclients)==14 and clients==parentclients
BR="tools/current_runtime/build.py";RT="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json"
assert sourcefiles[BR]==parentfiles[BR]
M=types.ModuleType("unchanged_complete_leaf_builder");M.__file__=str(CS/BR);exec(compile(sourcefiles[BR],M.__file__,"exec"),M.__dict__)
assert M.LIMITS==S["limits"]==PS["limits"]==RR["candidate"]["all14limits"]
raw,units,summary=M.check_sources(json.loads(sourcefiles[MR]),CS/"tools/current_runtime/source",read);pr,pu,p_summary=M.check_sources(json.loads(parentfiles[MR]),PC/"tools/current_runtime/source",read)
assert summary==S["source_summary"]and p_summary==PS["source_summary"]and summary["module_dependencies"]==p_summary["module_dependencies"]
P=M.parse_source(pr);NP=M.parse_source(raw);assert P["signatures"]==NP["signatures"]and P["calls"]==NP["calls"]and len(P["definitions"])==4374
G=types.ModuleType("original_complete_CFG_projector");G.__file__=q["proof"]["cfg_transform"]["path"];exec(compile(read(G.__file__,q["proof"]["cfg_transform"]),G.__file__,"exec"),G.__dict__)
T=types.ModuleType("original_complete_leaf_CFG_transform");T.__file__=q["proof"]["transform"]["path"];exec(compile(read(T.__file__,q["proof"]["transform"]),T.__file__,"exec"),T.__dict__)
name=T.NAME;before=read(q["proof"]["before"]["path"],q["proof"]["before"]);after=read(q["proof"]["after"]["path"],q["proof"]["after"])
actual,effect,stats=T.produce(before.decode(),G);assert actual.encode()==after==NP["definitions"][name]and before==P["definitions"][name]and enc(effect)==read(q["proof"]["proof"]["path"],q["proof"]["proof"])and stats==RR["actual_stats"]
assert all(NP["definitions"][n]==(after if n==name else b)for n,b in P["definitions"].items())
owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};powners={n:e["name"]for e,b,p in pu if e["name"]not in M.SUPPORT for n in p["definitions"]};assert owners==powners and owners[name]=="normalization_activation_interop_low_r46_v1"
ur="tools/current_runtime/source/"+next(e["path"]for e,b,p in units if e["name"]==owners[name])
inverse=dict(sourcefiles)
for p in(RT,ur):assert inverse[p].count(after)==1;inverse[p]=inverse[p].replace(after,before,1)
im=json.loads(inverse[MR]);pm=json.loads(parentfiles[MR]);im["name"]=pm["name"];im["runtime"]=pm["runtime"];im["units"]=pm["units"];im.pop("expected_native_sha256",None)
if "expected_native_sha256"in pm:im["expected_native_sha256"]=pm["expected_native_sha256"]
inverse[MR]=enc(im);assert inverse==parentfiles
D=j(S["derivation"])
for p,b in parentfiles.items():assert read(D["inverse82"][p]["path"],D["inverse82"][p])==b
for p,b in parentclients.items():assert read(D["inverse14"][p]["path"],D["inverse14"][p])==b
assert S["before"]==PS["after"]and S["client_before"]==PS["client_after"]and not D["new_functions"]
proof={"status":"PASS_COMPLETE_FRESH_LEAF_CFG_EFFECT_AND_82_SOURCE14_CLIENT_INVERSE_WITH_ROOT_REVIEW","root_review":q["independent_CFG_root_review"],"root646_whole_inputs_reread":True,"all4374_ABIs_owners_call_graph_unchanged":True,"complete_original_CFG_transform_replayed":True,"all82_source14_client_inverse_replayed":True,"original_recursive_source_admission_rerun":False,"prior_original_handoff_recursive_gate_completed_before_request_schema_assertion":True}
prior=q["prior_failure"];pst=prior["status"];pp=prior["page"];pq=prior["request"]
assert pst["state"]=="failed"and pst["exit_code"]==1 and pst["output_complete"]and pst["output_durable"]and pst["terminal_publication_confirmed"]and not pst["timed_out"]and not pst["cancelled"]
PD=O/"prior-handoff-failure-v1";pstreams={}
for stream in("stdout","stderr"):
 row=pp[stream];b=bytes.fromhex(row["bytes_hex"]);assert row["eof"]and row["offset"]==0 and row["next_offset"]==row["size"]==len(b)==pst["log_bytes"][stream]["stored"]and b.decode()==row["text"]
 pstreams[stream]=put(PD/(stream+".bin"),b)
assert 'line 64' in pp["stderr"]["text"]and "AssertionError"in pp["stderr"]["text"]
assert read(Path(pq["output"])/"CONTROLLER.py")==pq["program"].encode()and read(Path(pq["output"])/"REQUEST.json")==enc({k:v for k,v in pq.items()if k not in("program","module")})
prior_record={"status":put(PD/"STATUS.json",enc(pst)),"page":put(PD/"PAGE.json",enc(pp)),"controller":put(PD/"CONTROLLER.py",pq["program"].encode()),"request":put(PD/"REQUEST.json",enc({k:v for k,v in pq.items()if k not in("program","module")})),"streams":pstreams,"diagnosis":"The proof producer persisted REQUEST without program and transform. The original handoff omitted only program. The unchanged controller and original persisted REQUEST establish the exact two-field serialization contract. Product source/cold and all original controls are unchanged."}
K=j(q["cold"]);B=j(K["build"]);assert K["status"]=="PASS_NATIVE_BUILD_ONLY"and K["source"]==r["source"]and K["functions"]==S["functions"]and K["external_calls"]==S["external_calls_after"]and K["limits"]==S["limits"]
assert len(K["products"])==65 and len(B["processes"])==65 and len(B["units"])==64 and B["status"]=="PASS_NATIVE_BUILD_ONLY"
Cp=Path(K["native"]["path"]).parent;objects=[]
procs={p["name"]:p for p in B["processes"]};assert len(procs)==65
units={x["name"]:x for x in j({"path":str(Path(S["candidate"])/"tools/current_runtime/source/manifest.json"),**S["after"]["tools/current_runtime/source/manifest.json"]})["units"]}
def text_size(raw):
 off=struct.unpack_from("<Q",raw,40)[0];stride,count=struct.unpack_from("<HH",raw,58);size=0
 for i in range(count):
  h=struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)
  if h[2]&4:size+=h[5]
 return size
measurements=[]
for u in B["units"]:
 name=u["name"];key=name+".o";e=K["products"][key];b=read(e["path"],e);objects.append(b)
 assert pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}
 prior=read(PK["products"][key]["path"],PK["products"][key]);delta=text_size(b)-text_size(prior)
 expected=next(x for x in K["object_measurements"]if x["object"]==key);assert expected["text_delta"]==delta and expected["whole_equal"]==(b==prior)
 if name not in S["changed_units"]:assert b==prior
 source=read(Path(S["candidate"])/"tools/current_runtime/source"/units[name]["path"]);assert read(Cp/(name+".hepta"))==source
 rec=procs[name];assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0
 assert rec["stdout_bytes"]==len(b)and rec["stdout_sha256"]==pin(b)["sha256"]and rec["input_bytes"]==len(source)and rec["input_sha256"]==pin(source)["sha256"]and read(Cp/(name+".stderr"))==b""
 measurements.append({"object":key,"before":PK["products"][key],"after":e,"whole_equal":b==prior,"text_delta":delta})
req=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);assert read(Cp/"link.request.bin")==req
image=read(K["native"]["path"],K["native"]);parentimage=read(PK["native"]["path"],PK["native"]);lr=procs["link"]
assert lr["started"]and lr["exit_code"]==0 and lr["stderr_bytes"]==0 and lr["stdout_EOF"]and lr["stderr_EOF"]and read(Cp/"link.stderr")==b""
assert lr["input_bytes"]==len(req)and lr["input_sha256"]==pin(req)["sha256"]and lr["stdout_bytes"]==len(image)and lr["stdout_sha256"]==pin(image)["sha256"]
assert K["native_bytes_delta_against_parent"]==len(image)-len(parentimage)==-4096 and K["total_text_delta"]==sum(x["text_delta"]for x in measurements)==-2444
authorities={}
for item in q["authorities"]:
 label=item["label"];st=item["status"];pg=item["page"];rq=item["request"];D=O/"authorities"/label
 assert st["job_id"]==pg["job_id"]and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]and not st["cancelled"]and not st["timed_out"]
 streams={}
 for name in("stdout","stderr"):
  row=pg[name];raw=bytes.fromhex(row["bytes_hex"]);assert raw.decode()==row["text"]and row["offset"]==0 and row["eof"]and row["next_offset"]==len(raw)==row["size"]
  assert len(raw)==st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]
  streams[name]=put(D/(name+".bin"),raw)
 skip=set(item["request_omitted_fields"])
 expected={k:v for k,v in rq.items()if k not in skip};assert read(Path(rq["output"])/"CONTROLLER.py")==rq["program"].encode()and read(Path(rq["output"])/"REQUEST.json")==enc(expected)
 authorities[label]={"authority":put(D/"STATUS.json",enc(st)),"streams":streams,"page":put(D/"PAGE.json",enc(pg)),"controller":put(D/"CONTROLLER.py",rq["program"].encode()),"request":put(D/"REQUEST.json",enc(expected)),"job_id":st["job_id"],"launch_nonce":st["launch_nonce"]}
for key in("report","proof"):j(q["proof"][key])
D=j(S["derivation"]);parent_stage=j(q["parent_stage_handoff"]);root_review=j(q["parent_stage_root_review"]);AK=j(q["original_parent_cold"]);assert parent_stage["native"]==PK["native"]
original_measurements=[]
for row in measurements:
 key=row["object"];ab=read(AK["products"][key]["path"],AK["products"][key]);cb=read(K["products"][key]["path"],K["products"][key]);original_measurements.append({"object":key,"original":AK["products"][key],"current":K["products"][key],"whole_equal":ab==cb,"text_delta":text_size(cb)-text_size(ab)})
original_image=read(AK["native"]["path"],AK["native"]);assert sum(x["text_delta"]for x in original_measurements)==-4755 and len(image)-len(original_image)==-4096 and sum(not x["whole_equal"]for x in original_measurements)==1
three_generation=put(O/"THREE_GENERATION_MEASUREMENTS.json",enc({"original":AK["native"],"bitmap":PK["native"],"cfg":K["native"],"bitmap_to_cfg_text_delta":-2444,"original_to_cfg_text_delta":-4755,"bitmap_to_cfg_image_delta":-4096,"original_to_cfg_image_delta":-4096,"original_all64_objects":original_measurements,"measured_from_complete_actual_ELFs":True,"independent_image_savings_not_added":True}))
mp=put(O/"MEASUREMENTS.json",enc({"native":K["native"],"parent_native":PK["native"],"text_delta":-2444,"image_delta":-4096,"changed_objects":[x for x in measurements if not x["whole_equal"]],"all64_objects":measurements,"all63_other_objects_unchanged":True}))
finish_watch();report={"schema":"heptatorch.f32-leaf-bitmap-cfg.source-cold-handoff.r46.v1","status":"PASS_SOURCE_AND_COLD65_ONLY","source":r["source"],"derivation":r["derivation"],"source_admission":r["source_admission"],"source_admission_request":r["source_admission_request"],"cold":q["cold"],"native":K["native"],"functions":S["functions"],"units":64,"source_files":82,"client_files":14,"external_calls":S["external_calls_after"],"whole_functions":D["functions"],"new_functions":D["new_functions"],"source_prior_unobserved_launch":S.get("prior_unobserved_launch"),"transform_proof":q["proof"],"source_replay":proof,"measurements":mp,"limits":S["limits"],"all82_parent_source_inverse":True,"all14_parent_clients_unchanged":True,"all65_products_and_processes_reread":True,"complete_link_request_reconstructed":True,"all3_H_full_authorities_preserved":authorities,"total_text_delta":-2444,"actual_image_delta":-4096,"image_headroom":4096,"behavior_qualification_inherited":False,"native_or_Torch_executed":False,"common4388_not_modified":True,"parent_stage_handoff":q["parent_stage_handoff"],"parent_stage_root_review":q["parent_stage_root_review"],"three_generation_measurements":three_generation,"common_capacity_not_closed":True,"independent_CFG_root_review":q["independent_CFG_root_review"],"prior_handoff_failure":prior_record,"recursive_source_admission_rerun":False,"all_inputs":put(O/"ALL_INPUTS.json",enc(watch))}
hp=put(O/"HANDOFF.json",enc(report));print(json.dumps({"handoff":hp,"measurements":mp,"native":K["native"],"text_delta":-2444,"image_delta":-4096},sort_keys=True),flush=True)
