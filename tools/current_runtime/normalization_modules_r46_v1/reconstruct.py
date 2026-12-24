#!/usr/bin/env python3
"""Restore the complete 4148 public parent, then apply three exact whole-function stages and client AST transforms."""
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
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,repo));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.normalization-modules.public-source.r46.v1",status="RUNNING",native_executed=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
def norm(e):return{k:e[k]for k in("bytes","sha256")}
try:
 dep=C["parent"]
 for name,e in dep["entry_files"].items():read(repo/name,e)
 archives=json.loads(read(repo/dep["archives_path"],dep["archives"]))
 for name,row in archives["archives"].items():
  for part in row["parts"]:read(repo/part["path"],part["encoded"])
  for part in row["index_files"]:read(repo/part["path"],part["pin"])
 argv=[sys.executable,"-I","-B","-S",str(repo/dep["materialize_path"]),"--repository",str(repo),"--output",str(O/"parent")]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=900);process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"parent.stdout",p.stdout),stderr=put(O/"parent.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"PARENT_PROCESS.json",enc(process));assert p.returncode==0
 lines=[json.loads(x)for x in p.stdout.splitlines()if x];assert len(lines)==len(archives["archives"])and{r["archive"]for r in lines}==set(archives["archives"])and all(r["status"]=="PASS_COMPLETE_BYTES_AND_MODES"and r["files"]==archives["archives"][r["archive"]]["files"]for r in lines)
 T=O/"parent/source/native-layer";read(T/"SOURCE_PROOF.json",C["parent_source_proof"]);B=T/"candidate";CL=T/"client14"
 assert members(B)==sorted(C["before_source62"])and members(CL)==sorted(C["before_client14"])
 before={n:read(B/n,e)for n,e in C["before_source62"].items()};mods0={n:read(CL/n,e)for n,e in C["before_client14"].items()}
 assert len(before)==62 and len(mods0)==14
 bp=B/"tools/current_runtime/build.py";bm=types.ModuleType("builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
 current=dict(before);current_path=B;stages=[];allchanges={};rtkey="tools/current_runtime/source/runtime.hepta";mkey="tools/current_runtime/source/manifest.json"
 rt0,base_rows,base_summary=bm.check_sources(json.loads(before[mkey]),B/"tools/current_runtime/source",read);base_defs=bm.parse_source(rt0)["definitions"];assert len(base_defs)==4148
 base_owners={n:e["name"]for e,b,p in base_rows if e["name"]not in bm.SUPPORT for n in p["definitions"]}
 for stage in C["stages"]:
  name=stage["name"];sp=json.loads(read(P/"transform"/name/"SOURCE_PROOF.json",stage["proof"]))
  assert set(current)==set(sp["before"])and all(pin(b)==norm(sp["before"][n])for n,b in current.items())
  assert all(pin(mods0[n])==norm(e)for n,e in sp["client_before"].items())and all(pin(mods0[n])==norm(e)for n,e in sp["client_after"].items())
  runtime,rows,summary=bm.check_sources(json.loads(current[mkey]),current_path/"tools/current_runtime/source",read);old=bm.parse_source(runtime)["definitions"];patches={}
  for n,row in sp["changed_functions"].items():
   bef=read(P/"transform"/name/"functions/before"/(n+".hepta"),row["before"]);aft=read(P/"transform"/name/"functions/after"/(n+".hepta"),row["after"])
   assert old[n]==bef and n not in allchanges and base_owners[n]==row["owner"];assert bm.signature(bm.HEADER.match(bef))==bm.signature(bm.HEADER.match(aft));patches[n]=aft;allchanges[n]=dict(stage=name,owner=row["owner"],before=norm(row["before"]),after=norm(row["after"]))
  after=dict(current);runtime_after=runtime
  for n,b in patches.items():assert runtime_after.count(old[n])==1;runtime_after=runtime_after.replace(old[n],b,1)
  after[rtkey]=runtime_after
  for e,b,pd in rows:
   unit=e["name"];rel="tools/current_runtime/source/"+e["path"]
   if unit not in sp["changed_units"]:assert not(set(pd["definitions"])&set(patches));continue
   pre0=read(P/"transform"/name/"unit-prefixes"/(unit+".before"));pre1=read(P/"transform"/name/"unit-prefixes"/(unit+".after"));assert pre0+b"".join(pd["definitions"].values())==b
   after[rel]=pre1+b"".join(patches.get(n,x)for n,x in pd["definitions"].items())
  after[mkey]=read(P/"transform"/name/"manifest.after.json",sp["after"][mkey])
  assert set(after)==set(sp["after"])and len(after)==62
  stagepath=O/"stages"/name/"candidate"
  for rel,b in after.items():assert pin(b)==norm(sp["after"][rel]);put(stagepath/rel,b,(B/rel).stat().st_mode&0o777)
  rt1,newrows,sm=bm.check_sources(json.loads(after[mkey]),stagepath/"tools/current_runtime/source",read)
  assert rt1==runtime_after and sm==sp["source_summary"]and bm.LIMITS==C["limits"]and len(bm.LIMITS)==14 and sm["functions"]==4148 and sm["units_planned"]==44
  owners={n:e["name"]for e,b,pd in newrows if e["name"]not in bm.SUPPORT for n in pd["definitions"]};assert owners==base_owners
  defs=bm.parse_source(rt1)["definitions"];assert set(defs)==set(old)and all(defs[n]==patches.get(n,b)for n,b in old.items())
  external=sum(1 for e,b,pd in newrows for body in pd["definitions"].values()for x in bm.CALL.findall(body)if x.decode()in pd["imports"]);assert external==sp["external_calls_after"]==stage["external_calls"]

  reverse=dict(after);rev=runtime_after
  for n,b in patches.items():assert rev.count(b)==1;rev=rev.replace(b,old[n],1)
  reverse[rtkey]=rev;reverse[mkey]=current[mkey]
  for e,b,pd in rows:
   unit=e["name"];rel="tools/current_runtime/source/"+e["path"]
   if unit not in sp["changed_units"]:continue
   nd=bm.parse_source(after[rel],unit=True)["definitions"];assert set(nd)==set(pd["definitions"])
   reverse[rel]=read(P/"transform"/name/"unit-prefixes"/(unit+".before"))+b"".join(old[n]if n in patches else nd[n]for n in pd["definitions"])
  assert reverse==current
  for rel,b in reverse.items():put(O/"reverse-stages"/name/"source62"/rel,b,(B/rel).stat().st_mode&0o777);read(O/"reverse-stages"/name/"source62"/rel,sp["before"][rel])
  for rel,b in mods0.items():put(O/"reverse-stages"/name/"client14"/rel,b,(CL/rel).stat().st_mode&0o777)
  stages.append(dict(name=name,private_source_proof=stage["proof"],source=dict(path=str(stagepath),files=62),changed_functions=list(patches),external_calls=external,whole62_inverse=True,whole14_inverse=True,whole_manifest_inverse=True,whole_runtime_inverse=True,all4148_owners_and_ABIs_preserved=True,all14limits_unchanged=True,source_summary=sm))
  current=after;current_path=stagepath
 assert len(allchanges)==8 and set(current)==set(C["after_source62"])and all(pin(b)==norm(C["after_source62"][n])for n,b in current.items())
 for rel,b in current.items():put(O/"candidate"/rel,b,(B/rel).stat().st_mode&0o777)
 rolled=dict(current)
 for stage in reversed(C["stages"]):
  name=stage["name"];sp=json.loads(read(P/"transform"/name/"SOURCE_PROOF.json"));assert all(pin(b)==norm(sp["after"][n])for n,b in rolled.items())
  rb=rolled[rtkey]
  replacements={}
  for n,row in sp["changed_functions"].items():
   aft=read(P/"transform"/name/"functions/after"/(n+".hepta"),row["after"]);bef=read(P/"transform"/name/"functions/before"/(n+".hepta"),row["before"]);assert rb.count(aft)==1;rb=rb.replace(aft,bef,1);replacements[n]=bef
  rolled[rtkey]=rb
  for unit in sp["changed_units"]:
   rel="tools/current_runtime/source/units/"+unit+".hepta";pd=bm.parse_source(rolled[rel],unit=True);rolled[rel]=read(P/"transform"/name/"unit-prefixes"/(unit+".before"))+b"".join(replacements.get(n,body)for n,body in pd["definitions"].items())
  rolled[mkey]=read(P/"transform"/name/"manifest.before.json",sp["before"][mkey]);assert all(pin(b)==norm(sp["before"][n])for n,b in rolled.items())
 assert rolled==before
 for rel,b in rolled.items():put(O/"reverse-source62"/rel,b,(B/rel).stat().st_mode&0o777);read(O/"reverse-source62"/rel,C["before_source62"][rel])
 final_defs=bm.parse_source(current[rtkey])["definitions"]
 for n,b in base_defs.items():assert pin(final_defs[n])==(allchanges[n]["after"]if n in allchanges else pin(b))
 cp=json.loads(read(P/"transform/client/SOURCE_PROOF.json",C["client_proof"]));assert{n:pin(b)for n,b in mods0.items()}==cp["before"]
 mods1=dict(mods0);fr="heptatorch/_functional.py";t=mods1[fr].decode()
 for n,b in cp["old_functions"].items():
  assert t.count(b)==1;t=t.replace(b,cp["new_functions"][n],1)
 mods1[fr]=t.encode();inverse=t
 for n,b in cp["new_functions"].items():assert inverse.count(b)==1;inverse=inverse.replace(b,cp["old_functions"][n],1)
 assert inverse.encode()==mods0[fr]
 nr="heptatorch/nn.py";mods1[nr]=mods0[nr]+cp["nn_appendix"].encode();assert mods1[nr][:-len(cp["nn_appendix"].encode())]==mods0[nr]
 tr="heptatorch/_tensor.py";insertions=json.loads(read(P/"transform/client/TENSOR_INSERTIONS.json",C["tensor_insertions"]));tb=mods0[tr]
 for d in sorted(insertions["insertions"],key=lambda x:x["offset"],reverse=True):tb=tb[:d["offset"]]+d["text"].encode()+tb[d["offset"]:]
 mods1[tr]=tb;inverse=tb
 for d in insertions["insertions"]:
  b=d["text"].encode();assert inverse.count(b)==1;inverse=inverse.replace(b,b"",1)
 assert inverse==mods0[tr]
 def nodes(b):
  text=b.decode();out={}
  for n in ast.parse(text).body:
   if isinstance(n,(ast.FunctionDef,ast.ClassDef)):out[n.name]=ast.get_source_segment(text,n)
   elif isinstance(n,(ast.Assign,ast.AnnAssign)):
    names=[x.id for x in ast.walk(n)if isinstance(x,ast.Name)and isinstance(x.ctx,ast.Store)]
    if names:out["assign:"+",".join(names)]=ast.get_source_segment(text,n)
  return out
 t0,t1=nodes(mods0[tr]),nodes(mods1[tr]);assert{n for n in t0.keys()|t1.keys()if t0.get(n)!=t1.get(n)}=={"SoftmaxBackward0","LogSoftmaxBackward0","assign:_GRAD_NODE_TYPES"}
 f0,f1=nodes(mods0[fr]),nodes(mods1[fr]);assert{n for n in f0.keys()|f1.keys()if f0.get(n)!=f1.get(n)}==set(cp["old_functions"])
 assert{n:pin(b)for n,b in mods1.items()}==cp["after"]==C["after_client14"]
 for rel,b in mods1.items():compile(b,rel,"exec");put(O/"client14"/rel,b,(CL/rel).stat().st_mode&0o777)
 for rel,b in mods0.items():put(O/"reverse-client14"/rel,b,(CL/rel).stat().st_mode&0o777);read(O/"reverse-client14"/rel,cp["before"][rel])
 for rel in set(mods0)-{fr,nr,tr}:assert mods1[rel]==mods0[rel]
 proof=dict(schema="heptatorch.normalization-modules.public-three-stage-source.r46.v1",status="PASS_SOURCE_ONLY",candidate=str(O/"candidate"),client14=str(O/"client14"),before=C["before_source62"],after=C["after_source62"],client_before=C["before_client14"],client_after={n:dict(path=str(O/"client14"/n),**pin(b))for n,b in mods1.items()},functions=4148,unit_count=44,external_calls_after=21196,limits=C["limits"],stages=stages,changed_functions=allchanges,source_count=62,whole_source62_inverse=True,each_stage62_source_and14_client_inverse=True,whole14_client_inverse=True,all_existing_owners_and_ABIs_unchanged=True,all14limits_unchanged=True,runtime=dict(path=str(O/"candidate"/rtkey),**pin(current[rtkey])),manifest=dict(path=str(O/"candidate"/mkey),**pin(current[mkey])),native_executed=False,full_pytorch_rewrite_complete=False)
 pp=put(O/"SOURCE_PROOF.json",enc(proof));stable()
 result.update(status="PASS_PUBLIC_THREE_STAGE62_CLIENT14_INVERSE",source=pp,candidate=proof["candidate"],client14=proof["client14"],functions=4148,units=44,external_calls=21196,stages=stages,complete_source62_and_client14_inverse=True,all_parent_archives_materialized=lines,parent_process=process,all_bound_input_bytes_and9_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
