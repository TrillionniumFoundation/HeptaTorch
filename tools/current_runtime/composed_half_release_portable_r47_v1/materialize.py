"""Portable phases for unchanged58 control recovery, combined HIA source and release.
Each phase is a separate bounded invocation. No native image is executed.
"""
import argparse,copy,hashlib,json,os,pathlib,runpy,stat,sys,time,traceback
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(n):
 p=P(n);need(n and not p.is_absolute()and ".."not in p.parts and "\\"not in n and p.as_posix()==n,"canonical relative path");return p
def clean(p):
 p=P(os.path.abspath(os.fspath(p)));need(not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic path");return p
def read(path,e=None):
 p=clean(path)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"complete input pin "+str(p))
 return b
def put(path,obj):
 b=obj if isinstance(obj,bytes)else enc(obj);path=clean(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)==b,"complete output readback");return dict(path=str(path),**pin(b))
def members(root):return {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
def package(repo,entry):
 root=repo/relative(entry["namespace"]);need(members(root)==set(entry["files"]),"exact dependency package membership")
 return root,{n:read(root/relative(n),p)for n,p in entry["files"].items()}
def projection(actual,frozen,base):
 value=copy.deepcopy(actual);rows=[];contents={}
 for group,directory,count in GROUPS:
  need(len(value[group])==count and set(value[group])==set(frozen[group]),"all110 declared members")
  root=base/directory;need(members(root)==set(value[group]),"exact110 physical members");contents[group]={}
  for name,e in value[group].items():
   p=clean(root/relative(name));old=frozen[group][name]
   need(set(e)==set(old)=={"path","bytes","sha256"}and ident(e)==ident(old)and e["path"]==str(p),"whole physical/source member identity")
   contents[group][name]=read(p,e);rows.append(dict(field=group+"/"+name+"/path",before=old["path"],after=e["path"],identity=ident(e)));e["path"]=old["path"]
 need(set(value["parent_index"])==set(frozen["parent_index"])=={"path","bytes","sha256"}and ident(value["parent_index"])==ident(frozen["parent_index"]),"same complete predecessor identity")
 need(P(value["parent_index"]["path"]).is_absolute(),"explicit predecessor locator")
 rows.append(dict(field="parent_index.path",before=frozen["parent_index"]["path"],after=value["parent_index"]["path"],identity=ident(value["parent_index"])))
 value["parent_index"]["path"]=frozen["parent_index"]["path"];need(value==frozen,"all non-locator source fields unchanged")
 return rows,contents
def invoke(script,args):
 original=list(sys.argv);command=[str(script),*map(str,args)];sys.argv=command;started=time.monotonic();code=None
 try:
  try:runpy.run_path(str(script),run_name="__main__")
  except SystemExit as e:code=e.code
 finally:sys.argv=original
 need(code is None or type(code)is int and code==0,"unchanged original controller exit")
 return dict(argv=command,exit_code=0,elapsed_seconds=time.monotonic()-started,original_controller_unchanged=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--phase",choices=("prepare","compose","release"),required=True);ap.add_argument("--repository",type=P,required=True);ap.add_argument("--base-assembly",type=P);ap.add_argument("--base-index",type=P);ap.add_argument("--controls",type=P);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B without optimization")
 here=clean(__file__).parent;repo=clean(a.repository);out=clean(a.output)
 need(repo.is_dir()and not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents and here not in out.parents,"fresh independent output outside checkout")
 lock_raw=read(here/"LOCK.json");lock=parse(lock_raw);manifest_raw=read(here/"MANIFEST.json",lock["manifest"]);manifest=parse(manifest_raw)
 need(members(here)==set(manifest["files"])|{"MANIFEST.json","LOCK.json"},"complete entry package")
 own={n:read(here/relative(n),e)for n,e in manifest["files"].items()};need(pin(own["materialize.py"])==lock["entry"],"fixed complete entry")
 cfg=parse(own["INPUTS.json"]);need(cfg["schema"]=="r47.portable-combined-half-release.inputs.v1","fixed chain declaration")
 combined,cb=package(repo,cfg["combined"]);release,rb=package(repo,cfg["release"])
 need(len(cb)==90 and len(rb)==43,"all original published dependency files")
 watched={str(here/relative(n)):b for n,b in own.items()};watched[str(here/"LOCK.json")]=lock_raw;watched[str(here/"MANIFEST.json")]=manifest_raw
 watched.update({str(combined/relative(n)):b for n,b in cb.items()});watched.update({str(release/relative(n)):b for n,b in rb.items()})
 source_inputs=parse(cb["SOURCE_INPUTS.json"]);need(source_inputs["logical_control_count"]==58 and source_inputs["original_fixed_dependency_count"]==55,"complete original58/55")
 before_map=None;before_contents=None;provided=None;provided_raw=None;controls=None
 if a.phase=="prepare":need(a.base_assembly is None and a.base_index is None and a.controls is None,"prepare has no source arguments")
 else:
  need(a.base_assembly is not None and a.base_index is not None,"complete explicit parent")
  base=clean(a.base_assembly);ip=clean(a.base_index);need(out!=base and out not in base.parents and base not in out.parents,"separate source output")
  provided_raw=read(ip);provided=parse(provided_raw);watched[str(ip)]=provided_raw
  parent_raw=cb["source_controls/PARENT_SOURCE_INDEX.json"]if a.phase=="compose"else rb["PARENT_SOURCE_INDEX.json"]
  before_map,before_contents=projection(provided,parse(parent_raw),base)
  if a.phase=="compose":
   need(a.controls is not None,"explicit restored controls");controls=clean(a.controls)
   need(members(controls)==set(source_inputs["logical_controls"]),"all58 restored control members")
   for name,e in source_inputs["logical_controls"].items():watched[str(controls/relative(name))]=read(controls/relative(name),e)
  else:need(a.controls is None,"release uses fixed published controls")
 out.mkdir(parents=True)
 R=dict(schema="r47.portable-combined-half-release.phase-report.v1",status="STARTING",phase=a.phase,compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False,original_controllers_unchanged=True)
 try:
  if a.phase=="prepare":
   invocation=invoke(combined/"PREPARE_CONTROLS.py",["--output",out/"recovered"]);rp=out/"recovered"/"RECOVERY_REPORT.json";recovery=parse(read(rp))
   need(recovery["status"]=="PASS_EXACT58_SOURCE_CONTROLS_RECOVERY_ONLY"and recovery["logical_controls"]==58 and recovery["original_fixed_dependencies"]==55 and not recovery["source_gate_reexecuted"],"original complete controls recovery")
   restored=out/"recovered"/"controls";need(members(restored)==set(source_inputs["logical_controls"]),"complete58 recovered member set")
   for n,e in source_inputs["logical_controls"].items():read(restored/relative(n),e)
   R.update(controls_root=str(restored),recovery_report=dict(path=str(rp),**pin(read(rp))),logical_controls=58,original_fixed_dependencies=55)
  else:
   script=controls/"SOURCE.py"if a.phase=="compose"else release/"SOURCE.py"
   frozen_index=controls/"PARENT_SOURCE_INDEX.json"if a.phase=="compose"else release/"PARENT_SOURCE_INDEX.json"
   target=out/"source";invocation=invoke(script,["--base-assembly",base,"--base-index",frozen_index,"--output",target])
   hr=read(target/"HANDOFF.json");H=parse(hr);need(H["status"]==cfg["source_statuses"][a.phase]and H["source_index"]["path"]==str(target/"STATIC_SOURCE_INDEX.json")and H["assembly"]==str(target/"candidate"),"one exact fresh source endpoint")
   ir=read(H["source_index"]["path"],H["source_index"]);I=parse(ir);expected=parse(cb["records/STATIC_SOURCE_INDEX.json"]if a.phase=="compose"else rb["records/STATIC_SOURCE_INDEX.json"])
   after_map,after_contents=projection(I,expected,target/"candidate")
   sr=read(H["report"]["path"],H["report"]);S=parse(sr)
   need(S["status"]==cfg["source_statuses"][a.phase]and S["source_index"]==H["source_index"],"complete original source report")
   for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all_inputs_unchanged"):need(S[key]is True,"original source predicate "+key)
   need(S["original_native_ssa_limit"]==2047 and len(I["limits"])==14 and I["unit_count"]==64,"all original limits")
   for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(S[key]is False,"source-only original scope")
   for key in("actual_cold","actual_native","full_SOURCE_admission"):need(S[key]is None,"no source qualification transfer")
   proofs={}
   def proof_rows(value):
    if isinstance(value,dict):
     if {"path","bytes","sha256"}<=set(value):
      p=P(value["path"])
      if p.is_absolute()and target in p.parents:proofs[str(p)]=dict(path=str(p),**pin(read(p,value)))
     for v in value.values():proof_rows(v)
    elif isinstance(value,list):
     for v in value:proof_rows(v)
   proof_rows(H);proof_rows(S)
   for g,d,count in GROUPS:
    for n,b in before_contents[g].items():need(read(base/d/relative(n))==b,"all110 physical parent bytes unchanged")
   R.update(provided_parent_index=dict(path=str(ip),**pin(provided_raw)),frozen_parent_index=dict(path=str(frozen_index),**pin(read(frozen_index))),parent_locator_projection=before_map,source_handoff=dict(path=str(target/"HANDOFF.json"),**pin(hr)),source_index=H["source_index"],original_source_report=H["report"],assembly=H["assembly"],after_locator_projection=after_map,expected_frozen_result=pin(cb["records/STATIC_SOURCE_INDEX.json"]if a.phase=="compose"else rb["records/STATIC_SOURCE_INDEX.json"]),all110_output_content_equals_frozen_source=True,source_proofs_fully_read=proofs,all_original64_14_passed=True,original_native_ssa_limit=2047)
  for path,b in watched.items():need(read(path)==b,"all supplied package/control inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  R.update(status=cfg["phase_statuses"][a.phase],invocation=invocation,all_inputs_unchanged=True,all_fixed_inputs={p:pin(b)for p,b in watched.items()},source_executed=a.phase!="prepare",declared_resource_profile=cfg["phase_resources"][a.phase])
 except BaseException as e:R.update(status="FAIL_PORTABLE_HALF_RELEASE_PHASE",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema="r47.portable-combined-half-release.phase-handoff.v1",status=R["status"],phase=a.phase,report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),controls_root=R.get("controls_root"),original_source_report=R.get("original_source_report"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
 print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]==cfg["phase_statuses"][a.phase]else 1
if __name__=="__main__":raise SystemExit(main())
