#!/usr/bin/env python3
"""Read immutable completed original outputs; collect no new numerical observations."""
import sys
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("readback cannot import Torch")
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("readback cannot start a child")
sys.addaudithook(audit)
import base64,fcntl,gzip,hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-adam-core3708-complete-actual-readback-H-v1")
COLD=Path("/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/native-sampled-v1")
SOURCE={"bytes":11914640,"sha256":"756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc"}
NATIVE={"bytes":13488128,"sha256":"e1a433e507cf5aad12b93505752e75ce879515341028767e5d5619b447b4378d"}
ENVROOT=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
records=[];blobs={};seen={};closed={};groups={};total_unique=0
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns]
def before(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"ordinary complete original "+str(p));return s
def full(p,want=None,keep=False):
 p=Path(p);a=before(p);h=hashlib.sha256();chunks=[];count=0
 with p.open("rb") as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);count+=len(b)
   if keep:chunks.append(b)
 z=before(p);need(ident(a)==ident(z) and count==a.st_size,"whole stable original "+str(p))
 actual=dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),nlink=a.st_nlink,identity=ident(a))
 if want:
  need({k:actual[k] for k in ("bytes","sha256")}=={k:want[k] for k in ("bytes","sha256")},"whole expected original "+str(p))
  if "mode" in want:need(actual["mode"]==want["mode"],"complete original mode "+str(p))
  if "identity" in want:need(actual["identity"]==want["identity"],"complete original physical identity "+str(p))
  if "path" in want:need(want["path"]==str(p),"exact original path")
 key=str(p);need(key not in seen or seen[key]==actual,"one complete original identity");seen[key]=actual
 return (b"".join(chunks) if keep else None),actual
def add(group,relative,path,want=None):
 global total_unique
 need(not Path(relative).is_absolute() and ".." not in Path(relative).parts,"closed record name")
 raw,actual=full(path,want,True);key=actual["sha256"]
 if key not in blobs:
  total_unique+=len(raw);need(total_unique<=536870912,"bounded readback materialization")
  if str(path).endswith(".bin"):encoding="base64";content=base64.b64encode(raw).decode()
  else:
   try:content=raw.decode("utf-8");encoding="utf-8"
   except UnicodeDecodeError:content=base64.b64encode(raw).decode();encoding="base64"
  blobs[key]=dict(bytes=len(raw),encoding=encoding,content=content)
 else:
  row=blobs[key];previous=row["content"].encode() if row["encoding"]=="utf-8" else base64.b64decode(row["content"],validate=True)
  need(previous==raw,"whole duplicate blob equality")
 records.append(dict(group=group,path=relative,original_path=str(path),**actual))
 return raw
def terminal(t,timeout):
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and t["timeout_seconds"]==timeout and not any(t.get(k) for k in BAD),"all original terminal predicates")
def ledger(rows):
 need(type(rows) is dict,"complete input ledger")
 for path,want in rows.items():full(Path(path),want)
def paths(root):
 out=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlink in immutable complete output")
  if p.is_file():before(p);out.append(p.relative_to(root).as_posix())
  else:need(p.is_dir(),"only ordinary directories and files")
 return sorted(out)
def write(path,raw):
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,"entire materialized output")
def collect_native(label,jobroot,outer_pin,data_pin):
 jobroot=Path(jobroot);root=jobroot/"native-sampled-v1";outer=json.loads(full(root/"report.json",outer_pin,True)[0])
 terminal(outer["process"],1200)
 need(outer["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["cases"]==16 and outer["cycles"]==128 and outer["snapshots"]==3104 and outer["frames"]==12512,"entire completed native16")
 need(outer["native_report"]==data_pin,"whole observed mathematical data")
 n=json.loads(full(root/"native/report.json",data_pin,True)[0])
 need(n["status"]=="PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS" and len(n["rows"])==16 and not n["failed_cases"] and n["frames"]==12512 and not n["Torch_executed"] and not n["host_expected_numeric_values_computed"],"complete native observations")
 names=paths(root);closed[str(root)]=names
 for name in names:add(label,name,root/name)
 for p in sorted(jobroot.iterdir()):
  if p.is_file():add(label+"-launch",p.name,p)
 for sub in ("source-gate","source-control"):
  d=jobroot/sub;names2=paths(d);closed[str(d)]=names2
  for name in names2:add(label+"-launch",sub+"/"+name,d/name)
 for i,row in enumerate(n["rows"]):
  d=root/"native"/f"{i:02d}"
  need(json.loads(full(d/"report.json",None,True)[0])==row,"each entire original case report")
  t=json.loads(full(d/"transport.json",None,True)[0]);need(t==row["transport"] and t["frames"]==row["frames"] and t["native"]==NATIVE and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"],"complete original transport")
  for name,key in (("requests.frames.bin","requests"),("responses.frames.bin","responses"),("stderr.bin","stderr"),("stdout-after-eof.bin","stdout_after_final_response")):full(d/name,t[key])
 ledger(n["inputs"]);ledger(outer["inputs"])
 groups[label]=dict(root=str(root),files=len(names),cases=16,cycles=128,snapshots=3104,frames=12512,native_report=data_pin,outer_report=outer_pin,resource_samples=outer["sample_count"],elapsed_seconds=outer["process"]["elapsed_seconds"])
 return n
def collect_reference(label,root,math_name,outer_pin,data_pin,status,cases,cycles,snapshots):
 root=Path(root);names=["report.json","complete-source-gate.json","actual-provenance/report.json","actual-provenance/"+math_name,"process/request-intent.json","process/runner.json","process/runner.stdout","process/runner.stderr","complete-private-before.json","complete-private-after.json"]
 docs={name:add(label,name,root/name) for name in names}
 outer=json.loads(docs["report.json"]);need(pin(docs["report.json"])==outer_pin and pin(docs["actual-provenance/"+math_name])==data_pin,"whole fixed reference pins")
 need(outer["status"]==status and outer["cases"]==cases and outer["cycles"]==cycles and outer["snapshots"]==snapshots and outer["private_files"]==17467 and outer["official_members"]==12567 and outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"],"entire original reference custody")
 terminal(outer["process"],1200);need(json.loads(docs["process/runner.json"])==outer["process"] and json.loads(docs["process/request-intent.json"])==outer["request_intent"],"whole original reference process")
 for channel in ("stdout","stderr"):need(pin(docs["process/runner."+channel])==dict(bytes=outer["process"][channel+"_bytes"],sha256=outer["process"][channel+"_sha256"]),"entire original reference stream")
 need(docs["complete-private-before.json"]==docs["complete-private-after.json"] and pin(docs["complete-private-before.json"])==dict(bytes=13179663,sha256="e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea"),"complete original custody members retained")
 p=json.loads(docs["actual-provenance/report.json"]);data=json.loads(docs["actual-provenance/"+math_name])
 need(pin(docs["actual-provenance/report.json"])==outer["actual_eleven_report"] and p["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and len(p["oracle_provenance"]["checks"])==11 and all(v is True for v in p["oracle_provenance"]["checks"].values()),"all original eleven actual predicates")
 need(data["actual_process"]==p["actual_process"] and data["cases"]==cases and data["cycles"]==cycles and data["snapshots"]==snapshots and len(data["rows"])==cases and data["audit"]==data["original_audit"]=={"process_attempts":0},"same complete proven process and observed data")
 for rows in (outer["inputs"],outer["fixed_sources"],p["inputs"],data["inputs"]):ledger(rows)
 quick=gzip.compress(docs["actual-provenance/"+math_name],mtime=0);write(ROOT/(label+"-mathematics.json.gz"),quick)
 groups[label]=dict(root=str(root),files=10,cases=cases,cycles=cycles,snapshots=snapshots,mathematics=data_pin,mathematics_gzip=pin(quick),outer_report=outer_pin,original_eleven=outer["actual_eleven_report"],custody=pin(docs["complete-private-before.json"]),original_child_timeout_seconds=1200,no_reference_resampling=True)
def collect_cold():
 names=["report.json","build/report.json","build/source/source-admission.json","build/complete-source-admission.json","build/native-first/build.json","build/native-second/build.json","build/native-first-products.json","build/native-second-products.json","control/terminal.json","control/resource-report.json","control/runner.stdout","control/runner.stderr"]
 for phase in ("source","partition","native-first","native-second"):names.extend("build/processes/"+phase+"/"+n for n in ("request.json","terminal.json","runner.stdout","runner.stderr"))
 need(len(names)==28,"original whole28 cold records")
 raw={name:add("cold3708",name,COLD/name) for name in names};j=lambda n:json.loads(raw[n]);outer=j("report.json");pair=j("build/report.json");physical=j("build/complete-source-admission.json")
 need(pin(raw["report.json"])==dict(bytes=13955,sha256="8d8c30cdf1389a082ad8bf1826768207ce466759953097df9e5decc74cc6cf2a") and pin(raw["build/report.json"])==dict(bytes=198673,sha256="7a9a2943022fa33c00f02d60a49a8a603d9388b8a1d8bd54eb4209de9e4397a5"),"exact already completed cold")
 need(pin(raw["build/source/source-admission.json"])==dict(bytes=2770271,sha256="a2cd5e620d05ee7d2cf6b9a57cdc4d7f8bf416aa8a84148f11aecf9f9e21bc5f") and pin(raw["build/complete-source-admission.json"])==dict(bytes=923787,sha256="b2aab80a716370421b50d22b0a845dcee07a234aa880b0fbad4eba9924dc00e1"),"both complete original source/physical report pins")
 need(outer["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and pair["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY" and pair["source"]==outer["source"]==SOURCE and pair["native"]==outer["native"]==NATIVE and pair["functions"]==3708 and pair["units"]==32 and pair["complete_products_identical"] and pair["inputs_unchanged"] and pair["native_limits_unchanged"] and pair["whole_3708_runtime_built"],"complete cold predicates")
 terminal(outer["process"],3600);tables=[j("build/"+side+"-products.json") for side in ("native-first","native-second")];need(tables[0]==tables[1] and len(tables[0])==103,"all103 identical products")
 process_count=0
 for side,table in zip(("native-first","native-second"),tables):
  build=j("build/"+side+"/build.json");directory=COLD/"build"/side
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["units_planned"]==32 and len(build["units"])==32 and len(build["processes"])==33 and build["link_exit"]==0 and not build["objects_reused"] and build["all_inputs_unchanged"],"both complete fresh builds")
  for t in build["processes"]:
   need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"all compiler/link terminals");process_count+=1
  need(set(paths(directory))-{"build.json"}==set(table),"complete product population")
  for name,want in table.items():full(directory/name,want)
  full(directory/"heptatorch",NATIVE)
 for row in pair["processes"]:
  prefix="build/processes/"+row["phase"]+"/";t=j(prefix+"terminal.json");need(t==row["terminal"],"whole phase terminal");terminal(t,1200)
  for ch in ("stdout","stderr"):need(pin(raw[prefix+"runner."+ch])==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"all original phase bytes")
 need(process_count==66 and len(pair["processes"])==4,"complete66 compiler-link and4 phases")
 ledger(pair["inputs"]);ledger(physical["physical_inputs"])
 add("cold3708-source","aggregate.hepta",COLD/"build/source/aggregate.hepta",SOURCE)
 groups["cold3708"]=dict(files=28,source=SOURCE,native=NATIVE,products_per_build=103,units=32,compiler_link_processes=66,resource_samples=outer["sample_count"],pair_inputs=len(pair["inputs"]),physical_inputs=len(physical["physical_inputs"]),aggregate_archived=True,products_rehashed_in_full=True)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated readback only");os.umask(0o022);ROOT.mkdir(exist_ok=False)
 lock=ENVROOT/"private/strict-oracle.lock";_,lock_before=full(lock)
 with lock.open("rb") as f:
  fcntl.flock(f,fcntl.LOCK_SH)
  collect_native("native-f64","/tmp/HeptaTorch-adam-f64-core3708-true-f64-public16-native-H-v2",dict(bytes=9163,sha256="4eec931929a335117ace3666a4353d3cd94874876a7d8c773db2ed2b8fa028cb"),dict(bytes=2322523,sha256="6189b33e5734af92555dc0eb4b3e8f5d9b52d625d0ac84a575c6e47d7b024e9c"))
  collect_native("native-f32","/tmp/HeptaTorch-adam-f64-core3708-original-f32-public16-native-H-v3",dict(bytes=9000,sha256="8d48f30cce65f8b96cf7f3bb00cc9a926fa38def463d78be64eba65b9fb8aac6"),dict(bytes=2271283,sha256="d5aa49c5daf396661ca387d8aaf3586a35096f8863ba7eed6250e68a69c20463"))
  collect_reference("reference7800","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-true-f64-parameter-public16-reference-v1","adam-true-f64-parameter-report.json",dict(bytes=29746,sha256="1c94cf27cf804237c9034920d6b2740bad424bcc5ee48d430ca71730cf43745d"),dict(bytes=2345008,sha256="8bd82949055738cb160c57ba45a7e10a56afe62c62f3aba0c012f1d8397537bd"),"PASS_FIXED_TORCH_ADAM_TRUE_F64_PARAMETER_PUBLIC16_AND_FULL_CUSTODY",16,128,3104)
  collect_reference("reference-wide8","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-binary64-options-f64-public8-reference-v1","adam-binary64-options-f64-report.json",dict(bytes=37621,sha256="ad079b0294be63448ee1986ac070aff5fe4acd17b7c4c3d8ca782303981035d8"),dict(bytes=1190549,sha256="e1ce9aff8448712bd1fd7690b2049d91a1c6423c4baddd84e17efcaf318353eb"),"PASS_FIXED_TORCH_ADAM_BINARY64_OPTIONS_F64_PUBLIC8_AND_FULL_CUSTODY",8,64,1552)
  collect_cold()
  for root,names in closed.items():need(paths(Path(root))==names,"entire frozen output population unchanged")
  for path,want in list(seen.items()):full(Path(path),want)
  need(seen[str(lock)]==lock_before,"complete existing original shared lock unchanged")
 need(AUDIT=={"process_attempts":0,"Torch_import_attempts":0},"no execution or Torch import")
 names={(r["group"],r["path"]) for r in records};need(len(names)==len(records),"unique complete record names")
 payload=dict(schema="heptatorch.complete-core3708-native-reference-archive.v1",records=records,blobs=blobs)
 raw=encode(payload);gz=gzip.compress(raw,mtime=0);need(gzip.decompress(gz)==raw,"complete compression equality")
 write(ROOT/"complete-originals.json.gz",gz)
 parts=[]
 for at in range(0,len(gz),45000):
  name=f"part-{len(parts):04d}.b64";chunk=gz[at:at+45000];text=base64.b64encode(chunk)+b"\n";write(ROOT/name,text);parts.append(dict(path=name,offset=at,decoded=pin(chunk),text=pin(text)))
 result=dict(schema="heptatorch.complete-core3708-native-reference-readback.v1",status="PASS_COMPLETE_ORIGINAL_RECORDS_AND_LIVE_INPUT_REREAD",groups=groups,records=len(records),unique_blobs=len(blobs),materialized_original_bytes=sum(r["bytes"] for r in records),unique_original_bytes=total_unique,archive_raw=pin(raw),archive_gzip=pin(gz),parts=parts,files=records,physical_inputs_reread=len(seen),audit=AUDIT,source=SOURCE,native=NATIVE,compiler_linker_or_native_executed_here=False,Torch_executed_here=False,new_numerical_qualification_granted=False)
 index=encode(result);write(ROOT/"index.json",index);index_gzip=gzip.compress(index,mtime=0);write(ROOT/"index.json.gz",index_gzip)
 report={k:v for k,v in result.items() if k not in ("files","parts")};report.update(index=pin(index),index_gzip=pin(index_gzip))
 write(ROOT/"report.json",encode(report))
 print(json.dumps({k:report[k] for k in ("status","records","unique_blobs","archive_raw","archive_gzip","index","index_gzip","physical_inputs_reread","audit")}),flush=True)
if __name__=="__main__":main()
