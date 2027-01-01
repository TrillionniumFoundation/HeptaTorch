#!/usr/bin/env python3
"""Portable exact113 HIA reconstruction; this does not execute models or native code."""
import argparse,hashlib,json,os,resource,signal,stat,time
from pathlib import Path,PurePosixPath
PARENT=(118015,"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3")
CANDIDATE=(123645,"67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6")
OLD_RUNTIME=(15866790,"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac")
NEW_RUNTIME=(15868752,"fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac")
TARGETS=("adam_public_state_command_r46_v1","adam_public_state_bind_r46_v1","adam_public_state_tensor_r46_v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(root,n):
 p=PurePosixPath(n);need(not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n,"canonical member");q=root
 for s in p.parts:q/=s;need(not q.is_symlink(),"ordinary member")
 return q
def read(p,w=None):
 st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular unique input");b=p.read_bytes();need(st==p.lstat()and len(b)==st.st_size,"stable whole input")
 if w is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(w),"fixed input "+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only member")
 need(read(p)==b,"whole output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","frozen","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False)
 op=read(a.package/"PROFILE.json",PARENT);np=read(a.frozen/"source-v1/package/PROFILE.json",CANDIDATE);P,N=json.loads(op),json.loads(np)
 need(P["original14_limits"]==N["original14_limits"]and len(P["original14_limits"])==14,"all14 original caps")
 def roles(p):
  out=dict(p["files"])
  for role in("builder","stack_inspector"):
   item=p[role];need(item["path"]not in out,"distinct tool role");out[item["path"]]=item
  need(len(out)==112,"all112 nonprofile roles");return out
 old_roles,new_roles=roles(P),roles(N);need(old_roles.keys()==new_roles.keys(),"same member names");names=set(old_roles)|{"PROFILE.json"}
 need({str(p.relative_to(a.package))for p in a.package.rglob("*")if p.is_file()}==names,"original113 population")
 old={n:read(rel(a.package,n),(v["bytes"],v["sha256"]))for n,v in old_roles.items()};old["PROFILE.json"]=op
 manifest=P["source_manifest"];need(manifest==N["source_manifest"],"same manifest role");mr=read(a.frozen/("source-v1/package/"+manifest),(new_roles[manifest]["bytes"],new_roles[manifest]["sha256"]));M=json.loads(mr);prefix=PurePosixPath(manifest).parent
 runtime=str(prefix/PurePosixPath(M["runtime"]["path"]));unit=str(prefix/"units/scan3920v1_26.hepta");need((len(old[runtime]),pin(old[runtime])["sha256"])==OLD_RUNTIME,"parent runtime")
 nr,nu=old[runtime],old[unit];hunks=[]
 for name in TARGETS:
  before=read(a.frozen/("source-v1/before/"+name+".hepta"));after=read(a.frozen/("source-v1/after/"+name+".hepta"))
  need(before.split(bytes([10]),1)[0]==after.split(bytes([10]),1)[0],"same complete ABI/effects")
  need(nr.count(before)==nu.count(before)==1,"unique original body");nr=nr.replace(before,after,1);nu=nu.replace(before,after,1);hunks.append((before,after))
 need((len(nr),pin(nr)["sha256"])==NEW_RUNTIME,"exact new runtime")
 need(nu==read(a.frozen/"source-v1/after/scan3920v1_26.hepta",(new_roles[unit]["bytes"],new_roles[unit]["sha256"])),"whole independently reconstructed unit")
 ir,iu=nr,nu
 for before,after in reversed(hunks):
  need(ir.count(after)==iu.count(after)==1,"unique inverse");ir=ir.replace(after,before,1);iu=iu.replace(after,before,1)
 need(ir==old[runtime]and iu==old[unit],"whole runtime/unit inverse")
 updated=dict(old);updated.update({runtime:nr,unit:nu,manifest:mr,"PROFILE.json":np});need({n for n in old if old[n]!=updated[n]}=={runtime,unit,manifest,"PROFILE.json"},"only four roles change");rows=[]
 for n,b in sorted(updated.items()):
  if n!="PROFILE.json":need((len(b),pin(b)["sha256"])==(new_roles[n]["bytes"],new_roles[n]["sha256"]),"exact whole-profile member")
  put(rel(a.output/"package",n),b);rows.append(dict(path=n,content=pin(b)))
 for n,b in old.items():need(read(rel(a.package,n))==b,"parent input still exact")
 need({str(p.relative_to(a.output/"package"))for p in(a.output/"package").rglob("*")if p.is_file()}==names,"all and only new113")
 report=dict(status="PASS_PORTABLE_EXACT113_RECONSTRUCTION_ONLY",original_source_gate_reexecuted=False,source_VM_executed=False,native_executed=False,Torch_executed=False,application_qualification_inherited=False,all113=rows,original_profile=pin(op),candidate_profile=pin(np),candidate_runtime=pin(nr),whole_forward_inverse=True,all_original14_caps_unchanged=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<15,"original reconstruction bounds");put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","candidate_runtime","candidate_profile","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
