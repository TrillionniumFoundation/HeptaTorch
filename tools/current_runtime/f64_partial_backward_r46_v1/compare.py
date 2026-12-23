#!/usr/bin/env python3
"""Run an unchanged packaged original CLI population with an actual Torch interpreter."""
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


import time
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","torch-python","torch-source","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
ap.add_argument("--family",required=True,choices=("graph16","training","composition","branch20","messages42","copy8"));a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));native=pathlib.Path(a.native).absolute();source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=x and O not in x.parents and x not in O.parents for x in(P,source,client,native.parent));O.mkdir(parents=True,mode=0o700)
for n in ast.parse(read(P/"build.py")).body:
 if isinstance(n,ast.FunctionDef)and n.name in("verify_source","verify_native"):exec(compile(ast.Module(body=[n],type_ignores=[]),str(P/"build.py"),"exec"))
verify_native(C,native,source,client);s=C["tests"][a.family];D=P/"tests"/a.family
for n,e in s["files"].items():read(D/n,e)
argv=[sys.executable,"-I","-B","-S",str(D/"run.py"),"--native",str(native),"--client14",str(client),"--torch-python",a.torch_python,"--torch-source",a.torch_source,"--output",str(O/"actual"),"--inputs-sha256",s["inputs"]["sha256"]]
start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=900);process=dict(argv=argv,exit_code=p.returncode,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start);put(O/"PROCESS.json",enc(process))
rp=O/"actual/REPORT.json";r=json.loads(read(rp))if rp.exists()else{};passed=p.returncode==0 and r.get("status")==s["status"]and r.get("cases")==r.get("passed")==s["cases"]and r.get("native")==C["image"]and r.get("fresh_native_wire_replays")==s["replays"]and r.get("all_bound_bytes_and9_unchanged")is True
stable();report=dict(status="PASS_UNCHANGED_ORIGINAL_POPULATION"if passed else"FAIL_PRESERVED",family=a.family,process=process,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,all_original_run_worker_plan_expected_bytes_preserved=True,all_bound_bytes_and9_unchanged=True,full_pytorch_rewrite_complete=False)
out=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=out)),flush=True);raise SystemExit(0 if passed else 1)
