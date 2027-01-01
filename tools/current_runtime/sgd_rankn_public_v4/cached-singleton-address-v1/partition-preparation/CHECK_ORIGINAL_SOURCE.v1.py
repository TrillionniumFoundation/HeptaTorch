#!/usr/bin/env python3
"""Minimal original-builder source parsing only. No compiler, native, VM or oracle."""
import hashlib,importlib.util,json,os,pathlib,resource,signal,sys,time,traceback,zipfile
R=pathlib.Path("/workspace/heptatorch-precision-rankn-cached-address-v1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def plain(v):
 if isinstance(v,bytes):return v.decode()
 if isinstance(v,(tuple,list)):return [plain(x) for x in v]
 if isinstance(v,dict):return {k:plain(x)for k,x in v.items()}
 return v
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time()
out=R/"partition-check-v1";out.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.rankn-sgd.minimal-original-unit-source-check.v1",status="FAIL",controller=pin(pathlib.Path(__file__).read_bytes()),compiler_executed=False,native_executed=False,source_VM_executed=False,full64_package_check=False,qualification_granted=False)
try:
 bp=pathlib.Path("/tmp/heptatorch-empty-gradient-recovery-v1/parent-package/tools/current_runtime/build.py");br=bp.read_bytes();need((len(br),hashlib.sha256(br).hexdigest())==(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),"whole fixed original builder")
 up=R/"partition-preparation/CANDIDATE_UNIT24.hepta";ur=up.read_bytes();need((len(ur),hashlib.sha256(ur).hexdigest())==(222456,"10ac2e74ec24ca22af3cf1faa52df0e64be4e78af242ec1d41e9130cd613e97a"),"whole exact prepared unit")
 report.update(builder=pin(br),unit=pin(ur),stage="parse_original_unit_envelope")
 spec=importlib.util.spec_from_file_location("unchanged_original_builder",bp);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 report["original14_limits"]=M.LIMITS
 unit=M.parse_source(ur,unit=True)
 report["unit_counts"]=dict(definitions=len(unit["definitions"]),imports=len(unit["imports"]),signatures=len(unit["signatures"]),blocks=unit["blocks"],instructions=unit["instructions"])
 zpath=R/"source-capsule/complete.zip";zr=zpath.read_bytes();need((len(zr),hashlib.sha256(zr).hexdigest())==(2792268,"ad5ad22acf7d94765164705aef01c5e49cec4e7f48cdb70690f0dab8e6648519"),"entire fixed runtime ZIP")
 with zipfile.ZipFile(zpath)as z:runtime=z.read("runtime.candidate.hepta")
 need((len(runtime),hashlib.sha256(runtime).hexdigest())==(15757618,"3de1a21707c57c40925f270ee2d802dd9b5f4fbc2ddb7dc0116f098f3811ecea"),"entire exact runtime")
 report.update(runtime=pin(runtime),stage="parse_original_aggregate_envelope")
 aggregate=M.parse_source(runtime);need(aggregate["functions"]==4506,"all4506 original aggregate signatures")
 report["all78_bodies"]={}
 for name,body in unit["definitions"].items():
  need(aggregate["definitions"][name]==body,"every entire unit body matches actual runtime");report["all78_bodies"][name]=pin(body)
 for name,signature in unit["imports"].items():need(aggregate["signatures"][name]==signature,"every original import ABI and effect")
 need(set(unit["exports"])==set(unit["definitions"]),"all local definitions exported")
 need(bp.read_bytes()==br and up.read_bytes()==ur,"whole inputs unchanged")
 report["status"]="PASS_AFFECTED_UNIT_AND_AGGREGATE_SOURCE_ENVELOPES_ONLY"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
data=enc(report)
with (out/"REPORT.json").open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
need((out/"REPORT.json").read_bytes()==data,"whole report readback");signal.alarm(0);print(json.dumps(dict(status=report["status"],failure=report.get("failure"),report=pin(data),elapsed=report["elapsed_seconds"]),sort_keys=True))
raise SystemExit(0 if report["status"].startswith("PASS") else 1)
