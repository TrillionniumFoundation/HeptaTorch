#!/usr/bin/env python3
"""Restore published Complex/4148 parents and apply two exact source stages and commuting client transforms."""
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
result=dict(schema="heptatorch.normalization-complex-union.public-source.r46.v1",status="RUNNING",native_executed=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
def norm(e):return{k:e[k]for k in("bytes","sha256")}
try:
 for dep in C["published_dependencies"]:
  root=repo/dep["namespace"];assert members(root)==sorted(dep["files"])
  for n,e in dep["files"].items():read(root/n,e)
 dep=C["complex_parent"]
 argv=[sys.executable,"-I","-B","-S",str(repo/dep["namespace"]/"reconstruct.py"),"--repository",str(repo),"--output",str(O/"complex-parent"),"--source-inputs-sha256",dep["source_inputs"]["sha256"]]
 start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200);process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"parent.stdout",p.stdout),stderr=put(O/"parent.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"PARENT_PROCESS.json",enc(process));assert p.returncode==0
 parent_report=json.loads(read(O/"complex-parent/REPORT.json"));assert parent_report["status"]=="PASS_PUBLIC_SOURCE64_CLIENT14_INVERSE"
 B=O/"complex-parent/candidate";CL=O/"complex-parent/client14"
 assert members(B)==sorted(C["before_source64"])and members(CL)==sorted(C["before_client14"])
 before={n:read(B/n,e)for n,e in C["before_source64"].items()};mods0={n:read(CL/n,e)for n,e in C["before_client14"].items()}
 assert len(before)==64 and len(mods0)==14
 bp=B/"tools/current_runtime/build.py";bm=types.ModuleType("builder");bm.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),bm.__dict__)
 current=dict(before);current_path=B;stages=[];allchanges={};rtkey="tools/current_runtime/source/runtime.hepta";mkey="tools/current_runtime/source/manifest.json"
 rt0,base_rows,base_summary=bm.check_sources(json.loads(before[mkey]),B/"tools/current_runtime/source",read);base_defs=bm.parse_source(rt0)["definitions"];assert len(base_defs)==4171
 base_owners={n:e["name"]for e,b,p in base_rows if e["name"]not in bm.SUPPORT for n in p["definitions"]}
 for stage in C["stages"]:
  name=stage["name"];sp=json.loads(read(P/"transform"/name/"SOURCE_PROOF.json",stage["proof"]))
  assert set(current)==set(sp["before"])and all(pin(b)==norm(sp["before"][n])for n,b in current.items())
  assert all(pin(mods0[n])==norm(e)for n,e in sp["client_before"].items())
  if name=="numeric":assert all(pin(mods0[n])==norm(e)for n,e in sp["client_after"].items())
  else:assert {n:norm(e)for n,e in sp["client_after"].items()}==C["after_client14"]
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
  assert set(after)==set(sp["after"])and len(after)==64
  stagepath=O/"stages"/name/"candidate"
  for rel,b in after.items():assert pin(b)==norm(sp["after"][rel]);put(stagepath/rel,b,(B/rel).stat().st_mode&0o777)
  rt1,newrows,sm=bm.check_sources(json.loads(after[mkey]),stagepath/"tools/current_runtime/source",read)
  assert rt1==runtime_after and sm==sp["source_summary"]and bm.LIMITS==C["limits"]and len(bm.LIMITS)==14 and sm["functions"]==4171 and sm["units_planned"]==46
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
  for rel,b in reverse.items():put(O/"reverse-stages"/name/"source64"/rel,b,(B/rel).stat().st_mode&0o777);read(O/"reverse-stages"/name/"source64"/rel,sp["before"][rel])
  for rel,b in mods0.items():put(O/"reverse-stages"/name/"client14"/rel,b,(CL/rel).stat().st_mode&0o777)
  stages.append(dict(name=name,private_source_proof=stage["proof"],source=dict(path=str(stagepath),files=64),changed_functions=list(patches),external_calls=external,whole64_inverse=True,whole14_inverse=True,whole_manifest_inverse=True,whole_runtime_inverse=True,all4171_owners_and_ABIs_preserved=True,all14limits_unchanged=True,source_summary=sm))
  current=after;current_path=stagepath
 assert len(allchanges)==8 and set(current)==set(C["after_source64"])and all(pin(b)==norm(C["after_source64"][n])for n,b in current.items())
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
 for rel,b in rolled.items():put(O/"reverse-source64"/rel,b,(B/rel).stat().st_mode&0o777);read(O/"reverse-source64"/rel,C["before_source64"][rel])
 final_defs=bm.parse_source(current[rtkey])["definitions"]
 for n,b in base_defs.items():assert pin(final_defs[n])==(allchanges[n]["after"]if n in allchanges else pin(b))
 final_sp=json.loads(read(P/"transform/final/SOURCE_PROOF.json"))
 final_manifest=json.loads(current[mkey]);final_rows={e["name"]:(e,b,pd)for e,b,pd in newrows}
 inverse_reports={}
 for label,d in C["inverse_targets"].items():
  target_pins=d["source"];target_defs=dict(final_defs);target_manifest=json.loads(read(P/d["manifest"],target_pins[mkey]))
  for n,e in d["functions"].items():
   aft=read(P/e["after_path"],e["after"]);bef=read(P/e["before_path"],e["before"]);assert target_defs[n]==aft and bm.signature(bm.HEADER.match(aft))==bm.signature(bm.HEADER.match(bef));target_defs[n]=bef
  for n,e in d["removed_new_functions"].items():assert pin(target_defs[n])==norm(e);del target_defs[n]
  assert len(target_defs)==d["functions_after"]
  reverse={rel:current[rel]for rel in target_pins};reverse[rtkey]=read(P/d["runtime_prefix"])+b"".join(target_defs.values())
  inv=copy.deepcopy(final_manifest);names={e["name"]for e in target_manifest["units"]};inv["units"]=[e for e in inv["units"]if e["name"]in names]
  for e,oldentry in zip(inv["units"],target_manifest["units"]):
   assert e["name"]==oldentry["name"]and e["path"]==oldentry["path"];changes={k for k in set(e)|set(oldentry)if e.get(k)!=oldentry.get(k)};assert changes<={"sha256","expected_object_sha256"}
   for k in changes:
    if k in oldentry:e[k]=oldentry[k]
    else:e.pop(k,None)
  for k in("name","runtime","expected_native_sha256"):
   if k in target_manifest:inv[k]=target_manifest[k]
   else:inv.pop(k,None)
  assert inv==target_manifest;reverse[mkey]=enc(inv)
  for e in target_manifest["units"]:
   u=e["name"];rel="tools/current_runtime/source/"+e["path"]
   if u not in d["unit_prefixes"]:continue
   pd=bm.parse_source(current[rel],unit=True);x=d["unit_prefixes"][u]
   assert read(P/x["after_path"],x["after"])+b"".join(pd["definitions"].values())==current[rel]
   reverse[rel]=read(P/x["before_path"],x["before"])+b"".join(target_defs[n]for n in pd["definitions"])
  assert set(reverse)==set(target_pins)and all(pin(b)==norm(target_pins[n])for n,b in reverse.items())
  out=O/("reverse-"+label+str(len(reverse)))
  for rel,b in reverse.items():put(out/rel,b,(B/rel).stat().st_mode&0o777);read(out/rel,target_pins[rel])
  rrt,rrows,rsummary=bm.check_sources(target_manifest,out/"tools/current_runtime/source",read)
  assert rrt==reverse[rtkey]and rsummary["functions"]==d["functions_after"]and rsummary["units_planned"]==d["units"]
  ext=sum(1 for e,b,pd in rrows for body in pd["definitions"].values()for x in bm.CALL.findall(body)if x.decode()in pd["imports"]);assert ext==d["external_calls"]
  inverse_reports[label]=dict(directory=str(out),source_files=len(reverse),functions=d["functions_after"],units=d["units"],external_calls=ext,complete_function_runtime_module_manifest_inverse=True)
 def editrows(rows):return[(x["start"],x["end"],x["after"].encode().splitlines(keepends=True))for x in rows]
 def apply_edits(base,es):
  rows=base.splitlines(keepends=True)
  for i,j,b in sorted(es,key=lambda e:(e[0],e[1]),reverse=True):rows[i:j]=b
  return b"".join(rows)
 def into(base,target,own,other):
  rows=target.splitlines(keepends=True);original=base.splitlines(keepends=True)
  for i,j,b in sorted(own,key=lambda e:(e[0],e[1]),reverse=True):
   si=sum(len(z)-(y-x)for x,y,z in other if y<i);sj=sum(len(z)-(y-x)for x,y,z in other if y<j);assert rows[i+si:j+sj]==original[i:j];rows[i+si:j+sj]=b
  return b"".join(rows)
 def undo(base,merged,own,other):
  original=base.splitlines(keepends=True);rows=merged.splitlines(keepends=True);positions=[]
  for i,j,b in own:
   delta=sum(len(z)-(y-x)for x,y,z in own+other if y<i);positions.append((i+delta,i,j,b))
  for start,i,j,b in sorted(positions,reverse=True):assert rows[start:start+len(b)]==b;rows[start:start+len(b)]=original[i:j]
  return b"".join(rows)
 def check_merge(base,left,right,expected,audit):
  le=editrows(audit["left_edits"]);re=editrows(audit["right_edits"]);assert pin(base)==audit["base"]and pin(left)==audit["left"]and pin(right)==audit["right"]and pin(expected)==audit["merged"]
  assert apply_edits(base,le)==left and apply_edits(base,re)==right
  for i,j,_ in le:
   for k,l,_ in re:assert j<k or l<i
  merged=apply_edits(base,le+re);assert into(base,left,re,le)==merged==into(base,right,le,re)==expected
  rleft=undo(base,merged,re,le);rright=undo(base,merged,le,re);rbase=undo(base,rleft,le,[]);assert rleft==left and rright==right and rbase==base
  return merged,rleft,rright,rbase
 query=C["query_composition"];base=read(P/query["base"]);left=read(P/query["left"]);right=read(P/query["right"]);expected=final_defs["publicinspect_typed_body_v1"];audit=json.loads(read(P/query["audit"]))
 merged,_,_,_=check_merge(base,left,right,expected,audit);assert merged==expected
 mods1=dict(mods0);reverse_union=dict(mods0);reverse_normalization=dict(mods0);reverse_highrank=dict(mods0)
 for rel,row in C["client_changes"].items():
  values={n:read(P/e["package_path"],e)for n,e in row["files"].items()};assert values["union"]==mods0[rel]
  m,ru,rn,ra=check_merge(values["base"],values["union"],values["normalization"],values["after"],row["merge"]);compile(m,rel,"exec");mods1[rel]=m;reverse_union[rel]=ru;reverse_normalization[rel]=rn;reverse_highrank[rel]=ra
 assert {n:pin(b)for n,b in mods1.items()}==C["after_client14"]
 assert {n:pin(b)for n,b in reverse_union.items()}==C["before_client14"]
 assert {n:pin(b)for n,b in reverse_normalization.items()}==C["normalization_client14"]
 assert {n:pin(b)for n,b in reverse_highrank.items()}==C["highrank_client14"]
 def nodes(b):
  text=b.decode();out={}
  for n in ast.parse(text).body:
   if isinstance(n,(ast.FunctionDef,ast.ClassDef)):out[n.name]=ast.get_source_segment(text,n)
   elif isinstance(n,(ast.Assign,ast.AnnAssign)):
    names=[x.id for x in ast.walk(n)if isinstance(x,ast.Name)and isinstance(x.ctx,ast.Store)]
    if names:out["assign:"+",".join(names)]=ast.get_source_segment(text,n)
  return out
 tr="heptatorch/_tensor.py";fr="heptatorch/_functional.py";nr="heptatorch/nn.py";t0,t1=nodes(mods0[tr]),nodes(mods1[tr]);assert t0["Tensor"]==t1["Tensor"]
 assert{n for n in t0.keys()|t1.keys()if t0.get(n)!=t1.get(n)}=={"SoftmaxBackward0","LogSoftmaxBackward0","assign:_GRAD_NODE_TYPES"}
 f0,f1=nodes(mods0[fr]),nodes(mods1[fr]);assert{n for n in f0.keys()|f1.keys()if f0.get(n)!=f1.get(n)}=={"_normalization_f32","softmax","log_softmax","softmin"}
 assert mods1[nr].startswith(mods0[nr])and all(mods1[n]==mods0[n]for n in mods0 if n not in C["client_changes"])
 for directory,values in(("client14",mods1),("reverse-client-union14",reverse_union),("reverse-client-normalization14",reverse_normalization),("reverse-client-highrank14",reverse_highrank)):
  for rel,b in values.items():put(O/directory/rel,b,(CL/rel).stat().st_mode&0o777)
 for stage in C["stages"]:
  for rel,b in (mods0 if stage["name"]=="numeric"else mods1).items():put(O/"stages"/stage["name"]/"client14"/rel,b,(CL/rel).stat().st_mode&0o777)
 proof=dict(schema="heptatorch.normalization-complex-union.public-source64.r46.v1",status="PASS_SOURCE_ONLY",candidate=str(O/"candidate"),client14=str(O/"client14"),before=C["before_source64"],after=C["after_source64"],client_before=C["before_client14"],client_after={n:dict(path=str(O/"client14"/n),**pin(b))for n,b in mods1.items()},functions=4171,unit_count=46,source_count=64,external_calls_after=21568,limits=C["limits"],stages=stages,changed_functions=allchanges,inverse_targets=inverse_reports,complete_source64_and_client14_inverses=True,complete_normalization62_and_highrank62_inverses=True,parent4148_complete_inverse_checked_by_published_parent_entry=True,query_and_three_clients_commute_both_orders=True,Tensor_class_including_backward_and_binary_unchanged=True,all23_Complex_helpers_unchanged=True,all_owners_ABIs_and14limits_unchanged=True,runtime=dict(path=str(O/"candidate"/rtkey),**pin(current[rtkey])),manifest=dict(path=str(O/"candidate"/mkey),**pin(current[mkey])),native_executed=False,original35_status="pending; no result borrowed from f846 or any other image",full_pytorch_rewrite_complete=False)
 pp=put(O/"SOURCE_PROOF.json",enc(proof));stable()
 result.update(status="PASS_PUBLIC_SOURCE64_THREE_PARENT_INVERSES",source=pp,candidate=proof["candidate"],client14=proof["client14"],functions=4171,units=46,external_calls=21568,stages=stages,complete_source64_and_client14_inverses=True,complete_normalization62_and_highrank62_inverses=True,parent_process=process,parent_report=dict(path=str(O/"complex-parent/REPORT.json"),**pin(read(O/"complex-parent/REPORT.json"))),all_bound_input_bytes_and9_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
