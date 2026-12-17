#!/usr/bin/env python3
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-root-layout2970-unary216-v2")
BUILD=Path("/data/heptatorch-root-layout2970-cold-v1/paired/native-first")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def complete(r):
 return r["started"] is True and r["exit_code"]==0 and r["stdout_EOF"] is True and r["stderr_EOF"] is True and r["stderr_bytes"]==0 and r["forced_cleanup"] is False and not any(r.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return b
def inverse(value,changes):
 for x in reversed(changes):
  assert value.count(x["after"])==1;value=value.replace(x["after"],x["before"])
 return value
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read();assert pin(raw)==dict(bytes=232503,sha256="3aa51ce4d8724becda03f73a0f7953f4daa42127bea2625f7c3bdd6ac9e3f828")
quiescence=read(Path("/data/heptatorch-root-layout2970-2509-quiescence-v1/report.json"));assert pin(quiescence)==dict(bytes=2706,sha256="356c69a14e2779df39125d224fa07a56c47112e70e02393fc97b78b0519fe110")
quiescence=json.loads(quiescence);assert quiescence["status"]=="PASS_FUTURE_FENCED_AND_CURRENTLY_QUIESCENT" and quiescence["formal_fence"]["future_original_launch_fenced"] is True and quiescence["formal_fence"]["retirement_publication_confirmed"] is True and quiescence["matches"]==[] and quiescence["permission_denied"]==[] and quiescence["original_output_exists"] is False
payload=json.loads(raw);assert len(payload["observer"])==21 and len(payload["auxiliary"])==7
ROOT.mkdir();(ROOT/"packet.json").write_bytes(raw);paths={}
for key,dirname in (("observer","native-source"),("auxiliary","source")):
 target=ROOT/dirname;target.mkdir()
 for row in payload[key]:
  name=row["name"];assert "/" not in name and name not in (".","..") and name not in paths.get(dirname,{})
  b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"]
  p=target/name
  with p.open("xb") as f:f.write(b)
  os.chmod(p,0o600);assert read(p)==b
  if p.suffix==".py":compile(b,str(p),"exec")
  paths[str(p)]=dict(pin=pin(b),mode=stat.S_IMODE(p.stat().st_mode))
S=ROOT/"source";O=ROOT/"native-source";image_inverse=json.loads(read(S/"image-inverse.json"));old=read(S/"basis-native216-image2846.py")
assert inverse(read(O/"native48.py").decode(),image_inverse["changes"]).encode()==old and pin(old)==dict(bytes=13478,sha256="ff2f7f503ff627811e7a75d1caa323e8bbd95af470c4ecbfc280c5f067e0c785")
comparison_inverse=json.loads(read(S/"compare-inverse.json"))
assert inverse(read(S/"compare.py").decode(),comparison_inverse["changes"]).encode()==read(S/"basis-current2962-compare.py")
originals={"runtime.hepta":dict(bytes=9708168,sha256="f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7"),"heptatorch":dict(bytes=11161600,sha256="ff89975c9904cbedcd7201688bc019019efedcd57380593cdb745083e29dafab"),"build.json":dict(bytes=88963,sha256="edff615bc4ad7969cf2d56014df65b7aade50f5554d11fe23349262cc85fdd1a")}
for name,want in originals.items():assert pin(read(BUILD/name))==want
assert pin(read(S/"process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("layout2970_process",S/"process.py");process=importlib.util.module_from_spec(sp);sp.loader.exec_module(process)
d=ROOT/"native-process";d.mkdir()
argv=[sys.executable,"-I","-S","-B",str(O/"native48.py"),"--build",str(BUILD),"--out",str(ROOT/"native216")]
dump(ROOT/"native-request.json",dict(argv=argv,build_inputs=originals,source_inputs=paths,packet=pin(raw),all_original_test_logic_unchanged=True))
r=process.execute(argv,d,3600,cwd=ROOT,mirror_stderr=True);dump(ROOT/"native-receipt.json",r);assert complete(r)
normal=json.loads(read(ROOT/"native216/report.json"))
assert normal["cases"]==216 and normal["failed"]==[] and normal["frames"]==31976 and normal["complete_Owner_endpoints"]==63952 and normal["source"]==originals["runtime.hepta"] and normal["native"]==originals["heptatorch"] and normal["build"]==originals["build.json"]
d=ROOT/"metadata-process";d.mkdir();argv=[sys.executable,"-I","-S","-B",str(S/"compare.py")]
dump(ROOT/"metadata-request.json",dict(argv=argv,diagnostic_only=True));r2=process.execute(argv,d,600,cwd=ROOT,mirror_stderr=True);dump(ROOT/"metadata-receipt.json",r2);assert complete(r2)
for p,want in paths.items():assert pin(read(Path(p)))==want["pin"] and stat.S_IMODE(Path(p).stat().st_mode)==want["mode"]
for name,want in originals.items():assert pin(read(BUILD/name))==want
summary=dict(status="PASS_CURRENT2970_NATIVE216_AND_METADATA_DIAGNOSTIC_EXECUTED",normal=pin(read(ROOT/"native216/report.json")),metadata=pin(read(ROOT/"metadata/report.json")),native_receipt=r,metadata_receipt=r2,all_inputs_unchanged=True,source_census=21,metadata_zero_diff_not_implied=True,pure_replay_done=False,full_pytorch_rewrite_complete=False)
dump(ROOT/"summary.json",summary);print(json.dumps({k:v for k,v in summary.items() if not k.endswith("_receipt")}),flush=True)
