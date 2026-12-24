#!/usr/bin/env python3
"""Restore every published parent archive and apply an exact reversible Complex AD delta."""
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

import re,time,traceback
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("repository","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));repo=pathlib.Path(a.repository).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,repo))
O.mkdir(parents=True,mode=0o700);result=dict(schema="heptatorch.complex-dense-scalar-ad.public-source.r46.v1",status="RUNNING",native_executed=False,full_complex_ad_complete=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
try:
 dep=C["parent"]
 for name,e in dep["entry_files"].items():read(repo/name,e)
 archives=json.loads(read(repo/dep["archives_path"],dep["archives"]))
 for name,row in archives["archives"].items():
  for part in row["parts"]:read(repo/part["path"],part["encoded"])
  for part in row["index_files"]:read(repo/part["path"],part["pin"])
 argv=[sys.executable,"-I","-B","-S",str(repo/dep["materialize_path"]),"--repository",str(repo),"--output",str(O/"parent")]
 start=time.monotonic();proc=subprocess.run(argv,capture_output=True,timeout=900)
 materialization=dict(argv=argv,exit_code=proc.returncode,seconds=time.monotonic()-start,stdout=put(O/"parent.stdout",proc.stdout),stderr=put(O/"parent.stderr",proc.stderr),stdout_EOF=True,stderr_EOF=True)
 put(O/"PARENT_PROCESS.json",enc(materialization));assert proc.returncode==0
 lines=[json.loads(x)for x in proc.stdout.splitlines()if x]
 assert len(lines)==len(archives["archives"])and{r["archive"]for r in lines}==set(archives["archives"])and all(r["status"]=="PASS_COMPLETE_BYTES_AND_MODES"and r["files"]==archives["archives"][r["archive"]]["files"]for r in lines)
 T=O/"parent/source/native-layer";parentraw=read(T/"SOURCE_PROOF.json",C["parent_source_proof"]);parent=json.loads(parentraw)
 B=T/"candidate";CL=T/"client14"
 assert parent["functions"]==4148 and parent["unit_count"]==44 and parent["external_calls_after"]==21190 and parent["limits"]==C["limits"]
 assert members(B)==sorted(C["before_source62"])and members(CL)==sorted(C["before_client14"])
 before={n:read(B/n,e)for n,e in C["before_source62"].items()};mods0={n:read(CL/n,e)for n,e in C["before_client14"].items()};assert len(before)==62 and len(mods0)==14
 bp=B/"tools/current_runtime/build.py";bm=types.ModuleType("builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
 m0=json.loads(before["tools/current_runtime/source/manifest.json"]);rt0,rows0,sm0=bm.check_sources(m0,B/"tools/current_runtime/source",read)
 old=bm.parse_source(rt0)["definitions"];assert len(old)==4148
 ownership={n:e["name"]for e,b,p in rows0 if e["name"]not in bm.SUPPORT for n in p["definitions"]}
 sp=json.loads(read(P/"transform/SOURCE_PROOF.json",C["source_proof"]));pr=json.loads(read(P/"transform/PROJECTION.json",C["projection"]));patches={};new={}
 for n,row in sp["changed_functions"].items():
  bef=read(P/"transform/functions"/(n+".before.hepta"),row["before"]);aft=read(P/"transform/functions"/(n+".after.hepta"),row["after"]);assert old[n]==bef and ownership[n]==row["owner"]
  assert bm.signature(bm.HEADER.match(bef))==bm.signature(bm.HEADER.match(aft));patches[n]=aft
 for n in pr["new_functions"]:
  row=sp["new_functions"][n];assert n not in old;new[n]=read(P/"transform/functions"/(n+".new.hepta"),row["body"]);assert pr["new_unit_ownership"][n]==row["owner"]
 assert len(patches)==10 and len(new)==23 and set(pr["changed_functions"])==set(patches)

 rt=rt0
 for n in pr["changed_functions"]:assert rt.count(old[n])==1;rt=rt.replace(old[n],patches[n],1)
 rt+=b"".join(new.values());after=dict(before);after["tools/current_runtime/source/runtime.hepta"]=rt
 for e,b,p in rows0:
  u=e["name"];rel="tools/current_runtime/source/"+e["path"]
  if u not in sp["unit_derivations"]:assert not(set(p["definitions"])&set(patches));continue
  d=sp["unit_derivations"][u];pre0=read(P/"transform/unit-prefixes"/(u+".before"),d["prefix_before"]);pre1=read(P/"transform/unit-prefixes"/(u+".after"),d["prefix_after"])
  assert b==pre0+b"".join(p["definitions"].values())and list(p["definitions"])==d["definition_order"]
  after[rel]=pre1+b"".join(patches.get(n,x)for n,x in p["definitions"].items());assert pin(after[rel])==d["after"]
 for u in("complex_ad_low_r46_v1","complex_ad_high_r46_v1"):
  b=read(P/"transform/new-units"/(u+".hepta"));p=bm.parse_source(b,unit=True);assert list(p["definitions"])==pr["units"][u]["definition_order"]
  assert p["definitions"]=={n:x for n,x in new.items()if sp["new_unit_ownership"][n]==u};after["tools/current_runtime/source/units/"+u+".hepta"]=b
 after["tools/current_runtime/source/manifest.json"]=read(P/"transform/manifest.after.json",C["after_source64"]["tools/current_runtime/source/manifest.json"])
 assert set(after)==set(C["after_source64"])and len(after)==64;cand=O/"candidate"
 for n,b in after.items():assert pin(b)==C["after_source64"][n];put(cand/n,b,(B/n).stat().st_mode&0o777 if n in before else 0o600)
 m=json.loads(after["tools/current_runtime/source/manifest.json"]);rt1,rows,sm=bm.check_sources(m,cand/"tools/current_runtime/source",read);assert rt1==rt and sm==sp["summary"]and bm.LIMITS==C["limits"]and len(bm.LIMITS)==14
 owners={n:e["name"]for e,b,p in rows if e["name"]not in bm.SUPPORT for n in p["definitions"]};assert all(owners[n]==u for n,u in ownership.items())and{n:owners[n]for n in new}==sp["new_unit_ownership"]
 actual=bm.parse_source(rt)["definitions"];assert set(actual)==set(old)|set(new)
 for n,b in old.items():assert actual[n]==patches.get(n,b)
 external=sum(1 for e,b,p in rows for x in p["definitions"].values()for call in bm.CALL.findall(x)if call.decode()in p["imports"]);assert external==21562
 rev=rt
 for n,b in new.items():assert rev.count(b)==1;rev=rev.replace(b,b"",1)
 for n,b in patches.items():assert rev.count(b)==1;rev=rev.replace(b,old[n],1)
 assert rev==rt0
 reverse=dict(after);reverse["tools/current_runtime/source/runtime.hepta"]=rev;reverse["tools/current_runtime/source/manifest.json"]=before["tools/current_runtime/source/manifest.json"]
 for e,b,p in rows0:
  u=e["name"];rel="tools/current_runtime/source/"+e["path"]
  if u not in sp["unit_derivations"]:continue
  pd=bm.parse_source(after[rel],unit=True);defs=dict(pd["definitions"])
  for n in patches:
   if n in defs:assert defs[n]==patches[n];defs[n]=old[n]
  assert set(defs)==set(p["definitions"]);restored=read(P/"transform/unit-prefixes"/(u+".before"))+b"".join(defs[n]for n in p["definitions"]);assert restored==b;reverse[rel]=restored
 for u in("complex_ad_low_r46_v1","complex_ad_high_r46_v1"):reverse.pop("tools/current_runtime/source/units/"+u+".hepta")
 assert reverse==before
 for n,b in reverse.items():put(O/"reverse-source62"/n,b,(B/n).stat().st_mode&0o777);read(O/"reverse-source62"/n,C["before_source62"][n])
 mods1=dict(mods0);d=sp["client_delta"];rel=d["module"];mb=read(P/"transform/client/_binary.before.py",d["before"]);ma=read(P/"transform/client/_binary.after.py",d["after"])
 nodes=[n for n in ast.walk(ast.parse(mods0[rel]))if isinstance(n,ast.FunctionDef)and n.name=="_binary"];assert len(nodes)==1 and ast.get_source_segment(mods0[rel].decode(),nodes[0]).encode()==mb and mods0[rel].count(mb)==1
 mods1[rel]=mods0[rel].replace(mb,ma,1);assert mods1[rel].count(ma)==1 and mods1[rel].replace(ma,mb,1)==mods0[rel]
 for n,b in mods1.items():assert pin(b)=={k:C["after_client14"][n][k]for k in("bytes","sha256")};compile(b,n,"exec");put(O/"client14"/n,b,(CL/n).stat().st_mode&0o777)
 invmods=dict(mods1);invmods[rel]=invmods[rel].replace(ma,mb,1);assert invmods==mods0
 for n,b in invmods.items():put(O/"reverse-client14"/n,b,(CL/n).stat().st_mode&0o777);read(O/"reverse-client14"/n,C["before_client14"][n])

 oldroot=pathlib.Path(sp["candidate"]).parent
 def relocate(x):
  if isinstance(x,list):return[relocate(v)for v in x]
  if isinstance(x,dict):return{k:relocate(v)for k,v in x.items()}
  if isinstance(x,str)and x.startswith(str(oldroot)+"/"):
   rel=x[len(str(oldroot))+1:]
   return str((O if rel.startswith(("candidate/","client14/","reverse-"))or rel=="CLIENT14_PROOF.json"else P/"transform")/rel)
  return x
 pp=copy.deepcopy(parent);pp["candidate"]=str(B);pp["client14"]=str(CL);pp["public_frozen_parent_source"]=dict(path=str(T/"SOURCE_PROOF.json"),**pin(parentraw))
 for n,e in pp["client_after"].items():e["path"]=str(CL/n)
 parentpin=put(O/"PARENT_BINDING.json",enc(pp))
 cp=json.loads(read(P/"transform/CLIENT14_PROOF.json",C["client_proof"]));cp=relocate(cp);cppin=put(O/"CLIENT14_PROOF.json",enc(cp))
 out=relocate(sp);out["candidate"]=str(cand);out["client14"]=str(O/"client14");out["parent_source"]=parentpin;out["client14_proof"]=cppin;out["frozen_source_proof"]=dict(path=str(P/"transform/SOURCE_PROOF.json"),**C["source_proof"]);out["public_dependency"]=dep
 sppin=put(O/"SOURCE_PROOF.json",enc(out));stable()
 result.update(status="PASS_PUBLIC_SOURCE64_CLIENT14_INVERSE",source=sppin,candidate=str(cand),client14=str(O/"client14"),functions=4171,units=46,external_calls=external,whole62_inverse_rechecked=True,whole14_inverse_rechecked=True,complete4148_parent_functions_rechecked=True,all_old_owners_and_ABIs_preserved=True,all14limits_unchanged=True,root_complex_sum_complete_body_unchanged=True,all_parent_archives_materialized=lines,parent_process=materialization,all_bound_input_bytes_and9_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
