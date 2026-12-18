#!/usr/bin/env python3
"""Execute the complete I64 cold observer once under the unchanged process supervisor."""
import ast,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,urllib.request
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-fma3395-int64-complete-admission-v2")
REPO=ROOT/"repository"
HERE=REPO/"tests/training_fma3395_int64_shared_v1"
PAIRED=Path("/tmp/HeptaTorch-fma3395-int64-argument-paired-v1/build")
SUP=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository/tests/current_runtime_process.py")
CAPSULE=dict(bytes=342286,sha256="21b2b5882570ed9b0942aca3547af0e259f783b63ee4cef31dd970e640681637")
LOCK="98b2d07bab2c89210146f7d840e1bfd55db043ac599adae56984a281c544df39"
def need(v,m):
 if not v:raise ValueError("complete I64 cold observation: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"whole ordinary input "+str(p))
 raw=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==a.st_size,"stable entire input")
 return raw
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);need(read(p)==b,"whole created file")
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def resources():
 rows=[r.split() for r in Path("/proc/meminfo").read_text().splitlines() if r.startswith("MemAvailable:")]
 need(len(rows)==1 and rows[0][2]=="kB","actual memory units")
 return dict(memory_available_bytes=int(rows[0][1])*1024,disk_free_bytes=shutil.disk_usage(ROOT.parent).free)
def original_absence():
 old=Path("/tmp/HeptaTorch-fma3395-int64-complete-admission-v1")
 try:old.lstat()
 except FileNotFoundError:pass
 else:raise ValueError("old observation output exists; successor remains unstarted")
 marker=str(old).encode(); hits=[]; scanned=0; vanished=0
 for proc in Path("/proc").iterdir():
  if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
  try:cmd=(proc/"cmdline").read_bytes()
  except FileNotFoundError:vanished+=1;continue
  except ProcessLookupError:vanished+=1;continue
  scanned+=1
  parts=cmd.split(bytes((0,)))
  original_code=any(parts[i]==b"-c" and hashlib.sha256(parts[i+1]).hexdigest()=="b174a44f532256d372fc8ceb037f608023a17fccf6548e316a4e0022d3850dfc" for i in range(len(parts)-1))
  original_path=any(marker+b"/" in x for x in parts)
  if original_code or original_path:hits.append(dict(pid=int(proc.name),cmdline_sha256=hashlib.sha256(cmd).hexdigest(),original_code=original_code,original_path=original_path))
 need(not hits,"original matching process absence")
 return dict(old_output=str(old),old_output_absent=True,original_process_matches=hits,proc_entries_read=scanned,proc_entries_vanished=vanished,original_job="1a288e21820-774e-5174",original_digest="d6b3c725eb81fb8fd06a2f736bfd5129f904d1f1a4e53e64273835cddb374e6a",future_original_launch_fenced=True,fence_sha256="3f5329a869f771e6e3d353d6febb9b6eb77d8a51f2c99d79ae1eb18828b578c8",historical_execution_outcome="unknown")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated Python3.12")
 os.umask(0o022);request_raw=sys.stdin.buffer.read();request=json.loads(request_raw);ref=request["ref"]
 need(len(ref)==40 and all(x in "0123456789abcdef" for x in ref),"fixed complete source revision")
 before=resources();need(before["memory_available_bytes"]>=3<<30 and before["disk_free_bytes"]>=2<<30,"original source startup reserves")
 absence=original_absence()
 need(not ROOT.exists(),"fresh create-only observation root");ROOT.mkdir();write(ROOT/"request.json",request_raw);save(ROOT/"original-fenced-identity-absence.json",absence)
 url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+ref+"/tests/training_fma3395_int64_shared_v1/transport/source-capsule.json"
 with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-complete-I64-cold-reader"}),timeout=120) as response:
  need(response.status==200,"whole immutable source response");raw=response.read(CAPSULE["bytes"]+1);need(response.read(1)==b"","whole source response EOF")
 need(pin(raw)==CAPSULE,"entire frozen source capsule");data=json.loads(raw)
 need(data["schema"]=="heptatorch.complete-I64-cold-admission-source-capsule.v1" and len(data["files"])==len(data["pins"])==30,"all30 complete source files")
 write(ROOT/"source-capsule.json",raw);fixed={str(ROOT/"source-capsule.json"):CAPSULE}
 for name,text in data["files"].items():
  need(Path(name).name==name,"contained complete source filename");b=text.encode();need(pin(b)==data["pins"][name],"whole original source member")
  if name.endswith(".py"):ast.parse(b,filename=str(HERE/name))
  write(HERE/name,b);fixed[str(HERE/name)]=pin(b)
 need(pin(read(HERE/"observer-source-lock.json"))["sha256"]==LOCK,"whole observer source lock")
 supervisor=read(SUP);need(pin(supervisor)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole unchanged original supervisor")
 fixed[str(SUP)]=pin(supervisor);save(ROOT/"complete-source-inputs.json",fixed)
 spec=importlib.util.spec_from_file_location("complete_I64_original_process",SUP);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 logs=ROOT/"control";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(HERE/"observe.py"),"--paired",str(PAIRED),"--output",str(ROOT/"readback"),"--source-lock-sha256",LOCK]
 save(logs/"request.json",dict(argv=argv,cwd=str(REPO),timeout_seconds=1800))
 receipt=P.execute(argv,logs,1800,cwd=REPO,mirror_stderr=False);save(logs/"process.json",receipt);streams={}
 for ch in ("stdout","stderr"):
  raw=read(logs/("runner."+ch));need(pin(raw)==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"whole original supervised stream");streams[ch]=pin(raw)
 okay=receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup"))
 report=None;profile=None;proof=None
 if (ROOT/"readback/report.json").exists():report=json.loads(read(ROOT/"readback/report.json"))
 if okay:
  need(report is not None and report["status"]=="PASS_OBSERVED_COMPLETE_PAIR","original complete observer report")
  profile_raw=read(ROOT/"readback/execution-lock.json");profile=json.loads(profile_raw)
  need(pin(profile_raw)==report["profile"] and profile["status"]=="PASS_OBSERVED_COMPLETE_PAIR" and profile["source"]==dict(bytes=11118177,sha256="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"),"actual full source observation")
  need(profile["native"]==dict(bytes=12525568,sha256="cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5") and profile["units"]==29 and profile["products"]==94,"actual two complete cold trees")
  need(Path(profile["complete_readback"]["path"])==ROOT/"readback/complete-cold-readback.json","exact whole proof physical path")
  proof_raw=read(profile["complete_readback"]["path"]);proof=pin(proof_raw);need(proof=={k:profile["complete_readback"][k] for k in ("bytes","sha256")},"entire complete original cold proof")
  packed=gzip.compress(proof_raw,mtime=0);write(ROOT/"readback/complete-cold-readback.json.gz",packed);need(gzip.decompress(read(ROOT/"readback/complete-cold-readback.json.gz"))==proof_raw,"complete gzip EOF/CRC and raw bytes")
 need(all(pin(read(p))==w for p,w in fixed.items()),"all complete source inputs unchanged")
 after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"original final resource reserves")
 result=dict(schema="heptatorch.actual-I64-complete-cold-observation.v1",status="PASS_COMPLETE_I64_COLD_OBSERVATION_ONLY" if okay else "FAIL_COMPLETE_I64_COLD_OBSERVATION_RETAINED",process=receipt,streams=streams,original_observer_report=report,execution_profile=pin(profile_raw) if okay else None,complete_proof=proof,all_source_inputs_unchanged=True,resource_before=before,resource_after=after,native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
 save(ROOT/"report.json",result);print(json.dumps({k:result[k] for k in ("status","execution_profile","complete_proof","native_executed","Torch_executed")},sort_keys=True),flush=True)
 return int(not okay)
if __name__=="__main__":raise SystemExit(main())
