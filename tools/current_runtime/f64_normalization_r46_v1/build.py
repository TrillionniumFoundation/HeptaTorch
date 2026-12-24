#!/usr/bin/env python3
"""Cold-build all 49 native modules and link the exact Float64 normalization successor."""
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
 for root,expected in((source,C["after_source67"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 assert len(C["after_source67"])==67 and len(C["after_client14"])==14
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and len(C["limits"])==14 and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source67"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source67"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==53 and len([n for n in C["products"]if n.endswith(".o")])==49
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==49 and len(build["processes"])==50 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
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
 assert relas==C["counts"]["external_calls"]==21866
 request=b"HIACGS01"+struct.pack("<3Q",49,4,0)+b"step"+b"".join(struct.pack("<Q",len(objs[u["name"]]))+objs[u["name"]]for u in build["units"])
 assert read(D/"link.request.bin")==request
 assert read(D/"runtime.hepta")==read(source/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(source/"tools/current_runtime/source/manifest.json")
 for k,n in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"toolchain"/n,C[k])
 return build
def verify_public_source(C,S):
 sr=json.loads(read(S/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_SOURCE67_PARENT64_INVERSE"
 sp=json.loads(read(sr["source"]["path"],sr["source"]));assert sp["functions"]==4195 and sp["unit_count"]==49 and sp["external_calls_after"]==21866 and sp["complete64_parent_inverse"]and sp["complete14_client_inverse"]and sp["all_existing_ABIs_preserved"]and sp["all14limits_unchanged"]
 assert{n:norm(e)for n,e in sp["after"].items()}==C["after_source67"]and{n:norm(e)for n,e in sp["client_after"].items()}==C["after_client14"]
 for rel,e in C["before_source64"].items():assert read(S/"parent18c/candidate"/rel,e)==read(S/"reverse-parent64"/rel,e)
 for rel,e in C["before_client14"].items():assert read(S/"parent18c/client14"/rel,e)==read(S/"reverse-client-parent14"/rel,e)
 parent=json.loads(read(sr["parent_report"]["path"],sr["parent_report"]));assert parent["status"]=="PASS_PUBLIC_SOURCE64_THREE_PARENT_INVERSES"
 psp=json.loads(read(parent["source"]["path"],parent["source"]));assert psp["complete_source64_and_client14_inverses"]and psp["complete_normalization62_and_highrank62_inverses"]and psp["parent4148_complete_inverse_checked_by_published_parent_entry"]and psp["all_owners_ABIs_and14limits_unchanged"]
 for evidence in(sr["inputs"],parent["inputs"]):
  for path,e in json.loads(read(evidence["path"],evidence)).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 return sr

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source","client14","compiler","linker","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute();compiler=pathlib.Path(a.compiler).absolute();linker=pathlib.Path(a.linker).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,source,client));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.f64-normalization.public-cold.r46.v1",status="RUNNING",objects_reused=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,native_python=sys.executable)))
try:
 verify_source(C,source,client);read(compiler,C["compiler"]);read(linker,C["linker"]);D=O/"native";assert not D.exists()
 argv=[sys.executable,"-I","-B","-S",str(source/"tools/current_runtime/build.py"),"--manifest",str(source/"tools/current_runtime/source/manifest.json"),"--source-root",str(source/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(D)]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200);process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"builder.stdout",p.stdout),stderr=put(O/"builder.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"BUILDER_PROCESS.json",enc(process));assert p.returncode==0
 build=verify_native(C,D/"heptatorch",source,client);stable()
 result.update(status="PASS_PUBLIC_COLD50_ALL53_IDENTICAL",source=str(source),client14=str(client),native=dict(path=str(D/"heptatorch"),**C["image"]),build=dict(path=str(D/"build.json"),**pin(read(D/"build.json"))),builder_process=process,compiler_processes_started=49,linker_processes_started=1,all50_exit_zero_and_full_streams=True,all53_whole_products_exact=True,all14_limits_unchanged=True,source_counts=dict(functions=4195,units=49,external_calls=21866),all_bound_input_bytes_and9_unchanged=True,inputs=watch)
except BaseException as e:result.update(status="FAIL_PUBLIC_COLD_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
