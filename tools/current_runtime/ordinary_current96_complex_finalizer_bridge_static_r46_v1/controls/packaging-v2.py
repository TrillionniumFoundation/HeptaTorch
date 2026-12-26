import ast,base64,difflib,hashlib,json,os,pathlib,re,stat,sys,types,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
 if not v:raise ValueError(m)
def read(p,expected=None):
 p=pathlib.Path(p);require(not p.is_symlink(),"no symlink input "+str(p))
 with p.open("rb") as f:
  s=os.fstat(f.fileno());require(stat.S_ISREG(s.st_mode),"regular original input");b=f.read();t=os.fstat(f.fileno())
 require((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink),"stable original bytes")
 if expected is not None:require(pin(b)=={k:expected[k] for k in ("bytes","sha256")},"exact input "+str(p))
 return b
rq=sys.stdin.buffer.read();q=json.loads(rq);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
N=O/"repository"/q["namespace"];N.mkdir(parents=True)
def put(root,rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 require(p.read_bytes()==b and p.stat().st_nlink==1,"complete independent publication file")
 return dict(path=str(p),**pin(b),git_blob_sha1=git(b))
def audit(event,args):
 if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("packaging has no process or network")
 if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("packaging has no Torch")
sys.addaudithook(audit)
put(O,"CONTROLLER.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());put(O,"REQUEST.raw.json",rq)
H=json.loads(read(q["root_handoff"]["path"],q["root_handoff"]));S=json.loads(read(H["product"]["path"],H["product"]))
selected={};groups={};resources={};authorities={};catalog={}
def add(rel,p,expected=None):
 require(rel not in selected,"unique logical member "+rel);selected[rel]=dict(path=str(p),raw=read(p,expected))
def new(rel,b):
 require(rel not in selected,"unique generated member "+rel);selected[rel]=dict(path="explicit generated index",raw=b if isinstance(b,bytes) else enc(b))
add("static/ROOT_BEHAVIOR_HANDOFF.json",q["root_handoff"]["path"],q["root_handoff"])
add("static/ORIGINAL_PROPOSAL.json",H["product"]["path"],H["product"])
add("static/ORIGINAL_PROBE3_DOMAIN.json",H["original_probe3_domain"]["path"],H["original_probe3_domain"])
add("static/ORIGINAL_F32_PREPARATION.json",H["f32_regressions"]["preparation"]["path"],H["f32_regressions"]["preparation"])
for name in ("source","cold"):add("static/ACTUAL_"+name.upper()+".json",H[name]["path"],H[name])
for version in ("before","after"):
 for rel,e in S[version].items():add("client/"+version+"/"+rel,e["path"],e)
for rel,text in q["generated_inputs"].items():new(rel,text.encode())
b=selected["client/before/heptatorch/_tensor.py"]["raw"];a=selected["client/after/heptatorch/_tensor.py"]["raw"]
cur=b
for e in S["edits"]:
 old=e["old"].encode();require(cur.count(old)==1,"one original bridge splice");cur=cur.replace(old,e["new"].encode(),1)
require(cur==a,"three complete forward edits")
for e in reversed(S["edits"]):
 v=e["new"].encode();require(cur.count(v)==1,"one inverse bridge splice");cur=cur.replace(v,e["old"].encode(),1)
require(cur==b,"complete before source reconstructed")
def methods(raw):
 lines=raw.decode().splitlines(keepends=True);res={}
 for cls in ast.parse(raw).body:
  if not isinstance(cls,ast.ClassDef):continue
  for fn in cls.body:
   key=cls.name+"."+getattr(fn,"name","")
   if key in ("TensorSession._attach_native_tensor_finalizer","TensorSession._wrap","Tensor.item"):
    start=sum(len(x.encode()) for x in lines[:fn.lineno-1]);end=sum(len(x.encode()) for x in lines[:fn.end_lineno])
    res[key]=raw[start:end]
 return res
bm,am=methods(b),methods(a);require(len(bm)==len(am)==3,"allthree full methods")
contract=dict(before=pin(b),after=pin(a),methods={n:dict(before=pin(bm[n]),after=pin(am[n]),whole_before=bm[n].decode(),whole_after=am[n].decode())for n in bm})
new("code/METHOD_CONTRACT.json",contract)
inverse=dict(before=S["before"],after=S["after"],changed=["heptatorch/_tensor.py"],unchanged13=sorted(n for n in S["before"] if n!="heptatorch/_tensor.py"),whole_before=b.decode(),whole_after=a.decode(),edits=S["edits"],source82_and_HIA_unchanged=True)
for name in inverse["unchanged13"]:require(selected["client/before/"+name]["raw"]==selected["client/after/"+name]["raw"],"all13 original clients")
new("static/COMPLETE14_FORWARD_INVERSE.json",inverse)
intermediate=b
for e in S["edits"][:2]:intermediate=intermediate.replace(e["old"].encode(),e["new"].encode(),1)
require(pin(intermediate)=={k:H["fault"]["tested_tensor"][k] for k in ("bytes","sha256")},"fault used exact first two edits")
new("client/fault-before-item/heptatorch/_tensor.py",intermediate)
new("static/FAULT_TWO_EDITS_TO_FINAL_THREE.json",dict(before=pin(intermediate),after=pin(a),whole_before=intermediate.decode(),whole_after=a.decode(),edits=[S["edits"][2]],other_two_methods_unchanged=all(methods(intermediate)[k]==am[k] for k in bm if k!="Tensor.item")))

rootdir=pathlib.Path(q["root_handoff"]["path"]).parent
jobdefs={"factory":H["actual_factory"],"reference":H["reference"],"fault":H["fault"]["authority"]}
for name,c in H["f32_regressions"]["cases"].items():jobdefs["f32-"+name]=c["authority"]
for name,e in jobdefs.items():
 catalog[name]=dict(job_dir=str(pathlib.Path(e["runtime_files"]["request.json"]["path"]).parent),expected_exit=0,authority=e)
catalog["comparison"]=dict(job_dir="p008_001/.local/state/hepta-runtime-mac-worker/jobs/"+H["comparison_job"],expected_exit=0,authority=None)
catalog["baseline"]=dict(job_dir=q["baseline_job_dir"],expected_exit=1,authority=None)
catalog["packaging-v1"]=dict(job_dir=q["prior_failure"]["job_dir"],expected_exit=1,authority=None)
for name,j in catalog.items():
 D=pathlib.Path(j["job_dir"]);g="authority/"+name;rows={}
 required=set(j["authority"]["runtime_files"]) if j["authority"] else {"request.json","exit.json","exit.witness.json","stdout.log","stderr.log"}
 if (D/"stdin.bin").exists():required.add("stdin.bin")
 for member in sorted(required):
  expected=j["authority"]["runtime_files"].get(member) if j["authority"] else None
  logical="records/"+g+"/"+member;add(logical,D/member,expected);rows[member]=logical
  put(O,"raw-original/"+g+"/"+member,selected[logical]["raw"])
 req=json.loads(read(D/"request.json"));ex=json.loads(read(D/"exit.json"));w=json.loads(read(D/"exit.witness.json"))
 require(req["job_id"]==ex["job_id"]==w["job_id"] and req["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"],"actual job and nonce")
 require(w["exit_sha256"]==pin(read(D/"exit.json"))["sha256"],"original witness")
 require(ex["exit_code"]==j["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["cancelled"] and not ex["timed_out"],"real complete terminal")
 for stream in ("stdout","stderr"):
  data=read(D/(stream+".log"));require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(data) and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream] is None,"complete original log")
 if j["authority"]:
  auth=j["authority"];require(auth["status"]["job_id"]==ex["job_id"] and auth["status"]["launch_nonce"]==ex["launch_nonce"] and auth["status"]["exit_code"]==ex["exit_code"],"root actual status")
  for stream in ("stdout","stderr"):
   whole=b"".join(page[stream]["text"].encode() for page in auth["pages"]);require(whole==read(D/(stream+".log")),"all original status/read pages")
 require((req.get("stdin_path") is None)==("stdin.bin" not in rows),"actual stdin absence")
 args=req["args"]
 if "-c" in args:new("controls/"+name+".py",args[args.index("-c")+1].encode())
 else:
  scripts=[x for x in args if x.endswith(".py")];require(scripts,"original executable code path")
  add("controls/"+name+".py",scripts[0])
 resources[name]={k:req.get(k)for k in ("executable","args","cwd","env","nice","timeout_seconds","memory_max_bytes","cpu_quota_percent")}
 authorities[name]=dict(expected_exit=j["expected_exit"],files=sorted(rows),stdin_present="stdin.bin" in rows)
 groups[g]=rows
 if name in ("factory","reference","fault") and "stdin.bin" in rows:
  request=json.loads(read(D/"stdin.bin"))
  for key,e in request.get("inputs",{}).items():
   suffix=pathlib.Path(e["path"]).suffix or ".txt"
   logical="controls/"+name+"-inputs/"+key+suffix
   add(logical,e["path"],e)
new("ACTUAL_AUTHORITIES.json",authorities);new("RESOURCE_CONTRACT.json",resources)

outputdefs={"factory":H["contract_inputs"]["native"],"reference":H["contract_inputs"]["reference"],"baseline":H["contract_inputs"]["baseline"],"fault":H["fault"]["report"],"comparison":H["exact_comparison"]["report"]}
for name,c in H["f32_regressions"]["cases"].items():outputdefs["f32-"+name]=c["report"]
for name,e in outputdefs.items():
 D=pathlib.Path(e["path"]).parent;R=json.loads(read(e["path"],e));rows={};allfiles=sorted(p for p in D.rglob("*") if p.is_file())
 for p in allfiles:
  rel=str(p.relative_to(D));logical="records/"+name+"/"+rel
  expected=R.get("artifacts",{}).get(rel)
  add(logical,p,expected);rows[rel]=logical
 if "artifacts"in R:require(set(rows)==set(R["artifacts"])|{"REPORT.json"},"original complete output membership")
 groups[name]=rows
for name,c in H["f32_regressions"]["cases"].items():
 request=json.loads(read(c["request"]["path"],c["request"]));pf=request["entry_manifest"];D=pathlib.Path(pf["path"]).parent
 manifest=json.loads(read(pf["path"],pf));add("original-tests/"+name+"/PACKAGE_FILES.json",pf["path"],pf)
 for rel,e in manifest["files"].items():add("original-tests/"+name+"/"+rel,D/rel,e)
 add("original-tests/"+name+"/ACTUAL_REQUEST.json",c["request"]["path"],c["request"])

def delta(name,b,a):
 bl=b.decode().splitlines(keepends=True);al=a.decode().splitlines(keepends=True);es=[]
 for tag,x,y,c,d in difflib.SequenceMatcher(a=bl,b=al,autojunk=False).get_opcodes():
  if tag!="equal":es.append(dict(before_offset=len("".join(bl[:x]).encode()),after_offset=len("".join(al[:c]).encode()),whole_before="".join(bl[x:y]),whole_after="".join(al[c:d])))
 return dict(name=name,before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode(),exact_edits=es)
new("static/PACKAGING_TEMPLATE_COMPLETE_DERIVATION.json",dict(repairs=[
 delta("failed_v1_producer",read(q["prior_failure"]["directory"]+"/CONTROLLER.py"),sys.orig_argv[sys.orig_argv.index("-c")+1].encode()),
 delta("failed_v1_request",read(q["prior_failure"]["directory"]+"/REQUEST.raw.json"),rq),
 delta("failed_v1_runner",read(q["prior_failure"]["directory"]+"/repository/"+q["namespace"]+"/replay_local_static.py"),q["runner"].encode()),
 delta("producer",read(q["template_controller"]["path"],q["template_controller"]),sys.orig_argv[sys.orig_argv.index("-c")+1].encode()),
 delta("runner",read(q["template_runner"]["path"],q["template_runner"]),q["runner"].encode())],no_reference_or_native_or_cold_rerun=True))

add("static/ORIGINAL_PACKAGING_V1_MANIFEST.json",q["prior_failure"]["directory"]+"/repository/"+q["namespace"]+"/MANIFEST.json")
new("static/PHYSICAL_STORAGE_REVISION.json",dict(original_failure="one logical group bundle exceeded the actual Git blob request16MiB",all_logical_bytes_preserved=True,large_binary_inputs_preserved=True,record_content_addressed=True,duplicate_complete_bytes_shared=True,maximum_physical_part_text_bytes=48000,algorithm_or_product_changed=False,actual_tests_rerun=False))
# Only explicit identity strings are projected. All binary wire and Owner
# observations remain their original byte strings, including every u64.
prefix="recorded-private-"+hashlib.sha256(q["output"].encode()).hexdigest()[:12]+"-"
tokens={"p008_001":"","p013_00000000":"","h0027":"","p009_0028":""}
def collect(x,key=""):
 if isinstance(x,dict):
  for k,v in x.items():collect(v,str(k))
 elif isinstance(x,list):
  for v in x:collect(v,key)
 elif isinstance(x,str):
  if 8<=len(x)<300 and re.search(r"(nonce|invocation.?id|machine.?id|boot.?id|hostname|ssh_target|idempotency_key)$",key,re.I):tokens.setdefault(x,"")
  if len(x)<2000000 and x.lstrip().startswith(("{","[")):
   try:collect(json.loads(x),key)
   except (ValueError,TypeError):pass
for rel,e in selected.items():
 if rel.endswith((".frames.bin",".owner.xz")):continue
 try:t=e["raw"].decode()
 except UnicodeDecodeError:continue
 for v in re.findall(r"(?<![0-9a-f])[0-9a-f]{11}-[0-9a-f]{4}-[0-9a-f]{5}(?![0-9a-f])",t):tokens.setdefault(v,"")
 for v in re.findall(r"(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?![0-9a-f])",t):tokens.setdefault(v,"")
 for v in re.findall(r"/home/[A-Za-z0-9_.-]+",t):tokens.setdefault(v,"")
 try:collect(json.loads(t))
 except ValueError:pass
identity_corpus=[]
for rel,e in selected.items():
 if rel.endswith((".frames.bin",".owner.xz")):continue
 try:identity_corpus.append(e["raw"].decode())
 except UnicodeDecodeError:pass
for i,v in enumerate(sorted(k for k,x in tokens.items() if not x)):
 for serial in range(i,10000):
  alias=("h"+str(serial).zfill(4)) if len(v)==5 else ("p%03d_"%len(v))+str(serial).zfill(len(v)-5)
  require(len(alias)==len(v),"length-preserving aliases keep original inverse offsets")
  if alias not in tokens.values() and not any(alias in text for text in identity_corpus):break
 else:raise ValueError("no collision-free explicit identity alias")
 tokens[v]=alias
require(len(set(tokens.values()))==len(tokens),"one-to-one aliases")
pairs=sorted(tokens.items(),key=lambda x:(-len(x[0]),x[0]))
def project(rel,b):
 if rel.endswith((".frames.bin",".owner.xz")):return b
 try:t=b.decode()
 except UnicodeDecodeError:return b
 require(not any(new in t for _,new in pairs),"alias collision")
 for old,new in pairs:t=t.replace(old,new)
 restored=t
 for old,new in reversed(pairs):restored=restored.replace(new,old)
 require(restored.encode()==b,"complete raw identity inverse")
 require(not any(old in t for old,_ in pairs),"no remaining original identity")
 return t.encode()
projected={};byte_index={};payloads={}
for group,rows in groups.items():
 index[group]={}
 for logical,rel in rows.items():
  b=projected[rel];e=byte_index[rel];key=pin(b)["sha256"]
  if key in payloads:
   require(payloads[key]["bytes"]==b,"exact content-addressed deduplication");parts=payloads[key]["parts"]
  else:
   packed=base64.b64encode(zlib.compress(b,9));parts=[]
   for j in range(0,len(packed),48000):
    name="evidence-bytes/"+key+"-%04d.txt"%(j//48000);put(N,name,packed[j:j+48000]);parts.append(name)
   payloads[key]=dict(bytes=b,parts=parts)
  index[group][logical]=dict(**e,encoding="zlib+base64-parts",parts=parts)
put(N,"ARTIFACTS.json",index);put(N,"PUBLIC_BYTE_INDEX.json",byte_index)
put(N,"IDENTITY_PROJECTION.json",dict(schema="exact-raw-byte-identity-projection",aliases=[dict(alias=b,original_value_pin=pin(a.encode()))for a,b in pairs],
 records=projection,private_originals_preserved=True,binary_frames_projected=False,raw_owner_uint64_projected=False,
 raw_JSON_numbers_reformatted=False,original_authority_raw_copies_preserved=True))
runner=q["runner"].encode();compile(runner,"replay_local_static.py","exec");put(N,"replay_local_static.py",runner)
put(N,"README.md",q["readme"].encode())
boundary=q["boundary"]
put(N,"RESULTS_AND_BOUNDARY.json",boundary)
files={}
for p in sorted(N.rglob("*")):
 if p.is_file():
  b=read(p);files[str(p.relative_to(N))]=dict(**pin(b),git_blob_sha1=git(b))
lp=put(N,"LOCK.json",dict(schema="current96-finalizer-client-bridge-static-lock-r46-v1",files=files,
 native=q["native"],entry="replay_local_static.py --output <new-directory>",CLI_executes_native_Torch_source_compiler_cold=False))
mp=put(N,"MANIFEST.json",dict(files=dict(files,**{"LOCK.json":{k:lp[k]for k in ("bytes","sha256","git_blob_sha1")}})))
package=[]
for p in sorted(N.rglob("*")):
 if p.is_file():
  b=read(p);rel=str(p.relative_to(O/"repository"))
  require(len(json.dumps(dict(repository_full_name="TrillionniumFoundation/HeptaTorch",encoding="utf-8",content=b.decode())).encode())<16*1024*1024,"Git request under16MiB")
  package.append(dict(path=rel,local_path=str(p),**pin(b),git_blob_sha1=git(b)))
pf=put(O,"PACKAGE_FILES.json",dict(namespace=q["namespace"],count=len(package),bytes=sum(e["bytes"]for e in package),files=package))
transport=[]
for i,e in enumerate(package):
 b=read(e["local_path"],e);packed=base64.b64encode(zlib.compress(b,9)).decode();parts=[]
 for j in range(0,len(packed),48000):parts.append(put(O,"transport/%04d-%04d.txt"%(i,j//48000),packed[j:j+48000].encode()))
 transport.append(dict(path=e["path"],bytes=e["bytes"],sha256=e["sha256"],git_blob_sha1=e["git_blob_sha1"],encoding="zlib+base64",parts=parts))
tr=put(O,"TRANSPORT_INDEX.json",dict(count=len(package),files=transport,part_text_maximum=48000))
batches=[];batch=[];total=0
def flush_batch():
 global batch,total
 if not batch:return
 payload=enc(dict(files=[dict(**{k:e[k]for k in ("path","bytes","sha256","git_blob_sha1")},content=read(e["local_path"],e).decode())for e in batch]))
 packed=base64.b64encode(zlib.compress(payload,9));parts=[]
 for j in range(0,len(packed),48000):parts.append(put(O,"transport-batches/%03d-%03d.txt"%(len(batches),j//48000),packed[j:j+48000]))
 batches.append(dict(index=len(batches),count=len(batch),file_bytes=total,logical=pin(payload),encoding="zlib+base64",parts=parts))
 batch=[];total=0
for e in package:
 if batch and (len(batch)>=32 or total+e["bytes"]>700000):flush_batch()
 batch.append(e);total+=e["bytes"]
flush_batch()
bt=put(O,"TRANSPORT_BATCH_INDEX.json",dict(count=len(package),batches=batches,part_text_maximum=48000))
launch=dict(host="h0027",executable="/usr/bin/python3",args=["-I","-S","-B",str(N/"replay_local_static.py"),"--output",str(O/"declared-cli-output")],
 cwd=str(O/"repository"),env={},nice=0,timeout_seconds=1200,memory_max_bytes=4294967296,idempotency_key=q["cli_key"])
ll=put(O,"DECLARED_CLI_LAUNCH.json",launch)
rp=put(O,"REPORT.json",dict(status="PREPARED_PORTABLE_CURRENT96_FINALIZER_BRIDGE_AWAITING_DECLARED_CLI",package_files=pf,
 logical_evidence_members=sum(map(len,groups.values())),raw_actual_authorities=len(authorities),public_identity_projection_records=len(projection),
 all_binary_frames_and_owner_uint64_unchanged=True,raw_original_six_and_witnesses_preserved=True,
 boundary=boundary,runner=dict(path=str(N/"replay_local_static.py"),**pin(runner)),lock=lp,manifest=mp))
hp=put(O,"HANDOFF_PREPARED.json",dict(status="PREPARED_PORTABLE_CURRENT96_FINALIZER_BRIDGE_AWAITING_DECLARED_CLI",report=rp,namespace=str(N),
 package_files=pf,transport=tr,batch_transport=bt,runner=dict(path=str(N/"replay_local_static.py"),**pin(runner)),lock=lp,manifest=mp,launch=ll,
 private_files_outside_PACKAGE_FILES=["PRIVATE_IDENTITY_MAP.json","PRIVATE_ORIGINAL_BYTE_PROJECTION.json","raw-original"],
 actual_test_results=boundary,entry_candidate_generated_by_declared_CLI=True))
print(json.dumps(dict(status="PREPARED_PORTABLE_CURRENT96_FINALIZER_BRIDGE",handoff=hp,report=rp,package_files=pf,transport=tr,batches=bt,launch=ll),sort_keys=True),flush=True)
