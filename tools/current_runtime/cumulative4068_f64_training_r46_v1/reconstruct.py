#!/usr/bin/env python3
"""Reconstruct the exact ten-function successor of the fixed cumulative4068 graph."""
import argparse,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types
P=pathlib.Path(__file__).absolute().parent
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("base-source","base-client14","parent-package","patch-package","output"):ap.add_argument("--"+n,required=True)
ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))
for n,e in I["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
C=json.loads(read(P/"CONTRACT.json"));B0=pathlib.Path(a.base_source).absolute();J0=pathlib.Path(a.base_client14).absolute();G=pathlib.Path(a.parent_package).absolute();Q=pathlib.Path(a.patch_package).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,B0,J0,G,Q))
def dependency(root,index,expected):
 d=json.loads(read(root/index,expected));assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
dependency(G,"INPUTS.json",C["parent4068_inputs"]);dependency(Q,"PACKAGE_INPUTS.json",C["patch_parent_inputs"])
assert members(B0)==sorted(C["base4065_source60"])and members(J0)==sorted(C["base4065_client14"])
base4065={n:read(B0/n,e)for n,e in C["base4065_source60"].items()};client4065={n:read(J0/n,e)for n,e in C["base4065_client14"].items()}
O.mkdir(parents=True,mode=0o700)
argv=[sys.executable,"-I","-B","-S",str(G/"reconstruct.py"),"--base-source",str(B0),"--base-client14",str(J0),"--output",str(O/"parent4068"),"--inputs-sha256",C["parent4068_inputs"]["sha256"]]
p=subprocess.run(argv,capture_output=True,timeout=180);put(O/"parent.stdout",p.stdout);put(O/"parent.stderr",p.stderr);put(O/"PARENT_PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)));assert p.returncode==0
parent_report=json.loads(read(O/"parent4068/REPORT.json"));assert parent_report["status"]=="PASS_COMPLETE_SOURCE60_CLIENT14_FORWARD_AND_PHYSICAL_INVERSE"and parent_report["functions"]==4068 and parent_report["units"]==42 and parent_report["external_calls"]==20613
for root,expected,raw in((O/"parent4068/reverse-source60",C["base4065_source60"],base4065),(O/"parent4068/reverse-client14",C["base4065_client14"],client4065)):
 assert members(root)==sorted(expected)
 for n,e in expected.items():assert read(root/n,e)==raw[n]
B=O/"parent4068/candidate";J=O/"parent4068/client14";assert members(B)==sorted(C["before_source60"])and members(J)==sorted(C["client14"])
before={n:read(B/n,e)for n,e in C["before_source60"].items()};client={n:read(J/n,e)for n,e in C["client14"].items()}
builder=types.ModuleType("exact_cumulative4068_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__);assert builder.LIMITS==C["limits"]
sr="tools/current_runtime/source/";bm=json.loads(before[sr+"manifest.json"]);br,bu,bs=builder.check_sources(bm,B/sr,read);bp=builder.parse_source(br);assert bs["functions"]==4068 and len(bu)==42
patches={n:(read(Q/e["before"]["file"],e["before"]),read(Q/e["after"]["file"],e["after"]))for n,e in C["patches"].items()};assert len(patches)==10
for n,(b,r)in patches.items():assert bp["definitions"][n]==b and builder.signature(builder.HEADER.match(b))==builder.signature(builder.HEADER.match(r))
after=dict(before);changed=[]
for n,b in before.items():
 if n.endswith(".hepta"):
  parsed=builder.parse_source(b,unit=n!=sr+"runtime.hepta");out=b
  for fn,(old,new)in patches.items():
   if fn in parsed["definitions"]:assert out.count(old)==1;out=out.replace(old,new,1)
  inverse=out
  for fn,(old,new)in reversed(list(patches.items())):
   if fn in parsed["definitions"]:assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
  assert inverse==b
  np=builder.parse_source(out,unit=n!=sr+"runtime.hepta");assert list(np["definitions"])==list(parsed["definitions"])and np["signatures"]==parsed["signatures"]and np["imports"]==parsed["imports"]and np["exports"]==parsed["exports"]
  for fn in parsed["definitions"]:assert np["definitions"][fn]==(patches[fn][1]if fn in patches else parsed["definitions"][fn])
  after[n]=out
after[sr+"manifest.json"]=read(P/"manifest.after.json",C["after_source60"][sr+"manifest.json"]);nm=json.loads(after[sr+"manifest.json"]);inverse=copy.deepcopy(nm);assert set(nm)==set(bm)and len(nm["units"])==len(bm["units"])==42
inverse["name"]=bm["name"];inverse["runtime"]=bm["runtime"]
for x,y in zip(inverse["units"],bm["units"]):assert set(x)==set(y);x["sha256"]=y["sha256"]
assert inverse==bm
assert {n:pin(b)for n,b in after.items()}==C["after_source60"]and{n:pin(b)for n,b in client.items()}==C["client14"]
changed=sorted(n for n in before if before[n]!=after[n]);assert changed==sorted(C["changed_source_files"])and len(changed)==5
records={"source60":{},"client14":{}}
for family,old,new,dest,reverse,root in(("source60",before,after,O/"candidate",O/"reverse-source60",B),("client14",client,client,O/"client14",O/"reverse-client14",J)):
 for n,b in old.items():
  mode=stat.S_IMODE((root/n).lstat().st_mode);np=put(dest/n,new[n],mode);rp=put(reverse/n,b,mode);assert read(reverse/n)==b
  records[family][n]=dict(before=pin(b),after=pin(new[n]),reverse=pin(read(reverse/n)))
 assert members(dest)==members(reverse)==sorted(old)
ar,au,summary=builder.check_sources(nm,O/"candidate"/sr,read);external=sum(sum(t.decode()in p["imports"]for t in builder.CALL.findall(raw))for _,raw,p in au);assert summary["functions"]==4068 and len(au)==42 and external==20608
for path,row in list(watch.items()):read(path);assert watch[path]==row
report=dict(schema="heptatorch.cumulative4068.f64-training.portable-reconstruction.v1",status="PASS_COMPLETE60_PLUS14_AND_TEN_WHOLE_FUNCTION_INVERSE",functions=4068,units=42,external_calls=20608,all14_limits_unchanged=True,all_ABIs_owners_imports_exports_positions_unchanged=True,all_other4058_function_bodies_unchanged=True,client14_byte_identical=True,changed_functions=sorted(patches),changed_source_files=changed,records=records,candidate=str(O/"candidate"),client14=str(O/"client14"),all_bound_input_bytes_and9_unchanged=True,native_executed=False,published_parent_and_patch_packages_reused=True,whole_composed_inverse_to4065=True,parent_reconstruction_report=dict(path=str(O/"parent4068/REPORT.json"),**pin(read(O/"parent4068/REPORT.json"))))
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
