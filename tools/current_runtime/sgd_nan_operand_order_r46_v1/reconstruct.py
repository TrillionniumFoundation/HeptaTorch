#!/usr/bin/env python3
"""Reconstruct and qualify the scoped SGD NaN operand-order successor."""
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

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("base-source","base-client14","codec-package","sgd-package","parent-package","wire3-package","training-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));X=json.loads(read(P/"TRANSFORMS.json"));K=pathlib.Path(a.codec_package).absolute();G=pathlib.Path(a.sgd_package).absolute();D=pathlib.Path(a.parent_package).absolute();W=pathlib.Path(a.wire3_package).absolute();T=pathlib.Path(a.training_package).absolute();B0=pathlib.Path(a.base_source).absolute();J0=pathlib.Path(a.base_client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,K,G,D,W,T,B0,J0))
for root,name in((K,"codec"),(G,"sgdv2"),(D,"da844"),(W,"wire3"),(T,"training")):
 d=C["dependencies"][name];dependency(root,d["index"],d["inputs"])
KC=json.loads(read(K/"CONTRACT.json",C["parent_codec_contract"]));GC=json.loads(read(G/"CONTRACT.json",C["parent_sgd_contract"]));assert GC["after_source60"]==C["before_source60"]and KC["client_after"]==C["before_client14"]==C["after_client14"]and GC["limits"]==KC["limits"]==C["limits"]
O.mkdir(parents=True,mode=0o700)
argv=[sys.executable,"-I","-B","-S",str(K/"reconstruct.py"),"--base-source",str(B0),"--base-client14",str(J0),"--sgd-package",str(G),"--parent-package",str(D),"--wire3-package",str(W),"--training-package",str(T),"--output",str(O/"codec"),"--inputs-sha256",C["dependencies"]["codec"]["inputs"]["sha256"]]
p=subprocess.run(argv,capture_output=True,timeout=720);put(O/"parent.stdout",p.stdout);put(O/"parent.stderr",p.stderr);put(O/"PARENT_PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)));assert p.returncode==0
pr=json.loads(read(O/"codec/REPORT.json"));assert pr["status"]=="PASS_PUBLIC_CODEC_PACK_WHOLE14_INVERSE_SOURCE60_UNCHANGED"and pr["whole_composed_inverse_to4065"]and pr["whole14_physical_inverse"]and pr["all60_HIA_source_files_unchanged"]
B=O/"codec/candidate";J=O/"codec/client14";assert members(B)==sorted(C["before_source60"])and members(J)==sorted(C["before_client14"])
before={n:read(B/n,e)for n,e in C["before_source60"].items()};cb={n:read(J/n,e)for n,e in C["before_client14"].items()}
builder=types.ModuleType("fixed_nan_order_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__);assert builder.LIMITS==C["limits"]
sr="tools/current_runtime/source/";patches={n:(read(P/e["before"]["file"],e["before"]),read(P/e["after"]["file"],e["after"]))for n,e in X["native_functions"].items()};assert set(patches)=={"r43_sgd_fill_v2","r43_sgd_add_tensor_v2"}
after=dict(before);locations={fn:[]for fn in patches}
for n,b in before.items():
 if not n.endswith(".hepta"):continue
 bp=builder.parse_source(b,unit=n!=sr+"runtime.hepta");a2=b
 for fn,(old,new)in patches.items():
  if fn in bp["definitions"]:assert bp["definitions"][fn]==old and a2.count(old)==1;a2=a2.replace(old,new,1);locations[fn].append(n)
 inverse=a2
 for fn,(old,new)in reversed(list(patches.items())):
  if fn in bp["definitions"]:assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse==b
 np=builder.parse_source(a2,unit=n!=sr+"runtime.hepta");assert list(np["definitions"])==list(bp["definitions"])and np["signatures"]==bp["signatures"]and np["imports"]==bp["imports"]and np["exports"]==bp["exports"]and np["calls"]==bp["calls"]
 for fn,old in bp["definitions"].items():assert np["definitions"][fn]==(patches[fn][1]if fn in patches else old)
 after[n]=a2
for fn,loc in locations.items():assert sorted(loc)==[sr+"runtime.hepta",sr+"units/scan3920v1_24.hepta"]
after[sr+"manifest.json"]=read(P/"manifest.after.json",C["after_source60"][sr+"manifest.json"]);bm=json.loads(before[sr+"manifest.json"]);nm=json.loads(after[sr+"manifest.json"]);inverse=copy.deepcopy(nm);inverse["name"]=bm["name"];inverse["runtime"]=bm["runtime"]
assert len(inverse["units"])==len(bm["units"])==42
for x,y in zip(inverse["units"],bm["units"]):x["sha256"]=y["sha256"]
assert inverse==bm and{n:pin(b)for n,b in after.items()}==C["after_source60"]
records={}
for family,old,new,dest,reverse,root in(("source60",before,after,O/"candidate",O/"reverse-source60",B),("client14",cb,cb,O/"client14",O/"reverse-client14",J)):
 records[family]={}
 for n,b in old.items():
  mode=stat.S_IMODE((root/n).lstat().st_mode);put(dest/n,new[n],mode);put(reverse/n,b,mode);assert read(reverse/n)==b;records[family][n]=dict(before=pin(b),after=pin(new[n]),reverse=pin(read(reverse/n)))
 assert members(dest)==members(reverse)==sorted(old)
_,units,summary=builder.check_sources(nm,O/"candidate"/sr,read);external=sum(sum(t.decode()in p["imports"]for t in builder.CALL.findall(raw))for _,raw,p in units)
assert summary["functions"]==4068 and len(units)==42 and external==20608
assert sorted(n for n in before if before[n]!=after[n])==C["changed_source_files"]
stable();report=dict(schema="heptatorch.sgd-nan-operand-order.public-source.v1",status="PASS_PUBLIC_SGD_NAN2_COMPLETE60_14_INVERSE",source=str(O/"candidate"),client14=str(O/"client14"),functions=4068,units=42,external_calls=20608,changed_functions=sorted(patches),all_ABIs_imports_exports_owners_positions_unchanged=True,all_other4066_function_bodies_unchanged=True,all_call_sets_unchanged=True,all14_limits_unchanged=True,client14_all_bytes_unchanged=True,all60_plus14_physical_inverse=True,whole_composed_inverse_to4065=True,cpu_scope=C["cpu_scope"],records=records,parent_report=dict(path=str(O/"codec/REPORT.json"),**pin(read(O/"codec/REPORT.json"))),all_bound_input_bytes_and9_unchanged=True,native_compiler_processes_started=0)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
