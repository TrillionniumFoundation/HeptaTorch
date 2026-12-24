"""Verify the published Softplus/Mish shared-F32 source and independently rebuild its exact native image."""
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
a=ap.parse_args();repo=Path(a.repository).absolute();O=Path(a.output).absolute()
need(platform.system()=="Linux"and platform.machine()in("x86_64","amd64"),"original toolchain platform")
Lraw=read(Path(__file__).parent/"LOCK.json");need(pin(Lraw)["sha256"]==a.lock_sha256,"pinned gate lock");L=json.loads(Lraw)
need(len(L["source_publication"]["commit"])==40,"published source commit")
scope=PurePosixPath(L["source_scope"]);need(not scope.is_absolute()and ".."not in scope.parts,"scoped repository")
N=repo.joinpath(*scope.parts);names={p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file()}
need(names==set(L["files"])and len(names)==L["namespace_files"],"exact complete frozen namespace")
for n,e in L["files"].items():
 p=PurePosixPath(n);need(not p.is_absolute()and ".."not in p.parts,"safe source member");f=N.joinpath(*p.parts);b=read(f)
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"full source content")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha1"],"full Git identity")
 need(("100755"if f.stat().st_mode&0o111 else"100644")==e["mode"],"source Git mode")
bundle=json.loads(read(N/"BUNDLE.json"));need(bundle["files"]==L["payload_files"]and bundle["unique_blobs"]==L["unique_blobs"]and len(bundle["shards"])==L["shards"]and sum(x["bytes"]for x in L["files"].values())==L["namespace_bytes"],"complete source bundle identity")
need(not any(x.is_symlink()for x in(O,*O.parents)),"direct fresh output");O.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(N/"REBUILD_SOURCE.py"),"--output",str(O/"rebuild"),"--build-native"]
started=time.monotonic()
try:p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"})
except subprocess.TimeoutExpired as e:
 put(O/"rebuild.stdout",e.stdout or b"");put(O/"rebuild.stderr",e.stderr or b"");put(O/"FAILURE.json",enc({"timed_out":True,"stdout_EOF":False,"stderr_EOF":False}));raise
so=put(O/"rebuild.stdout",p.stdout);se=put(O/"rebuild.stderr",p.stderr)
process={"argv":argv,"exit_code":p.returncode,"stdout":so,"stderr":se,"stdout_EOF":True,"stderr_EOF":True,"seconds":time.monotonic()-started}
put(O/"PROCESS.json",enc(process));need(p.returncode==0 and not p.stderr,"original whole-source cold entry")

C=O/"rebuild"/"cold";R=O/"rebuild"/"restored"
portable=json.loads(read(O/"rebuild"/"REPORT.json"));verification=json.loads(read(O/"rebuild"/"verification"/"REPORT.json"))
need(portable["status"]=="PASS_FULL_SOURCE_INVERSES_AND_COLD65"and portable["native"]==L["native"]and not portable["behavior_executed_here"],"complete portable result")
need(verification["status"]=="PASS_FULL_SOURCE_AND_PARENT_INVERSES"and len(verification["parents"])==L["parents"]and verification["limits"]==L["limits"]and not verification["native_executed"],"complete source and original parent inverses")
inventory=json.loads(read(R/"RESTORATION.json"));need(len(inventory["files"])==L["payload_files"],"whole restored inventory")
need(verification["source_files"]==L["source_files"]and verification["client_files"]==L["client_files"]and set(verification["parents"])==set(L["parent_labels"]),"exact source82/client14 and four parent identities")
P=json.loads(read(R/"PACKAGE.json"));need(P["native"]==L["native"]and P["cold_products"]==L["cold_products"],"original qualified package identity")
build=json.loads(read(C/"build.json"))
need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==L["limits"]and build["functions"]==build["complete_core_bodies_matched"]==L["functions"]and build["all_inputs_unchanged"]and not build["objects_reused"],"original cold gates")
need(len(build["units"])==64 and len(build["processes"])==65 and len(L["cold_products"])==65,"complete fresh cold65")
need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in build["processes"]),"all original child processes complete")
products={}
for name,e in L["cold_products"].items():
 b=read(C/name);need(pin(b)==e,"exact cold product "+name);products[name]=pin(b)
source=R/P["trees"]["current"]["source82"]["root"];manifest=json.loads(read(source/"tools/current_runtime/source/manifest.json"));entries={x["name"]:x for x in manifest["units"]}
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
report={"schema":"heptatorch.softplus-mish-shared-f32.actual-source-ci.r46.v1","status":"PASS_SOFTPLUS_MISH_SHARED_FP_SOURCE_INVERSES_AND_EXACT_COLD65","source_publication":L["source_publication"],"namespace_files":L["namespace_files"],"payload_files":L["payload_files"],"parents":L["parents"],"functions":L["functions"],"units":L["units"],"external_calls":relocations,"limits":L["limits"],"native":L["native"],"all65_original_products_identical":True,"cold_products":products,"process":process,"complete_read_physical_metadata":dict(observed),"source_verification":pin(read(O/"rebuild"/"verification"/"REPORT.json")),"portable_report":pin(read(O/"rebuild"/"REPORT.json")),"behavioral_qualification_executed":False,"default_runtime_promoted":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":{"path":str(O/"REPORT.json"),**rp},"native":L["native"]},sort_keys=True))
