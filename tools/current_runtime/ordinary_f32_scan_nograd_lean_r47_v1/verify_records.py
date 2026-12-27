import ast,hashlib,json,lzma,struct,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(read,q):
 jobs=q["authorities"];results={};requests={};job_summary={}
 for name,A in jobs.items():
  raw={k:read(e)for k,e in A["six"].items()}
  need(raw.keys()==A["whole_six_utf8"].keys(),"same recorded raw members")
  for k in raw:need(raw[k].decode()==A["whole_six_utf8"][k],"raw authority exact text")
  ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);rq=json.loads(raw["request.json"])
  for x in(ex,wi,rq):need(x["job_id"]==A["job_id"]and x["launch_nonce"]==A["nonce"],"actual outer identity")
  need(wi["exit_sha256"]==pin(raw["exit.json"])["sha256"],"complete terminal witness")
  expected=1 if name.startswith("baseline_")else 0
  need(ex["exit_code"]==expected and ex["output_durable"]and ex["output_complete"]and not ex["cancelled"]and not ex["timed_out"],"real terminal outcome")
  need(raw["stderr.log"]==b""and ex["log_bytes"]["stdout"]["stored"]==len(raw["stdout.log"])and ex["log_bytes"]["stderr"]["stored"]==0,"complete raw streams")
  api=A["api_status"];need(api["job_id"]==A["job_id"]and api["launch_nonce"]==A["nonce"]and api["exit_code"]==expected and api["output_complete"]and api["output_durable"],"actual API")
  need(A["api_read"]["stdout"]["text"].encode()==raw["stdout.log"]and A["api_read"]["stderr"]["text"].encode()==raw["stderr.log"],"full API streams")
  payload=json.loads(raw["stdin.bin"]);R=json.loads(read(A["report"]));requests[name]=payload;results[name]=R
  need(rq["executable"]==payload["python"]["path"]and rq["args"]==(["-I","-B"]if name=="reference"else["-I","-S","-B"])+[payload["worker"]["path"]],"same actual worker")
  need(rq["timeout_seconds"]==300 and rq["memory_max_bytes"]==4294967296 and rq["env"]=={} and rq["cwd"]=="/home/qq","unchanged original run budget")
  need(R["observed"]==32 and len(R["rows"])==32 and R["full_SOURCE"]is False and R["full_PyTorch_qualification"]is False and R["whole_original_test_methods_executed"]is False,"bounded original population")
  need(R["failures"]==(4 if expected else 0)and "error"not in R,"finite result without harness failure")
  for e in R["watched_inputs"].values():read(e)
  for e in R["artifacts"].values():read(e)
  need(R["artifacts"]["REQUEST.raw.json"]=={"path":payload["output"]+"/REQUEST.raw.json",**pin(raw["stdin.bin"])},"original raw request")
  need(json.loads(raw["stdout.log"])["report"]==A["report"],"actual report pointer")
  job_summary[name]={"job_id":A["job_id"],"nonce":A["nonce"],"exit":expected,"report":A["report"],"observed":32,"failures":R["failures"],"full_artifacts":len(R["artifacts"])}
 ref=results["reference"];need(len(ref["provenance"]["checks"])==11 and all(ref["provenance"]["checks"].values()),"original eleven fixed-reference predicates")
 for name,Q in requests.items():
  for k in("worker","upstream","original_methods","plan","owner_dependencies","python","oracle","oracle_lock","common_utils"):
   need(Q[k]==requests["reference"][k],"fixed reference/test/Owner input "+k)
  for k in("worker","upstream","original_methods","plan","oracle","oracle_lock","common_utils"):read(Q[k])
 owner_raw=read(requests["reference"]["owner_dependencies"]["observer"]);read(requests["reference"]["owner_dependencies"]["client"])
 tree=ast.parse(owner_raw);lines=owner_raw.decode().splitlines(keepends=True);memory_code=[]
 for node in tree.body:
  if isinstance(node,(ast.ClassDef,ast.FunctionDef))and node.name in("Memory","indexed_node","live_rows","descriptor_only_contract"):
   memory_code.append("".join(lines[node.lineno-1:node.end_lineno]))
 need(len(memory_code)==4,"all original Owner decoders")
 ns={"struct":struct,"BASE":139264,"MASK":(1<<64)-1,"require":need};exec(compile("\n".join(memory_code),"<fixed-original-Owner-decoders>","exec"),ns)
 fields=("id","case","input","output","gradient","outcome","original_shape_assertion","no_grad_assertion")
 def semantic(row):return {k:row[k]for k in fields if k in row}
 failure_ids={"cumsum-no-grad-vector","cumsum-no-grad-scalar","cumprod-no-grad-vector","cumprod-no-grad-scalar"}
 comparisons={}
 for name in("baseline_canonical","baseline_matching","candidate_canonical","candidate_matching"):
  R=results[name];Q=requests[name];baseline=name.startswith("baseline_");dif=[]
  for r,f in zip(R["rows"],ref["rows"]):
   need(r["case"]==f["case"]and r["id"]==f["id"]and not r["release_errors"],"same case and clean explicit releases")
   equal=semantic(r)==semantic(f)
   if not equal:dif.append(r["id"])
   if baseline and r["id"]in failure_ids:
    need(r["outcome"]=={"kind":"error","error":{"type":"heptatorch._native.NativeError","text":"HIA request rejected with status 9: native object obligation inconsistency"}},"preserved real original failure")
   else:need(equal,"complete original field comparison "+r["id"])
  need(set(dif)==(failure_ids if baseline else set()),"exact before/after differences")
  root=Q["output"];art=R["artifacts"];owned=json.loads(read(art["native/owners/index.json"]));need(len(owned)==98,"all original full Owner observations")
  first=None;last=None
  for row in owned:
   packed=read(art["native/owners/"+row["raw"]]);decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed)
   need(decoder.eof and not decoder.unused_data and pin(raw)=={"bytes":row["length"],"sha256":row["sha256"]},"complete raw Owner")
   m=ns["Memory"](raw);tables={str(k):{str(t):list(v)for t,v in ns["live_rows"](m,k).items()}for k in range(1,9)};nodes={}
   for i in range(1,m.q(8)):
    node=ns["indexed_node"](m,i);need(node[38]in(0,1),"descriptor live flag")
    if node[38]:nodes[str(i)]=list(node)
   census=json.loads(read(art["native/owners/"+row["census"]["path"]]))
   need(census=={"frame":row["frame"],"label":row["label"],"slots":m.slots,"next_node":m.q(8),"live_counts":m.live_counts(),"all_eight_live_tables":tables,"all_live_descriptors84":nodes},"all original eight tables and all84 descriptors")
   for token,rec in tables["1"].items():
    node=ns["indexed_node"](m,rec[6]);need(node[24]==int(token)and node[38]==node[30]==1 and list(rec[2:5])==list(node[27:30]),"all Tensor storage/version bindings");m.row(2,node[27]);m.row(3,node[28])
   if first is None:
    need(len(tables["1"])==1,"one root created");rr=next(iter(tables["1"].values()));nd=ns["indexed_node"](m,rr[6]);first=(rr[6],nd[27],nd[28])
   last=raw
  ns["descriptor_only_contract"](last,*first)
  replay=R["replay"];need(replay["status"]=="PASS"and replay["reads"]==replay["expected_reads"]==98 and len(replay["records"])==98,"all Owner replay")
  for row,r in zip(owned,replay["records"]):need(r=={"frame":row["frame"],"sha256":row["sha256"],"bytes":row["length"],"equal":True},"replayed every complete Owner identity")
  def frames(b,magic):
   at=count=0
   while at<len(b):
    need(at+16<=len(b),"whole frame header");tag,size=struct.unpack_from("<8sQ",b,at);need(tag==magic and at+16+size<=len(b),"whole frame boundary");at+=16+size;count+=1
   return count
  for f,magic in(("requests.frames.bin",b"HTOWNR01"),("responses.frames.bin",b"HTOWNS01")):
   a=read(art["native/"+f]);b=read(art["replay/"+f]);need(a==b,"entire request/response replay");need(frames(a,magic)==R["native_terminal"]["completed_frames"],"complete frame count")
  for t in(R["native_terminal"],R["replay_terminal"]):
   need(t["exit_code"]==0 and t["clean_eof"]and t["error"]is None and t["attempted_frames"]==t["completed_frames"]and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"both real clean terminals")
  comparisons[name]={"observed":32,"matched":32-len(dif),"differences":dif,"frames":R["native_terminal"]["completed_frames"],"owners":98,"all8_and84":True,"replay_all_bytes":True,"both_native_clean0":True}
 for name,A in(("static",q["static_authority"]),("cold",q["cold_authority"])):
  raw={k:read(e)for k,e in A["six"].items()};ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);rq=json.loads(raw["request.json"])
  for k,v in raw.items():need(v.decode()==A["whole_six_utf8"][k],"complete static/cold original text")
  for x in(ex,wi,rq):need(x["job_id"]==A["job_id"]and x["launch_nonce"]==A["nonce"],"static/cold actual identity")
  need(ex["exit_code"]==0 and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"]and raw["stderr.log"]==b"","static/cold complete0")
  need(wi["exit_sha256"]==pin(raw["exit.json"])["sha256"],"static/cold witness")
  need(A["api_status"]["exit_code"]==0 and A["api_status"]["launch_nonce"]==A["nonce"]and A["api_status"]["output_durable"]and A["api_read"]["stdout"]["text"].encode()==raw["stdout.log"],"static/cold API")
  need(rq["env"]=={} and rq["timeout_seconds"]==(120 if name=="static"else 600)and rq["memory_max_bytes"]==(1073741824 if name=="static"else 4294967296),"unchanged static/cold resource")
  read(A["report"]);job_summary[name]={"job_id":A["job_id"],"nonce":A["nonce"],"exit":0,"report":A["report"]}
 H=json.loads(read(q["static_handoff"]));I=json.loads(read(H["source_index"]));BI=json.loads(read(H["parent_source_index"]));spec=json.loads(read(H["spec"]))
 source={k:read(e)for k,e in I["source82"].items()};before={k:read(e)for k,e in BI["source82"].items()};need(len(source)==len(before)==82 and source.keys()==before.keys(),"82 source members")
 for role in("client14","canonical_client14"):
  need(len(I[role])==len(BI[role])==14 and I[role].keys()==BI[role].keys(),"14 client members")
  for k,e in I[role].items():need(read(e)==read(BI[role][k]),"all28 client bytes identical")
 mods={}
 for key in("transform","verifier"):
  m=types.ModuleType("collected_"+key);m.__file__=H[key]["path"];exec(compile(read(H[key]),m.__file__,"exec"),m.__dict__);mods[key]=m
 b=spec["whole_before"].encode();a=spec["whole_after"].encode()
 need(mods["transform"].transform(b,spec)==a and mods["transform"].inverse(a,spec)==b,"exact function inverse");mods["verifier"].verify(b,a,spec)
 RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";owner=spec["owner"]
 need(sorted(k for k in source if source[k]!=before[k])==H["changed_source_files"],"only runtime/manifest/owner12")
 for p in(RR,owner):need(before[p].count(b)==1 and before[p].replace(b,a,1)==source[p]and source[p].count(a)==1 and source[p].replace(a,b,1)==before[p],"whole runtime/owner inverse")
 for p,key in((owner,"owner_inverse"),(MR,"manifest_inverse")):
  v=json.loads(read(H[key]));need(v["whole_before"].encode()==before[p]and v["whole_after"].encode()==source[p]and v["before"]==pin(before[p])and v["after"]==pin(source[p]),"complete raw changed files")
 read(H["whole82_and28_inverse"]);read(H["logical_index"]);read(H["contracts"])
 builder=types.ModuleType("recorded_fixed_builder");builder.__file__=I["source82"]["tools/current_runtime/build.py"]["path"];exec(compile(source["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__)
 parsed=builder.parse_source(source[RR]);old=builder.parse_source(before[RR])
 need(parsed["signatures"]==old["signatures"]and len(parsed["definitions"])==len(old["definitions"])==4431,"full runtime ABI")
 need([n for n in parsed["definitions"]if parsed["definitions"][n]!=old["definitions"][n]]==[spec["function"]],"4430 functions unchanged")
 need(builder.LIMITS==I["limits"]==BI["limits"]==q["limits"]and len(q["limits"])==14,"all original 14 limits")
 cold=json.loads(read(q["cold_authority"]["report"]));B=json.loads(read(cold["original65"]));parent=json.loads(read(q["parent_build"]))
 need(cold["status"]=="PASS_SCAN_NOGRAD_ORIGINAL64_COLD_BUILD_ONLY"and cold["changed_objects"]==["scan3920v1_12"]and cold["unchanged_objects"]==63,"one actual changed object")
 need(B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["all_inputs_unchanged"]and B["objects_reused"]is False and len(B["processes"])==len(B["units"]) + 1==65 and B["limits"]==q["limits"],"complete original cold")
 need(B["functions"]==4431 and B["blocks"]==45180 and B["instructions"]==212204 and B["complete_core_bodies_matched"]==4431,"complete source counts")
 for p,e in B["inputs"].items():read({"path":p,**e})
 root=cold["original65"]["path"].rsplit("/",1)[0];objects=[];views=[]
 inspector=types.ModuleType("fixed_stack_inspector");exec(compile(read(I["source82"]["tools/stack_budget/inspect_stack.py"]),"<fixed-stack-inspector>","exec"),inspector.__dict__)
 for unit,proc,prior in zip(B["units"],B["processes"][:-1],parent["units"]):
  name=unit["name"];need(name==prior["name"]==proc["name"],"64 original order")
  source_raw=source["tools/current_runtime/source/units/"+name+".hepta"]
  need(pin(source_raw)=={"bytes":proc["input_bytes"],"sha256":proc["input_sha256"]}and unit["source_sha256"]==proc["input_sha256"],"actual compiler exact source")
  obj=read({"path":root+"/"+name+".o","bytes":unit["object_bytes"],"sha256":unit["object_sha256"]})
  need(pin(obj)=={"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]}and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and len(obj)<=q["limits"]["object_bytes"],"complete real ET_REL")
  need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0,"actual compiler clean0")
  read({"path":root+"/"+name+".stderr","bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
  need((prior["object_sha256"]!=unit["object_sha256"])==(name=="scan3920v1_12"),"same other63 objects")
  objects.append(obj);views.append(inspector.inspect(source_raw,obj))
 budget=inspector.longest(views);need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==B["stack"]and budget["maximum_path_bytes"]<=q["limits"]["stack_path_bytes"],"all64 stack proof")
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 proc=B["processes"][-1];need(pin(link)=={"bytes":proc["input_bytes"],"sha256":proc["input_sha256"]}and len(link)<=q["limits"]["link_bytes"],"original full linker payload")
 need(read({"path":root+"/link.request.bin",**pin(link)})==link,"actual linker input complete")
 image=read(cold["native"]);need(pin(image)=={"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]}=={"bytes":B["native_bytes"],"sha256":B["native_sha256"]}and len(image)<=q["limits"]["image_bytes"]and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2,"actual ET_EXEC")
 need(proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0,"actual linker clean0")
 read({"path":root+"/link.stderr","bytes":0,"sha256":hashlib.sha256(b"").hexdigest()})
 for name in("candidate_canonical","candidate_matching"):
  need(requests[name]["native"]==cold["native"]and requests[name]["source_index"]==H["source_index"],"candidate uses exact cold")
 for name in("baseline_canonical","baseline_matching"):need(requests[name]["native"]==q["parent_native"]and requests[name]["source_index"]==H["parent_source_index"],"baseline uses original2604")
 return {"status":"PASS_FINITE_SCAN_NOGRAD_REFERENCE_BASELINE_CANDIDATE_AND_COLD_REPLAY","jobs":job_summary,"comparisons":comparisons,"reference":32,"fixed_provenance_predicates":11,"native":cold["native"],"source_index":H["source_index"],"counts":H["counts"],"all14limits":q["limits"],"cold64_plus1":True,"changed_objects":["scan3920v1_12"],"unchanged_objects":63,"max_stack_path":budget["maximum_path_bytes"],"whole_original_methods_executed":False,"full_SOURCE":None,"full_3918":None,"full_PyTorch_qualification":False}
