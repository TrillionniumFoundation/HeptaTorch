#!/usr/bin/env python3
"""Reconstruct the pinned 4065 to 4073 partial-backward layer and full inverse."""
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
for n in("base-source","base-client14","training-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));X=json.loads(read(P/"TRANSFORMS.json"));B=pathlib.Path(a.base_source).absolute();J=pathlib.Path(a.base_client14).absolute();T=pathlib.Path(a.training_package).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,B,J,T))
dep=C["dependencies"]["training"];dependency(T,dep["index"],dep["inputs"]);parent=json.loads(read(T/"SOURCE_ORIGIN.json",dep["origin"]))
assert parent["final_source60"]==C["before_source60"]
for root,expected in((B,C["before_source60"]),(J,C["before_client14"])):
 assert members(root)==sorted(expected)
 for n,e in expected.items():read(root/n,e)
before={n:read(B/n,e)for n,e in C["before_source60"].items()};cb={n:read(J/n,e)for n,e in C["before_client14"].items()}
builder=types.ModuleType("exact_partial_source_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__);assert builder.LIMITS==C["limits"]
sr="tools/current_runtime/source/";rp=sr+"runtime.hepta";old=builder.parse_source(before[rp],unit=False)["definitions"];new=dict(old);runtime=before[rp]
assert len(old)==4065 and len(X["existing_functions"])==len(X["added_functions"])==8
for n,e in X["existing_functions"].items():
 b=read(P/e["before"]["file"],e["before"]);v=read(P/e["after"]["file"],e["after"]);assert old[n]==b and runtime.count(b)==1;runtime=runtime.replace(b,v,1);new[n]=v
for n in X["new_order"]:
 e=X["added_functions"][n];v=read(P/e["file"],e);assert n not in new;new[n]=v;runtime+=v
assert pin(runtime)==C["after_source60"][rp]and builder.parse_source(runtime,unit=False)["definitions"]==new
inverse=runtime
for n in X["new_order"]:assert inverse.count(new[n])==1;inverse=inverse.replace(new[n],b"",1)
for n in X["existing_functions"]:assert inverse.count(new[n])==1;inverse=inverse.replace(new[n],old[n],1)
assert inverse==before[rp]
for n in old:assert builder.HEADER.match(old[n]).groups()==builder.HEADER.match(new[n]).groups()
for n in C["ordinary57_and_F32_functions_preserved"]:assert old[n]==new[n]
after=dict(before);after[rp]=runtime
for rel,e in X["units"].items():
 bp=builder.parse_source(before[rel],unit=True);assert list(bp["definitions"])==e["before_order"]
 pre=read(P/e["before_prefix"]["file"],e["before_prefix"]);post=read(P/e["after_prefix"]["file"],e["after_prefix"])
 assert pre+b"".join(old[n]for n in e["before_order"])==before[rel]
 after[rel]=post+b"".join(new[n]for n in e["after_order"]);assert pin(after[rel])==C["after_source60"][rel]
 assert[n for n in e["after_order"]if n in old]==e["before_order"]
 rev=pre+b"".join(old[n]for n in e["before_order"]);assert rev==before[rel]
after[sr+"manifest.json"]=read(P/"manifest.after.json",C["after_source60"][sr+"manifest.json"])
bm=json.loads(before[sr+"manifest.json"]);nm=json.loads(after[sr+"manifest.json"]);im=copy.deepcopy(nm);im["name"]=bm["name"];im["runtime"]=bm["runtime"];assert len(im["units"])==len(bm["units"])==42
for x,y in zip(im["units"],bm["units"]):assert x["name"]==y["name"]and x["path"]==y["path"];x["sha256"]=y["sha256"]
assert im==bm and{n:pin(b)for n,b in after.items()}==C["after_source60"]
module=X["client_module"];ob=read(P/X["client_before"]["file"],X["client_before"]);ab=read(P/X["client_after"]["file"],X["client_after"]);assert cb[module]==ob;ca=dict(cb);ca[module]=ab
assert{n:pin(b)for n,b in ca.items()}==C["after_client14"]
for rel,b in ca.items():compile(b,rel,"exec")
assert[n for n in cb if cb[n]!=ca[n]]==[module]
O.mkdir(parents=True,mode=0o700);records={}
for family,bef,aft,dest,rev,root in(("source60",before,after,O/"candidate",O/"reverse-source60",B),("client14",cb,ca,O/"client14",O/"reverse-client14",J)):
 records[family]={}
 for n,b in bef.items():
  mode=stat.S_IMODE((root/n).lstat().st_mode);put(dest/n,aft[n],mode);put(rev/n,b,mode);assert read(rev/n)==b;records[family][n]=dict(before=pin(b),after=pin(aft[n]),reverse=pin(read(rev/n)))
 assert members(dest)==members(rev)==sorted(bef)
ar,au,summary=builder.check_sources(nm,O/"candidate"/sr,read);external=sum(sum(t.decode()in p["imports"]for t in builder.CALL.findall(raw))for _,raw,p in au);assert summary["functions"]==4073 and len(au)==42 and external==20650
owners={n:e["name"]for e,raw,p in au for n in p["definitions"]}
assert all(owners[n]==owner for n,owner in C["ownership"].items())
assert sorted(n for n in before if before[n]!=after[n])==C["changed_source_files"]
stable();report=dict(schema="heptatorch.f64-partial4073.portable-source.v1",status="PASS_PUBLIC_PARTIAL8_PLUS8_FULL60_14_INVERSE",functions=4073,units=42,external_calls=20650,source=str(O/"candidate"),client14=str(O/"client14"),source60=C["after_source60"],client14_pins=C["after_client14"],changed_functions=sorted(X["existing_functions"]),new_functions=X["new_order"],all_old_ABIs_and_owner_positions_preserved=True,all_other4057_native_bodies_unchanged=True,all_other13_frontend_modules_unchanged=True,all14_limits_unchanged=True,all60_plus14_physical_inverse=True,records=records,all_bound_input_bytes_and9_unchanged=True,native_compilers_started=0,wire3_or_union_qualification_claimed=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
