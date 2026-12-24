#!/usr/bin/env python3
"""Run the unchanged fixed208 Torch comparison, complete Owner audits and fresh wire replays."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,struct,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row

import time,traceback


def norm(e):return{k:e[k]for k in("bytes","sha256")}
def verify_source(C,source,client):
 for root,expected in((source,C["after_source72"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 assert len(C["after_source72"])==72 and len(C["after_client14"])==14
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and len(C["limits"])==14 and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source72"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source72"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==58 and len([n for n in C["products"]if n.endswith(".o")])==54
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==54 and len(build["processes"])==55 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
 objs={};relas=0
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  raw=read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));out=read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and raw==read(source/"tools/current_runtime/source/units"/(n+".hepta"));objs[n]=out
   off=struct.unpack_from("<Q",out,40)[0];esize,count=struct.unpack_from("<HH",out,58)
   for i in range(count):
    h=struct.unpack_from("<IIQQQQIIQQ",out,off+i*esize)
    if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==C["counts"]["external_calls"]==22246
 request=b"HIACGS01"+struct.pack("<3Q",54,4,0)+b"step"+b"".join(struct.pack("<Q",len(objs[u["name"]]))+objs[u["name"]]for u in build["units"])
 assert read(D/"link.request.bin")==request
 assert read(D/"runtime.hepta")==read(source/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(source/"tools/current_runtime/source/manifest.json")
 for k,n in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"toolchain"/n,C[k])
 return build

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source","cold","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));S=pathlib.Path(a.source).absolute();D=pathlib.Path(a.cold).absolute();O=pathlib.Path(a.output).absolute();read(pathlib.Path(sys.executable).resolve(),C["native_python"])
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,S,D));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.hardswish-inplace.public-fixed208.r46.v1",status="RUNNING",parent_behavior_transferred=False,full_pytorch_rewrite_complete=False);put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
try:
 sr=json.loads(read(S/"REPORT.json"));cr=json.loads(read(D/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_SOURCE72_PARENT70_ROOT14_INVERSE"and cr["status"]=="PASS_PUBLIC_COLD55_ALL58_IDENTICAL"and cr["source"]==sr["source"]
 sp=json.loads(read(sr["source"]["path"],sr["source"]));source=pathlib.Path(sp["candidate"]);client=pathlib.Path(sp["client14"]);native=pathlib.Path(cr["native"]["path"]);assert native==D/"native/heptatorch";verify_native(C,native,source,client)
 for pp in(sr["inputs"],cr["inputs"]):
  for path,e in json.loads(read(pp["path"],pp)).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 controls=C["control_files"];raws={k:read(P/v["file"],v)for k,v in controls.items()};plan0=json.loads(raws["plan"]);plan=copy.deepcopy(plan0);plan["owner_path"]=str(P/controls["owner"]["file"]);inverse=copy.deepcopy(plan);inverse["owner_path"]=plan0["owner_path"];assert enc(inverse)==raws["plan"]and len(plan["cases"])==208
 planpin=put(O/"PLAN.json",enc(plan));put(O/"PLAN_REBINDING.json",enc(dict(original=controls["plan"],changed_fields=["owner_path"],whole_inverse=True,all208_cases_and_predicates_unchanged=True)))
 payload=C["consumed_payloads"]["reference"];encoded=read(P/payload["file"],payload["encoded"]);reference=zlib.decompress(base64.b64decode(encoded,validate=True));assert pin(reference)==payload["raw"];rp=put(O/"REFERENCE.json",reference);refdata=json.loads(reference);assert refdata["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"and refdata["torch_cpu"]=="AVX512"and refdata["threads"]==1
 argv=[sys.executable,"-I","-B","-S",str(P/controls["worker"]["file"]),"--backend","native","--output",str(O/"actual"),"--image",str(native),"--client",str(client),"--expected",C["image"]["sha256"]];env={"PATH":"","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"};start=time.monotonic();p=subprocess.run(argv,input=enc(plan),capture_output=True,env=env,timeout=330)
 process=put(O/"PROCESS.json",enc(dict(argv=argv,env=env,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True)));ab=read(O/"actual/REPORT.json");actual=json.loads(ab);assert p.returncode==0 and not p.stderr and len(actual["cases"])==actual["observed"]==actual["native_sessions"]==208 and not actual["native_imported_oracle_modules"],p.stderr.decode(errors="replace")
 assert all(x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["all_wire_bytes_equal"]for x in actual["cases"])
 argv=[sys.executable,"-I","-B","-S",str(P/controls["compare"]["file"]),"--reference",rp["path"],"--actual",str(O/"actual/REPORT.json"),"--plan",planpin["path"],"--output",str(O/"COMPARISON.json")];p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=30);cmp_proc=put(O/"COMPARISON_PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=put(O/"compare.stdout",p.stdout),stderr=put(O/"compare.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True)));cb=read(O/"COMPARISON.json");comparison=json.loads(cb);assert p.returncode in(0,1)and not p.stderr and comparison["count"]==208
 ok=p.returncode==0 and comparison["status"]=="PASS"and comparison["passed"]==208;stable();result.update(status="PASS_PUBLIC_FIXED208_FULL_OWNER_AND_REPLAY"if ok else"FAIL_PUBLIC_FIXED208_PRESERVED",cases=208,passed=comparison["passed"],source=sr["source"],native=cr["native"],build=cr["build"],actual=dict(path=str(O/"actual/REPORT.json"),**pin(ab)),comparison=dict(path=str(O/"COMPARISON.json"),**pin(cb)),reference=rp,plan=planpin,process=process,comparison_process=cmp_proc,owner_sessions=208,fresh_full_wire_replays=208,all_original_words_metadata_identity_error_messages_warnings_exact=True,original_workers_and_all_comparison_predicates_unchanged=True,original_CPU_profile_unchanged=True,all_bound_bytes_and9_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_FIXED208_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,passed=result.get("passed"),cases=208,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
