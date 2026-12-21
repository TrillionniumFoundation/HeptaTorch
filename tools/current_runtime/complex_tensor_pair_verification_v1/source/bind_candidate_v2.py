"""Bind a completed cold build to a new numerical-test request; not a qualification gate."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/var/tmp/HeptaTorch-numeric-complex-pair-tests-v1")
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),str(p)
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 p=Path(p);s=physical(p);b=p.read_bytes();assert s==physical(p)
 return b,dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),physical=s)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return read(p)[1]
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--pins",type=Path,required=True);ap.add_argument("--pins-sha256",required=True)
args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
raw,rid=read(args.pins);assert rid["sha256"]==args.pins_sha256
pins=json.loads(raw);assert pins["schema"]=="heptatorch.complex-pair.successor-producer.v1"
before={str(args.pins):rid};data={}
for name in ("image","source","manifest","build"):
 p=Path(pins[name]["path"]);b,i=read(p)
 assert {k:i[k] for k in ("bytes","sha256")}=={k:pins[name][k] for k in ("bytes","sha256")},name
 before[str(p)]=i;data[name]=b
build=json.loads(data["build"]);old_path=ROOT/"inputs/candidate-v1-build.json";old_raw,old_id=read(old_path);old=json.loads(old_raw)
assert old_id["sha256"]=="298bc6b70db7be43cb1f2d9c4b097c0f4d2c09de232bda8a69313c8f0ab48f68";before[str(old_path)]=old_id
assert build["schema"]==old["schema"]=="heptatorch.complete-runtime-build.v1"
assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] and build["link_exit"]==0
assert build["objects_reused"] is False and build["runtime_qualified"] is False
assert build["limits"]==old["limits"] and len(build["limits"])==14
for key in ("compiler_sha256","linker_sha256","stack_inspector_sha256"):assert build[key]==old[key]
assert build["native_bytes"]==pins["image"]["bytes"] and build["native_sha256"]==pins["image"]["sha256"]
assert build["source_sha256"]==pins["source"]["sha256"] and build["manifest_sha256"]==pins["manifest"]["sha256"]
assert build["units_planned"]==len(build["units"])==31 and len(build["processes"])==32 and len(build["inputs"])==37
for key in ("source","manifest"):
 assert build["inputs"][pins[key]["path"]]=={k:pins[key][k] for k in ("bytes","sha256")}
for p,wanted in build["inputs"].items():
 b,i=read(Path(p));assert {k:i[k] for k in ("bytes","sha256")}==wanted
 assert p not in before or before[p]==i;before[p]=i
units={x["name"]:x for x in build["units"]};assert len(units)==31
for process in build["processes"]:
 assert process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
 assert process["stderr_bytes"]==0
 if process["name"]=="link":
  assert process["stdout_bytes"]==pins["image"]["bytes"] and process["stdout_sha256"]==pins["image"]["sha256"]
  assert process["input_bytes"]<=build["limits"]["link_bytes"]
 else:
  unit=units[process["name"]]
  assert unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0
  assert process["stdout_bytes"]==unit["object_bytes"] and process["stdout_sha256"]==unit["object_sha256"]
  assert process["input_sha256"]==unit["source_sha256"] and process["input_bytes"]<=build["limits"]["source_bytes"]
  for key,limit in (("functions","functions"),("blocks","blocks"),("instructions","instructions"),("object_bytes","object_bytes")):
   assert unit[key]<=build["limits"][limit]
assert {x["name"] for x in build["processes"]}==set(units)|{"link"}
assert pins["image"]["bytes"]<=build["limits"]["image_bytes"]
assert build["stack"]["required_stack_bytes"]<=build["limits"]["stack_bytes"]
assert build["stack"]["maximum_path_bytes"]<=build["limits"]["stack_path_bytes"]
assert build["stack"]["reserved_helper_and_startup_bytes"]==build["limits"]["stack_reserve_bytes"]
after={p:read(Path(p))[1] for p in before};assert before==after
request=ROOT/"inputs/candidate-v2-producer.json";request_id=save(request,raw)
report=dict(status="PASS_CURRENT_BYTES_BOUND_TO_COMPLETED_BUILD",producer_request=str(request),producer_request_pin=request_id,
 checked_inputs=before,all_current_input_bytes_physically_unchanged=True,build_tools=32,units=31,
 original_14_limits_unchanged=True,historical_physical_identity_inferred=False,native_executed=False,torch_executed=False,
 strict_pair_qualified=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
out=ROOT/"operator/candidate-v2-producer-binding.json";identity=save(out,enc(report))
print(json.dumps(dict(status=report["status"],report=str(out),report_identity=identity,request=str(request),request_identity=request_id),sort_keys=True),flush=True)
