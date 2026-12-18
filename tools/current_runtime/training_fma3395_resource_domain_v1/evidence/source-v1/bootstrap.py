#!/usr/bin/env python3
"""Restore full r151 source inputs and execute the complete resource-domain proof."""
import ast,base64,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,urllib.request
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-fma3395-resource-domain-v1")
HERE=ROOT/"proof"
PACKAGE="tools/current_runtime/training_fma3395_resource_domain_v1"
SUPERVISOR=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository/tests/current_runtime_process.py")
CAPSULE=dict(bytes=718652,sha256="46ccf66f763e506b57a3b0932b510bc7b261405fc0ca0dbc8b28827d14c33660")
CAPSULE_RAW=dict(bytes=1533617,sha256="7800507394fd4a993f5c0b17bcf41da1e5cc136b3f77c56052cb6a52616a5104")
ADMISSION=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/source-admission.json")
def need(v,m):
 if not v:raise ValueError("complete original resource domain: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"whole regular physical input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return b
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(0o644);need(read(path)==raw,"complete created bytes")
def save(path,value):write(path,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def resources():
 rows=[r.split() for r in Path("/proc/meminfo").read_text().splitlines() if r.startswith("MemAvailable:")]
 need(len(rows)==1 and rows[0][2]=="kB","actual memory units")
 return dict(memory_available_bytes=int(rows[0][1])*1024,disk_free_bytes=shutil.disk_usage(ROOT.parent).free)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated Python3.12")
 os.umask(0o022);raw_request=sys.stdin.buffer.read();outer_request=json.loads(raw_request);ref=outer_request["ref"]
 need(len(ref)==40 and all(x in "0123456789abcdef" for x in ref),"immutable source ref")
 before=resources();need(before["memory_available_bytes"]>=3<<30 and before["disk_free_bytes"]>=2<<30,"original startup memory and disk reserves")
 need(not ROOT.exists(),"new independent resource proof root");ROOT.mkdir();HERE.mkdir();write(ROOT/"request.json",raw_request)
 url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+ref+"/"+PACKAGE+"/transport/source-capsule.json.gz"
 with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-complete-r151-source"}),timeout=120) as response:
  need(response.status==200,"whole immutable source response");packed=response.read(CAPSULE["bytes"]+1);need(response.read(1)==b"","whole source response EOF")
 need(pin(packed)==CAPSULE,"entire compressed source capsule");raw=gzip.decompress(packed);need(pin(raw)==CAPSULE_RAW,"full capsule CRC/length/SHA")
 capsule=json.loads(raw);need(capsule["schema"]=="heptatorch.complete-original-r151-I64-source-capsule.v1","complete capsule schema")
 write(ROOT/"source-capsule.json.gz",packed);fixed={str(ROOT/"source-capsule.json.gz"):CAPSULE}
 for name,text in capsule["files"].items():
  need(Path(name).name==name,"contained entire source filename");b=text.encode();need(pin(b)==capsule["pins"][name],"whole original source member")
  if name.endswith(".py"):ast.parse(b,filename=str(HERE/name))
  write(HERE/name,b);fixed[str(HERE/name)]=pin(b)
 for name,row in capsule["binary"].items():
  need(Path(name).name==name,"contained binary filename")
  b=base64.b64decode(read(HERE/row["from_complete_text_file"]).strip(),validate=True)
  need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"complete original pin archive bytes")
  write(HERE/name,b);fixed[str(HERE/name)]=pin(b)
 request=capsule["request"]
 need(request["full_original_resource_audit"] is True and request["negative_controls"] is True,"full original resource proof and all eight controls are mandatory")
 request_path=HERE/"request.json";save(request_path,request);fixed[str(request_path)]=pin(read(request_path))
 source_path=Path(request["actual_path"]);need(pin(read(source_path))==request["actual"],"entire actual current source")
 fixed[str(source_path)]=request["actual"]
 admission=read(ADMISSION);need(pin(admission)==dict(bytes=3418130,sha256="c4fc87b85d472b829b58debad75e26ed001cae5405103daa085fe19045fdffd0"),"complete actual source admission")
 fixed[str(ADMISSION)]=pin(admission)
 for part in request["pair_parts"]:
  path=Path(request["pair_root"])/part["path"];b=read(path);need(pin(b)==part["text"],"each entire original source pair range");fixed[str(path)]=pin(b)
 supervisor=read(SUPERVISOR);need(pin(supervisor)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole unchanged original supervisor")
 fixed[str(SUPERVISOR)]=pin(supervisor);save(ROOT/"complete-inputs.json",fixed)
 spec=importlib.util.spec_from_file_location("original_resource_process",SUPERVISOR);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 entry=HERE/"run.py";out=ROOT/"execution";logs=ROOT/"control";logs.mkdir()
 child='import runpy,sys\ndef audit(event,args):\n if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"): raise ValueError("original resource source forbids native/child/network")\nsys.addaudithook(audit)\nsys.argv='+repr([str(entry),"--request",str(request_path),"--output",str(out)])+'\nrunpy.run_path('+repr(str(entry))+',run_name="__main__")\n'
 argv=[sys.executable,"-I","-S","-B","-c",child];save(logs/"request.json",dict(argv=argv,cwd=str(HERE),timeout_seconds=1800))
 receipt=P.execute(argv,logs,1800,cwd=HERE,mirror_stderr=False);save(logs/"process.json",receipt)
 streams={}
 for channel in ("stdout","stderr"):
  b=read(logs/("runner."+channel));need(pin(b)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"whole original child stream");streams[channel]=pin(b)
 process_ok=receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup"))
 report=None;proof_pin=None;controls=None
 if (out/"report.json").exists():
  child_report=read(out/"report.json");report=json.loads(child_report)
  if (out/"proof.json").exists():
   proof=read(out/"proof.json");proof_pin=pin(proof);need(proof_pin==report["proof"] and gzip.decompress(read(out/"proof.json.gz"))==proof,"complete original proof and gzip")
  if (out/"controls.json").exists():
   controls_raw=read(out/"controls.json");need(pin(controls_raw)==report["controls"],"complete original corruption report");controls=json.loads(controls_raw)
 need(all(pin(read(path))==want for path,want in fixed.items()),"all complete original and actual inputs reread unchanged")
 after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"original final source resource reserves")
 passed=process_ok and report is not None and report["status"]=="PASS_CONDITIONAL_RESOURCE_AUDIT_SUCCESSOR" and report["full_original_resource_audit"] is True and controls is not None and len(controls["controls"])==8 and all(x["rejected"] for x in controls["controls"])
 result=dict(schema="heptatorch.actual-I64-complete-original-resource-domain-execution.v1",status="PASS_COMPLETE_ORIGINAL_RESOURCE_SOURCE_ONLY" if passed else "FAIL_COMPLETE_ORIGINAL_RESOURCE_SOURCE_RETAINED",process=receipt,streams=streams,source=request["actual"],complete_input_count=len(fixed),all_complete_inputs_unchanged=True,resource_before=before,resource_after=after,original_report=pin(child_report) if report is not None else None,original_proof=proof_pin,all8_negative_controls_rejected=passed,native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False,full_resource7_qualified=False)
 save(ROOT/"report.json",result);print(json.dumps({k:result[k] for k in ("status","source","complete_input_count","original_report","original_proof","all8_negative_controls_rejected","native_executed","Torch_executed","original33_qualified","original35_qualified")},sort_keys=True),flush=True)
 return int(not passed)
if __name__=="__main__":raise SystemExit(main())
