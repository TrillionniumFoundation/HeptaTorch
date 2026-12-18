#!/usr/bin/env python3
"""Restore complete original source inputs and run every original dispatch component once."""
import ast,base64,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,time,traceback,urllib.request
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-fma3395-int64-dispatch-domain-v1")
HERE=ROOT/"proof"
SOURCE=Path("/tmp/HeptaTorch-fma3395-int64-argument-source-v3/source/aggregate.hepta")
SUPERVISOR=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository/tests/current_runtime_process.py")
EXPECTED=json.loads("{\"source-capsule.json\":{\"bytes\":346260,\"sha256\":\"c976c8956adf50e1262101062e4ff7c8839df19e46499558453d507cb3131551\"},\"source-index.json\":{\"bytes\":12039,\"sha256\":\"bbe8876a3e80f61c9fe6495cfced64e5b79651139841002e811ef1a13656c1b1\"},\"original-source-packet.gz\":{\"bytes\":2279987,\"sha256\":\"9a4d6da6a8fade635e6f5c4500415f1819158c0fb49b58aafe30da2a8776aaa5\"}}")
PACKAGE="tools/current_runtime/training_fma3395_int64_dispatch_v1"
def need(v,m):
 if not v:raise ValueError("complete actual dispatch: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary whole input")
 b=path.read_bytes();c=path.lstat();need(all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(0o644);need(read(path)==raw,"whole created file")
def save(path,x):write(path,(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def resources():
 rows=[r.split() for r in Path("/proc/meminfo").read_text().splitlines() if r.startswith("MemAvailable:")]
 need(len(rows)==1 and rows[0][2]=="kB","actual memory units")
 return dict(memory_available_bytes=int(rows[0][1])*1024,disk_free_bytes=shutil.disk_usage(ROOT.parent).free)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated Python3.12")
 os.umask(0o022);request_raw=sys.stdin.buffer.read();request=json.loads(request_raw);ref=request["ref"]
 need(len(ref)==40 and all(c in "0123456789abcdef" for c in ref),"immutable complete source ref")
 before=resources();need(before["memory_available_bytes"]>=3<<30 and before["disk_free_bytes"]>=2<<30,"original full source startup reserves")
 need(not ROOT.exists(),"independent new actual source root");ROOT.mkdir();HERE.mkdir();write(ROOT/"request.json",request_raw)
 blobs={};fixed={}
 for name,want in EXPECTED.items():
  url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+ref+"/"+PACKAGE+"/transport/"+name
  with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-original13-complete-source"}),timeout=120) as response:
   need(response.status==200,"whole frozen source response");raw=response.read(want["bytes"]+1);need(response.read(1)==b"","full source response EOF")
  need(pin(raw)==want,"whole original transport input "+name);write(ROOT/"transport"/name,raw);blobs[name]=raw;fixed[str(ROOT/"transport"/name)]=want
 capsule=json.loads(blobs["source-capsule.json"]);need(capsule["schema"]=="heptatorch.original35.complete-dispatch-I64-source-capsule.v1","whole source capsule")
 for name,text in capsule["files"].items():
  need(Path(name).name==name,"contained complete source");raw=text.encode();need(pin(raw)==capsule["pins"][name],"whole source capsule member")
  if name.endswith(".py"):ast.parse(raw,filename=str(HERE/name))
  write(HERE/name,raw);fixed[str(HERE/name)]=pin(raw)
 cfg=json.loads(read(HERE/"config.json"));index=json.loads(blobs["source-index.json"]);packed=blobs["original-source-packet.gz"]
 need(pin(packed)==index["gzip"],"full original compressed source packet")
 complete=gzip.decompress(packed);need(pin(complete)==index["raw"],"full original source packet CRC and SHA")
 need(pin(complete[10930800:13595017])==cfg["canonical_source"],"entire original canonical800 bytes")
 packet_root=HERE/"original-source-packet";offset=0
 for i,row in enumerate(index["parts"]):
  need(row["ordinal"]==i and row["offset"]==offset,"all original ordered packet ranges")
  part=packed[offset:offset+row["bytes"]];need(pin(part)=={k:row[k] for k in ("bytes","sha256")},"each entire original packet range")
  text=base64.b64encode(part)+b"\n";name="part-"+str(i).zfill(2)+".base64"
  need(pin(text)==cfg["external"][name],"whole original packet text");write(packet_root/name,text);fixed[str(packet_root/name)]=pin(text);offset+=row["bytes"]
 need(offset==len(packed) and len(index["parts"])==35,"all35 original parts")
 write(packet_root/"source-index.json",blobs["source-index.json"]);fixed[str(packet_root/"source-index.json")]=pin(blobs["source-index.json"])
 native_source=read(SOURCE);need(pin(native_source)==cfg["actual_source"],"entire current actual source");fixed[str(SOURCE)]=pin(native_source)
 raw=read(SUPERVISOR);need(pin(raw)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete unchanged original process supervisor");fixed[str(SUPERVISOR)]=pin(raw)
 save(ROOT/"complete-inputs.json",fixed)
 spec=importlib.util.spec_from_file_location("original_dispatch_process",SUPERVISOR);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 entry=HERE/"run.py"
 child='import runpy,sys\ndef audit(event,args):\n if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"): raise ValueError("source domain forbids child/native/network")\nsys.addaudithook(audit)\nrunpy.run_path('+repr(str(entry))+',run_name="__main__")\n'
 argv=[sys.executable,"-I","-S","-B","-c",child];logs=ROOT/"control";logs.mkdir();save(logs/"request.json",dict(argv=argv,cwd=str(HERE),timeout_seconds=1800))
 receipt=P.execute(argv,logs,1800,cwd=HERE,mirror_stderr=False);save(logs/"process.json",receipt)
 streams={}
 for channel in ("stdout","stderr"):
  b=read(logs/("runner."+channel));need(pin(b)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"entire original process stream");streams[channel]=pin(b)
 process_ok=receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup"))
 summary=None;raw_report=None
 if (HERE/"summary.json").exists():
  summary=json.loads(read(HERE/"summary.json"));raw_report=read(HERE/"report.json")
  need(pin(raw_report)==summary["report"] and pin(read(HERE/"report.json.gz"))==summary["gzip"] and gzip.decompress(read(HERE/"report.json.gz"))==raw_report,"whole original source report and compressed proof")
 need(all(pin(read(Path(p)))==v for p,v in fixed.items()),"all complete restored and original inputs unchanged")
 after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"original final source reserves")
 passed=process_ok and summary is not None and summary["status"]=="PASS_ALL_ORIGINAL_DISPATCH_COMPONENTS_SOURCE_ONLY" and (summary["stages"],summary["passed"],summary["failed"])==(13,13,0)
 result=dict(schema="heptatorch.actual-I64-original-dispatch.complete-source-execution.v1",status="PASS_COMPLETE_ORIGINAL13_SOURCE_ONLY" if passed else "FAIL_COMPLETE_ORIGINAL13_SOURCE_RETAINED",process=receipt,streams=streams,summary=summary,complete_input_count=len(fixed),all_complete_inputs_unchanged=True,resource_before=before,resource_after=after,source=cfg["actual_source"],native_executed=False,Torch_executed=False,original33_qualified=False,original35_qualified=False)
 save(ROOT/"report.json",result);print(json.dumps({k:result[k] for k in ("status","summary","complete_input_count","native_executed","Torch_executed","original33_qualified","original35_qualified")},sort_keys=True),flush=True)
 return int(not passed)
if __name__=="__main__":raise SystemExit(main())
