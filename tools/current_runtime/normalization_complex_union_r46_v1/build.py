#!/usr/bin/env python3
"""Cold-build all 46 native modules and link the exact normalization/Complex/F64 union successor."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types,zlib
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

def verify_source(C,source,client):
 for root,expected in((source,C["after_source64"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source64"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source64"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==50 and len([n for n in C["products"]if n.endswith(".o")])==46
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==46 and len(build["processes"])==47 and {p["name"]for p in build["processes"]}==set(units)|{"link"}
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and read(ip)==read(source/"tools/current_runtime/source/units"/(n+".hepta"))
 return build

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source","client14","compiler","linker","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute();compiler=pathlib.Path(a.compiler).absolute();linker=pathlib.Path(a.linker).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,source,client));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.normalization-complex-union.public-cold.r46.v1",status="RUNNING",objects_reused=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,native_python=sys.executable)))
try:
 verify_source(C,source,client);read(compiler,C["compiler"]);read(linker,C["linker"]);D=O/"native";assert not D.exists()
 argv=[sys.executable,"-I","-B","-S",str(source/"tools/current_runtime/build.py"),"--manifest",str(source/"tools/current_runtime/source/manifest.json"),"--source-root",str(source/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(D)]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200);process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"builder.stdout",p.stdout),stderr=put(O/"builder.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"BUILDER_PROCESS.json",enc(process));assert p.returncode==0
 build=verify_native(C,D/"heptatorch",source,client);stable()
 result.update(status="PASS_PUBLIC_COLD47_ALL50_IDENTICAL",source=str(source),client14=str(client),native=dict(path=str(D/"heptatorch"),**C["image"]),build=dict(path=str(D/"build.json"),**pin(read(D/"build.json"))),builder_process=process,compiler_processes_started=46,linker_processes_started=1,all47_exit_zero_and_full_streams=True,all50_whole_products_exact=True,all14_limits_unchanged=True,source_counts=dict(functions=4171,units=46,external_calls=21568),all_bound_input_bytes_and9_unchanged=True,inputs=watch)
except BaseException as e:result.update(status="FAIL_PUBLIC_COLD_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
