#!/usr/bin/env python3
"""New finite normal-API admission cohort; original complete Owner transport is unchanged."""
import argparse,hashlib,importlib.util,itertools,json,os,shutil,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
CORE=dict(bytes=18311,sha256="3158e9aeb6794ad7f9d7935104d44a546efa124ef0271699ac05f19278e9bec2")
SOURCE="6a5dce7ae5e6f3a2026a912d6b8d7c274ec8293529c31d8fc527f06382da1788"
NATIVE="82847d990cc8011294be4e1856951c9cd0d1b0149eebdf370c08789d3258db5f"
GEOMETRIES=(("scalar",[],[],0,[0.5]),("vector",[3],[1],0,[0.5,-1.0,2.0]),("holes",[3],[2],1,[99.0,0.5,99.0,-1.0,99.0,2.0,99.0]))
def need(v,m):
 if not v:raise ValueError(m)
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(c,m,binary,out,cas,recipe):
 out.mkdir();session=m["wire"].Session(binary,directory=out/"transport");r=c.Recorder(m,session,cas)
 result=dict(recipe=recipe,target_status=None,backward_status=None,observed={},error=None)
 leaf=parent=None
 try:
  raw=struct.pack("<"+"d"*len(recipe["physical_values"]),*recipe["physical_values"])
  rec,state=r.required("literal-leaf",m["basis"].create(m["wire"],4,recipe["shape"],recipe["strides"],recipe["offset"],raw));leaf=r.add(rec["value"])
  r.required("enable-leaf",(202,1,1,leaf,0,0,0,0))
  cmd=(18,leaf) if recipe["parent"]=="clone" else (3,15,leaf,0,0,0,0,0)
  rec,state=r.required("parent-"+recipe["parent"],cmd);parent=r.add(rec["value"])
  result["observed"]["parent"]=c.observed(m,state,parent)
  rec,_=r.required("retain-parent",(93,parent));need(rec["value"]==1,"retain parent return")
  rec,_=r.required("query-retained-parent",(94,parent));need(rec["value"]==1,"parent retain query")
  if recipe["operation"]=="multiply":
   rec,_=r.required("literal-constant",m["basis"].create(m["wire"],4,[],[],0,struct.pack("<d",3.0)));constant=r.add(rec["value"]);command=(2,3,parent,constant,0,0,0,0)
  else:command=(3,16,parent,0,0,0,0,0)
  status,records,before,after=r.call("cross-family-"+recipe["operation"],[command]);result["target_status"]=status
  result["target_complete_rollback"]=before==after if status else None
  if not status:
   target=r.add(records[0]["value"]);result["observed"]["target"]=c.observed(m,after,target)
   shape=recipe["shape"];numel=1
   for n in shape:numel*=n
   rec,_=r.required("literal-seed",m["basis"].create(m["wire"],4,shape,([1] if shape else []),0,struct.pack("<"+"d"*numel,*([1.0]*numel))));seed=r.add(rec["value"])
   status,records,_,_=r.call("cross-family-backward",[(57,target,seed,1)]);result["backward_status"]=status
   if not status:
    need(records[0]["value"]==1,"backward return")
    for name,token in (("leaf",leaf),("parent",parent)):
     rec,state=r.required("get-"+name+"-gradient",(91,token))
     need(rec["value"]>0,"successful normal backward binds gradient")
     held=r.add(rec["value"]);result["observed"][name+"-gradient"]=c.observed(m,state,held)
     r.release("drop-held-"+name+"-gradient",held)
   for name,token in (("leaf",leaf),("parent",parent)):
    rec,_=r.required("clear-"+name+"-gradient",(92,token,0));need(rec["value"]==1,"clear gradient return")
 except BaseException:result["error"]=traceback.format_exc()
 finally:
  for token in list(reversed(r.held)):
   try:r.release("release-"+str(token),token)
   except BaseException:result["error"]=(result["error"] or "")+traceback.format_exc();break
  try:
   status,records,_,_=r.call("complete-Owner-self-audit",[(53,)])
   need(status==0 and records==[dict(opcode=53,value=1,payload=b"")],"exact final complete Owner audit")
   final=r.owner("final-complete-Owner");need(m["base"].Memory(final["bytes"]).live_tensor_count()==0,"all public Tensor descriptors reclaimed")
   result["final_owner"]=hashlib.sha256(final["bytes"]).hexdigest()
  except BaseException:result["error"]=(result["error"] or "")+traceback.format_exc()
  try:session.finish()
  except BaseException:result["error"]=(result["error"] or "")+traceback.format_exc()
 result.update(frames=r.frames,observations=r.events,gaps=r.gaps,terminal=dict(exit_code=session.exit_code,frames=session.frames,finish_returned=result["error"] is None))
 c.dump(out/"result.json",result);return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("observer","project","build","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B")
 c=load(a.observer/"core.py","cross_family_original_core")
 need(c.pin(a.observer/"core.py")==CORE,"entire original15 core bytes")
 need(not a.output.exists() and shutil.disk_usage(a.output.parent).free>512<<20,"fresh bounded output")
 build=json.loads((a.build/"build.json").read_bytes());need(c.pin(a.build/"runtime.hepta")["sha256"]==build["source_sha256"]==SOURCE and c.pin(a.build/"heptatorch")["sha256"]==build["native_sha256"]==NATIVE and build["functions"]==3122,"whole exact source/ELF/build")
 m=c.modules(a.project);files=[*a.observer.iterdir(),*(a.project/n for n in m["common"].PINS),a.project/"tests/rankn_inplace_not_v1/common.py",a.build/"runtime.hepta",a.build/"heptatorch",a.build/"build.json",HERE/"probe.py"]
 inputs={str(q):c.pin(q) for q in sorted(set(files))}
 a.output.mkdir();cas=m["cas"].Writer(a.output/"owner-cas");c.dump(a.output/"inputs.json",inputs);rows=[]
 for parent,operation,geo in itertools.product(("clone","tanh"),("square","multiply"),GEOMETRIES):
  label,shape,strides,offset,values=geo;recipe=dict(id=parent+"-"+operation+"-"+label,parent=parent,operation=operation,geometry=label,dtype=4,shape=shape,strides=strides,offset=offset,physical_values=values)
  actual=run(c,m,a.build/"heptatorch",a.output/recipe["id"],cas,recipe);rows.append(actual)
  print(json.dumps(dict(case=recipe["id"],target_status=actual["target_status"],backward_status=actual["backward_status"],error=actual["error"],gaps=actual["gaps"])),flush=True)
 need(len(rows)==12 and all(c.pin(Path(q))==v for q,v in inputs.items()),"all12 and complete bound inputs unchanged")
 report=dict(schema="heptatorch.f64-cross-family12.normal-admission.v3",cases=12,rows=rows,source=c.pin(a.build/"runtime.hepta"),native=c.pin(a.build/"heptatorch"),inputs=inputs,owner_cas=cas.report(),actual_pid=os.getpid(),actual_argv=sys.orig_argv,frames=sum(x["terminal"]["frames"] for x in rows),complete_Owner_observations=sum(len(x["observations"]) for x in rows),rejected=[x["recipe"]["id"] for x in rows if x["target_status"]],physical_errors=[x["recipe"]["id"] for x in rows if x["error"] or x["gaps"] or x["terminal"]["exit_code"]!=0],reference_executed=False,numerical_qualification_claimed=False,old_unconfirmed_probe_not_replayed=True)
 c.dump(a.output/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k not in ("rows","inputs","actual_argv")}),flush=True)
 need(not report["physical_errors"],"physical transport/Owner errors preserved")
if __name__=="__main__":main()
