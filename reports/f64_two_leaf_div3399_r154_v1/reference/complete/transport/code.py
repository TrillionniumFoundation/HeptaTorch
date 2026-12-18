import gzip,hashlib,json,os,stat,sys,traceback
from pathlib import Path
AUDIT=dict(process_attempts=0,network_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data-only copy forbids any execution")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data-only copy forbids network")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs={}
def read(p,want=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"whole ordinary source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole source")
 actual=pin(b);need(want is None or actual==want,"whole pinned source "+str(p));need(str(p) not in inputs or inputs[str(p)]==actual,"source changed");inputs[str(p)]=actual;return b
def write(p,b):
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only output");return pin(b)
def save(p,v):return write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
raw=sys.stdin.buffer.read();need(pin(raw)=={"bytes":962,"sha256":"bc74704cd1d43fe097ff5a7383bfdb66778a163750632a3bdf05b03905492212"},"whole frozen copy config");C=json.loads(raw);R=Path(C["root"]);O=Path(C["output"]);O.mkdir(parents=True,exist_ok=False);write(O/"config.json",raw)
result=dict(schema=C["schema"],status="FAIL_RETAINED",Torch_executed=False,native_executed=False,reference_rescanned=False)
try:
 outer_raw=read(R/"actual/report.json",C["outer"]);outer=json.loads(outer_raw)
 need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH48_F64_DIVISION_AND_FULL_CUSTODY" and outer["error"] is None and outer["entire_before_after_custody_equal"],"complete original reference succeeded")
 numeric=read(R/"actual/actual-provenance/native-reference.json",C["numeric"]);need(C["numeric"]==outer["actual_native_reference"],"whole same actual numeric report")
 names=["actual/report.json","actual/actual-provenance/report.json","actual/actual-provenance/div48-report.json","source-admission.json","actual/process/request-intent.json","actual/process/runner.json","actual/process/runner.stdout","actual/process/runner.stderr","source/source-index.json"]
 values={name:read(R/name) for name in names}
 need(pin(values[names[1]])==outer["actual_eleven_report"] and pin(values[names[2]])==outer["actual_div48_report"] and pin(values[names[3]])==C["source_admission"],"all entire observed provenance and source reports")
 need(json.loads(values[names[4]])==outer["request_intent"] and json.loads(values[names[5]])==outer["process"],"whole original child request and process")
 for channel in ("stdout","stderr"):need(pin(values["actual/process/runner."+channel])==dict(bytes=outer["process"][channel+"_bytes"],sha256=outer["process"][channel+"_sha256"]),"whole child output")
 need(values["actual/process/runner.stderr"]==b"","complete empty stderr")
 index=json.loads(values[names[8]]);need(pin(values[names[8]])==C["source_manifest"],"whole same25 source manifest")
 need(set(p.name for p in (R/"source").iterdir())==set(index["files"])|{"source-index.json"},"closed complete25 source population")
 for name,want in index["files"].items():read(R/"source"/name,want)
 custody=[read(p,C["custody"]) for p in (R/"actual/complete-private-before.json",R/"actual/complete-private-after.json",Path(C["canonical_custody"]))]
 need(custody[0]==custody[1]==custody[2],"every actual custody byte equals complete frozen canonical record")
 for channel in ("before","after"):need({k:outer[channel][k] for k in ("bytes","sha256")}==C["custody"],"actual custody binding")
 packet=dict(schema="heptatorch.div48.complete-reference-texts.r154.v1",files={name:dict(pin=pin(value),text=value.decode()) for name,value in values.items()})
 packet_raw=(json.dumps(packet,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 ng=gzip.compress(numeric,compresslevel=9,mtime=0);mg=gzip.compress(packet_raw,compresslevel=9,mtime=0)
 need(gzip.decompress(ng)==numeric and gzip.decompress(mg)==packet_raw,"complete two archive round trips")
 numeric_gzip=write(O/"native-reference.json.gz",ng);metadata_gzip=write(O/"metadata-packet.json.gz",mg)
 for path,want in list(inputs.items()):need(pin(read(path))==want,"all full inputs reread")
 need(AUDIT==dict(process_attempts=0,network_attempts=0),"copy-only audit")
 result.update(status="PASS_COMPLETE_DIV48_EXISTING_REFERENCE_COPY_ONLY",numeric=C["numeric"],numeric_gzip=numeric_gzip,metadata=pin(packet_raw),metadata_gzip=metadata_gzip,custody=C["custody"],all_three_entire_custody_files_identical=True,source_manifest=C["source_manifest"],metadata_files=len(values),source_files=len(index["files"])+1,inputs=inputs,all_inputs_unchanged=True,audit=AUDIT)
except BaseException:result["error"]=traceback.format_exc()
save(O/"report.json",result);print(json.dumps(result),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_DIV48_EXISTING_REFERENCE_COPY_ONLY"))
