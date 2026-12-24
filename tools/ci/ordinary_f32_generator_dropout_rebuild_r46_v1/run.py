"""Verify the frozen Generator/Dropout source, original 326 records and exact fresh cold image."""
import argparse,hashlib,json,os,platform,stat,struct,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");observed={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 p=Path(path);need(not any(x.is_symlink()for x in(p,*p.parents)),"direct input path")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input");b=f.read();need(all(getattr(os.fstat(f.fileno()),k)==getattr(s,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 row={**pin(b),"physical":{k:str(getattr(s,k))for k in FIELDS}}
 need(str(p)not in observed or observed[str(p)]==row,"unchanged complete input identity");observed[str(p)]=row
 return b
def put(path,b):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"durable output");return pin(b)
ap=argparse.ArgumentParser()
for k in("repository","output","lock-sha256"):ap.add_argument("--"+k,required=True)
need(not sys.flags.optimize,"Python assertions enabled");a=ap.parse_args();repo=Path(a.repository).absolute();O=Path(a.output).absolute()
need(platform.system()=="Linux"and platform.machine()in("x86_64","amd64"),"original toolchain platform")
Lraw=read(Path(__file__).parent/"LOCK.json");need(pin(Lraw)["sha256"]==a.lock_sha256,"pinned gate lock");L=json.loads(Lraw)
need(L["source_publication"]["identity"]=="exact_locked_members_bytes_git_modes","frozen source identity")
commit=L["source_publication"]["commit"];need(isinstance(commit,str)and len(commit)==40 and all(c in"0123456789abcdef"for c in commit),"actual published source commit required")
need(L["source_publication"]["repository"]=="TrillionniumFoundation/HeptaTorch","fixed source repository")
scope=PurePosixPath(L["source_scope"]);need(not scope.is_absolute()and ".."not in scope.parts,"scoped repository")
N=repo.joinpath(*scope.parts);names={p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file()}
need(names==set(L["files"])and len(names)==L["namespace_files"],"exact complete frozen namespace")
for n,e in L["files"].items():
 p=PurePosixPath(n);need(not p.is_absolute()and ".."not in p.parts,"safe source member");f=N.joinpath(*p.parts);b=read(f)
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"full source content")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha1"],"full Git identity")
 need(("100755"if f.stat().st_mode&0o111 else"100644")==e["mode"],"source Git mode")
bundle=json.loads(read(N/"SOURCE_BUNDLE.json"));need(bundle["file_count"]==L["payload_files"]and bundle["blob_count"]==L["unique_blobs"]and len(bundle["shards"])==L["shards"]and sum(x["bytes"]for x in L["files"].values())==L["namespace_bytes"],"complete source bundle identity")
need(not any(x.is_symlink()for x in(O,*O.parents)),"direct fresh output");O.mkdir(parents=True,exist_ok=False)
processes_run=[]
def execute(label,script,args,timeout):
 argv=[sys.executable,"-I","-S","-B",str(N/script)]+[str(x)for x in args];started=time.monotonic()
 try:p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"})
 except subprocess.TimeoutExpired as e:
  so=put(O/(label+".stdout"),e.stdout or b"");se=put(O/(label+".stderr"),e.stderr or b"")
  put(O/(label+".FAILURE.json"),enc({"argv":argv,"timed_out":True,"stdout_EOF":False,"stderr_EOF":False,"stdout":so,"stderr":se}));raise
 so=put(O/(label+".stdout"),p.stdout);se=put(O/(label+".stderr"),p.stderr)
 process={"label":label,"argv":argv,"exit_code":p.returncode,"stdout":so,"stderr":se,"stdout_EOF":True,"stderr_EOF":True,"seconds":time.monotonic()-started}
 put(O/(label+".PROCESS.json"),enc(process));processes_run.append(process);need(p.returncode==0 and not p.stderr,"complete original "+label+" entry")
 value=json.loads(p.stdout);put(O/(label+".RESULT.json"),enc(value));return value
R=O/"restored";C=O/"cold";V=O/"inverses"
restoration=execute("restore","restore_source.py",["--output",R],300)
need(restoration["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"and restoration["count"]==L["payload_files"],"complete restored payload")
inventory=json.loads(read(R/"RESTORATION.json"));need(inventory["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"and len(inventory["files"])==L["payload_files"]and not inventory["native_or_worker_executed"],"whole restored inventory")
need({p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}==set(inventory["files"])|{"RESTORATION.json"},"complete restored membership")
for rel,e in inventory["files"].items():
 b=read(R/rel);need(pin(b)=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE((R/rel).stat().st_mode)==e["mode"],"every restored member identity")
P=json.loads(read(R/"PACKAGE.json"));I=json.loads(read(R/"SOURCE_INDEX.json"))
need(P["native"]==L["native"]and P["cold_products"]==L["cold_products"]and P["limits"]==L["limits"],"original package and toolchain limits")
need(P["functions"]==L["functions"]and P["units"]==L["units"]and P["external_calls"]==L["external_calls"]and P["source_files"]==82 and P["client_files"]==14,"complete runtime identity")
need(set(I["parents"])==set(L["parent_labels"])=={"common_4b2f","capacity_d9ff","source13"}and L["parents"]==3,"all three complete source parents")
verification=execute("source-verification","verify_source.py",["--package",R,"--inverse-output",V],300)
need(verification["status"]=="PASS_COMPLETE_SOURCE_AND_THREE_PARENT_INVERSES"and set(verification["parents"])==set(L["parent_labels"])and verification["original_typed_ABI_owners_preserved"]and verification["original14limits"]==L["limits"]and verification["native_not_executed"],"complete source and three whole parent inverses")
need(verification["source_files"]==82 and verification["client_files"]==14 and verification["functions"]==L["functions"]and verification["units"]==L["units"]and verification["external_calls"]==L["external_calls"],"exact current runtime identity")
for label,parent in I["parents"].items():
 v=verification["parents"][label];need(v["source_files"]==82 and v["client_files"]==14 and v["whole_source_and_client_inverse"]and v["all_old_owners_and_typed_ABIs_preserved"],"all original parent contracts")
 for category,folder,count in(("source","source82",82),("client","client14",14)):
  need(len(parent[category])==count,"complete original parent tree")
  for rel,e in parent[category].items():
   expected=read(R/e["path"]);restored=V/label/folder/rel
   need(pin(expected)=={k:e[k]for k in("bytes","sha256")}and read(restored)==expected and stat.S_IMODE(restored.stat().st_mode)==e["mode"],"full original parent inverse bytes and mode")
need(pin(read(R/"PACKAGE.json"))==L["source_package"]and pin(read(R/"SOURCE_INDEX.json"))==L["source_index"],"complete pinned package and source-index bytes")
expect=L["behavior_expectations"]
need(pin(read(R/"QUALIFICATION_INDEX.json"))==L["qualification_index"],"complete qualification index")
qualification=execute("stored-qualifications","verify_qualifications.py",["--package",R,"--output",O/"qualification-comparisons"],300)
need(qualification["status"]==expect["status"]=="PASS_ORIGINAL326_COMPARISON_AND_ALL_STORED_OWNER_WIRE","complete original Generator/Dropout326 comparison")
for key in("cases","passed","owner","replay","generator_cases","dropout_cases","actual_files","wire_frame_pairs","owner_reads","distinct_raw_owner_extents","decoded_owner_bytes"):
 need(qualification[key]==expect[key],"whole original records "+key)
need(qualification["complete_original_comparison_rows_equal"]and qualification["actual_case_semantics_unchanged_by_public_projection"]and qualification["native"]==L["native"]and not qualification["native_or_Torch_executed"]and qualification["full_pytorch_rewrite_complete"]is False,"bounded exact stored original qualification")
privacy=execute("recursive-privacy","verify_privacy.py",["--package",R],300)
need(privacy["status"]=="PASS_RECURSIVE_DECODED_PRIVATE_IDENTITY_SCAN"and privacy["issues"]==[]and privacy["files"]==L["payload_files"]and privacy["all_declared_hex_base64_nested_JSON_and_Owner_extents_scanned"]and privacy["counts"]["owner_extents"]==qualification["distinct_raw_owner_extents"],"complete decoded payload and Owner privacy")
portable=execute("cold-build","REBUILD_SOURCE.py",["--package",R,"--output",C],1200)
need(portable["status"]=="PASS_EXACT_NATIVE_AND_ALL65_COLD_PRODUCTS"and portable["native"]==L["native"]and portable["processes"]==65 and portable["functions"]==L["functions"]and portable["external_calls"]==L["external_calls"]and portable["full_link_request_reconstructed"]and portable["all_original_limits_preserved"]and portable["native_behavior_not_reexecuted"],"complete exact cold result")
build=json.loads(read(C/"build.json"))
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==L["limits"]and build["functions"]==build["complete_core_bodies_matched"]==L["functions"]and build["all_inputs_unchanged"]and not build["objects_reused"],"original cold gates")
need(len(build["units"])==64 and len(build["processes"])==65 and len(L["cold_products"])==65,"complete fresh cold65")
need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in build["processes"]),"all original child processes complete")
products={}
for name,e in L["cold_products"].items():
 b=read(C/name);need(pin(b)==e,"exact cold product "+name);products[name]=pin(b)
source=R/"candidate";manifest=json.loads(read(source/"tools/current_runtime/source/manifest.json"));entries={x["name"]:x for x in manifest["units"]}
need([x["name"]for x in build["units"]]==[x["name"]for x in manifest["units"]],"original object order")
processes={x["name"]:x for x in build["processes"]};objects=[];relocations=0
for u in build["units"]:
 name=u["name"];b=read(C/(name+".o"));src=read(C/(name+".hepta"));p=processes[name]
 need(src==read(source/"tools/current_runtime/source"/entries[name]["path"])and read(C/(name+".stderr"))==b"","complete original compiler source/stderr")
 need(pin(src)=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]}and pin(b)=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]},"whole compiler IO")
 need(b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",b,16)==(1,62),"native original ELF")
 off=struct.unpack_from("<Q",b,40)[0];size,count=struct.unpack_from("<HH",b,58);need(size==64 and off+size*count<=len(b),"complete ELF sections")
 for i in range(count):
  s=struct.unpack_from("<IIQQQQIIQQ",b,off+i*size)
  if s[1]==4:need(s[9]==24 and s[5]%24==0 and s[4]+s[5]<=len(b),"whole relocations");relocations+=s[5]//24
 objects.append(b)
req=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
need(read(C/"link.request.bin")==req and read(C/"link.stderr")==b""and relocations==L["external_calls"],"complete independently reconstructed link input")
p=processes["link"];need(pin(req)=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]}and L["native"]=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]},"whole link IO")
for n,e in L["files"].items():need(pin(read(N/n))=={k:e[k]for k in("bytes","sha256")},"published source unchanged")
report={"schema":"heptatorch.ordinary-f32-generator-dropout.actual-source-ci.r46.v1","status":"PASS_GENERATOR_DROPOUT_SOURCE_STORED326_AND_EXACT_COLD65","source_publication":L["source_publication"],"namespace_files":L["namespace_files"],"payload_files":L["payload_files"],"parents":L["parents"],"functions":L["functions"],"units":L["units"],"external_calls":relocations,"limits":L["limits"],"native":L["native"],"all65_original_products_identical":True,"cold_products":products,"processes":processes_run,"complete_read_physical_metadata":dict(observed),"source_verification":pin(read(O/"source-verification.RESULT.json")),"portable_report":pin(read(O/"cold-build.RESULT.json")),"stored_qualification_results_recomputed":True,"declared_behavior_status":qualification["status"],"observed_cases":qualification["cases"],"passed_cases":qualification["passed"],"open_cases":qualification["cases"]-qualification["passed"],"Owner_records":qualification["owner"],"wire_replay_records":qualification["replay"],"wire_frames":qualification["wire_frame_pairs"],"evidence_files":qualification["actual_files"],"privacy_report":pin(read(O/"recursive-privacy.RESULT.json")),"qualification_report":pin(read(O/"stored-qualifications.RESULT.json")),"behavioral_qualification_executed":False,"default_runtime_promoted":False,"full_generator_rng_subsystem_qualified":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":{"path":str(O/"REPORT.json"),**rp},"native":L["native"]},sort_keys=True))
