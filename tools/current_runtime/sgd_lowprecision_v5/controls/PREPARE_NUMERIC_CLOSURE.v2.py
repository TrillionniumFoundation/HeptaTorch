#!/usr/bin/env python3
"""Bind all 113 actual inputs and all 64 original gates; preserve actual linked numeric bodies."""
import argparse,hashlib,json,os,resource,signal,stat,time,types,re,traceback
from pathlib import Path
ROOTS=["r57_sgd_lowp_coefficient_v5","r57_sgd_lowp_alpha_overflow_v5","r57_sgd_lowp_element_v5"]
EXPECTED_PROFILE=(56288,"7c38b8cf90198d823f2fcdc8036f5453ca48418240fc848dd02c90fb468d5d43")
EXPECTED_SOURCE=(15784182,"da7b9f344075a1f08458a18afe0e26dc1e17bf247433cad46394c905bd744c03")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,want=None):
 need(not p.is_symlink(),"regular nonsymlink input")
 with p.open("rb")as f:
  a=physical(os.fstat(f.fileno()));b=f.read();z=physical(os.fstat(f.fileno()))
 need(a==z and stat.S_ISREG(a["st_mode"])and len(b)==a["st_size"],"full stable file")
 h=pin(b)
 if want:need((h["bytes"],h["sha256"])==((want["bytes"],want["sha256"])if isinstance(want,dict)else want),"exact content "+str(p))
 return b,dict(path=str(p),content=h,physical=a)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 back,ph=read(p);need(back==b,"full written readback");return ph
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","vm","reference","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();report=dict(status="FAIL",schema="heptatorch.lowprecision-SGD.complete-numeric-closure.v1",native_HIA_executed=False,Torch_executed=False,source_VM_executed=False,new_qualification=False)
 try:
  pr,pp=read(a.package/"PROFILE.json",EXPECTED_PROFILE);P=json.loads(pr)
  vr,vp=read(a.vm,(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"))
  rr,rp=read(a.reference,(963619,"6c6fc08ed2e3c284293b6a9a8b254b50cb28b9202aa6af88efa7201f771b64b6"));R=json.loads(rr);need(R["Torch_executed"]is True and len(R["rows"])==560,"complete fixed actual reference")
  expect=dict(P["files"]);expect["PROFILE.json"]=pin(pr)
  for key in("builder","stack_inspector"):expect[P[key]["path"]]=P[key]
  need(len(expect)==113 and {str(p.relative_to(a.package))for p in a.package.rglob("*")if p.is_file()}==set(expect),"exact 113 paths")
  before=[]
  for name,h in sorted(expect.items()):
   _,ph=read(a.package/name,h);before.append(dict(relative_path=name,**ph))
  br,bp=read(a.package/P["builder"]["path"],P["builder"]);B=types.ModuleType("fixed_complete_builder");B.__file__=str(a.package/P["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
  need(B.LIMITS==P["original14_limits"]and len(B.LIMITS)==14,"all original 14 limits")
  mr,mp=read(a.package/P["source_manifest"],P["files"][P["source_manifest"]])
  def bind(p,h=None):
   b,ph=read(p);need(h is None or ph["content"]["sha256"]==h,"original builder full binding");return b
  runtime,units,summary=B.check_sources(json.loads(mr),(a.package/P["source_manifest"]).parent,bind)
  need((len(runtime),pin(runtime)["sha256"])==EXPECTED_SOURCE,"whole runtime");need((summary["functions"],summary["blocks"],summary["instructions"],len(units))==(4538,44709,210769,64),"full counts")
  modules={e["name"]:u for e,b,u in units};providers={};allunits=[]
  for e,b,u in units:
   for n in u["exports"]:need(n not in providers,"unique exported symbol");providers[n]=e["name"]
   allunits.append(dict(name=e["name"],content=pin(b),exports=u["exports"],imports=sorted(u["imports"]),definitions=len(u["definitions"])))
  def resolve(uname,n):
   u=modules[uname]
   if n in u["definitions"]:return uname,n
   need(n in u["imports"]and n in providers,"real module-scoped callee");return providers[n],n
  todo=[(providers[n],n)for n in ROOTS];reached=set()
  while todo:
   u,n=todo.pop()
   if(u,n)in reached:continue
   reached.add((u,n));todo.extend(resolve(u,c)for c in modules[u]["calls"][n])
  V=types.ModuleType("original_VM");exec(compile(vr,str(a.vm),"exec"),V.__dict__);functions={}
  for u,n in sorted(reached):
   need(n not in functions,"no ambiguous local numeric name")
   b=modules[u]["definitions"][n];f=V.parse(b.decode());need(all(t=="u64"for _,t in f["params"])and f["returns"]==["u64"],"complete pure scalar ABI")
   need(all(not(i[0]=="op"and i[2].startswith("buffer."))for block in f["blocks"].values()for i in block["code"]),"no hidden buffer operations")
   functions[n]=dict(source=b.decode(),unit=u,content=pin(b),callees=sorted(modules[u]["calls"][n]))
  need("round_f16"in functions and functions["round_f16"]["unit"]=="rng03","real original Half native provider")
  closure=dict(schema="heptatorch.lowprecision-SGD.complete-linked-pure-closure.v1",source=pin(runtime),profile=pin(pr),original14=B.LIMITS,roots=ROOTS,functions=functions,all64=allunits,all64_summary=summary,original_VM=pin(vr),actual_reference=pin(rr),host_numeric_cuts=False)
  outputs={}
  for name,b in[("COMPLETE_HIA_CLOSURE.json",enc(closure)),("ORIGINAL_SOURCE_VM.py",vr),("ACTUAL_REFERENCE.json",rr),("ALL113_BEFORE.json",enc(before))]:outputs[name]=write(a.output/name,b)
  after=[]
  for row in before:
   _,ph=read(a.package/row["relative_path"],row["content"]);need(ph["physical"]==row["physical"],"all113 physical unchanged");after.append(dict(relative_path=row["relative_path"],**ph))
  outputs["ALL113_AFTER.json"]=write(a.output/"ALL113_AFTER.json",enc(after))
  report.update(status="PASS_ALL113_ORIGINAL64_LINKED_NUMERIC_CLOSURE_ONLY",source=pin(runtime),profile=pp,reference=rp,original_VM=vp,original_builder=bp,manifest=mp,functions=len(functions),outputs=outputs,all64_summary=summary,original14=B.LIMITS)
 except BaseException as e:report.update(exception=repr(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 write(a.output/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","CPU_seconds","wall_seconds")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())

