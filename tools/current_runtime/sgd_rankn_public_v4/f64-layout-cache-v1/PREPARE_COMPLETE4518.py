#!/usr/bin/env python3
"""Apply six private v4 sorting functions to the exact complete current4512 package.
Source-only preparation; original builder, 14 caps, interfaces, and model budgets.
"""
import argparse,copy,gc,hashlib,importlib.util,json,os,re,resource,signal,stat,sys,time,traceback,zipfile
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def obj(b):return json.loads(b,object_pairs_hook=unique)
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular file "+str(p))
 return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p,w=None):
 before=identity(p);b=p.read_bytes();need(identity(p)==before,"stable whole input")
 if w:
  actual=pin(b)
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(actual[k]==w[k],"fixed input "+str(p)+" "+k)
 return b,before
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 x,physical=read(p);need(x==b,"whole saved readback");return dict(**pin(b),physical=physical)
def once(b,old,new,label):
 need(b.count(old)==1,"unique full edit "+label);return b.replace(old,new)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("inputs","parent-package","controls","original-runtime","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.monotonic();cpu=time.process_time()
 a.output.mkdir(parents=True,exist_ok=False);D=a.output/"evidence";D.mkdir();PK=a.output/"package"
 report=dict(schema="heptatorch.rankn.f64-layout-cache.complete-package.v1",status="FAIL",compiler_executed=False,native_executed=False,source_VM_executed=False,Torch_executed=False,Core_gate_grant_issued=False,full_SOURCE_admission=False,runtime_qualified=False,full_Owner_qualification=False)
 try:
  iraw,iphys=read(a.inputs);need(hashlib.sha256(iraw).hexdigest()==a.inputs_sha256,"fixed prepared inputs");I=obj(iraw);report["inputs"]=pin(iraw);report["controller"]=pin(Path(__file__).read_bytes())
  pr,pphys=read(a.parent_package/"PROFILE.json",I["parent_profile"]);P=obj(pr)
  br,bphys=read(a.parent_package/P["builder"]["path"],I["builder"])
  spec=importlib.util.spec_from_file_location("original_complete_source_builder",a.parent_package/P["builder"]["path"]);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
  need(B.LIMITS==P["original14_limits"]==I["original14_limits"],"entire original14 limits")
  rp="source82/tools/current_runtime/source/runtime.hepta";up="source82/tools/current_runtime/source/units/scan3920v1_24.hepta";mp=P["source_manifest"]
  rb,rphys=read(a.parent_package/rp,I["source_inputs"]["parent_runtime"]);ub,uphys=read(a.parent_package/up,P["files"][up]);mb,mphys=read(a.parent_package/mp,P["files"][mp]);M0=obj(mb)
  parsed=B.parse_source(rb);need(parsed["functions"]==4512,"exact parent4512")
  for name,row in I["source_inputs"]["original_functions"].items():need(parsed["definitions"].get(name)==row["source"].encode(),"whole unchanged shared function "+name)
  for name,row in I["metadata"]["functions"].items():need(parsed["definitions"].get(name)==row["source"].encode(),"whole metadata helper "+name)
  changes=[];nr=rb
  for name,new in I["candidate"]["callers"].items():
   old=I["source_inputs"]["v4_callers"][name]["source"].encode();new=new.encode()
   need(parsed["definitions"].get(name)==old,"complete original v4 caller")
   nr=once(nr,old,new,name);changes.append(dict(function=name,full_before=old.decode(),full_after=new.decode()))
  extra=I["candidate"]["functions"];need(len(extra)==6 and not(set(extra)&set(parsed["definitions"])),"six genuinely new private names")
  append=b"".join(t.encode()for t in extra.values());nr+=append
  np=B.parse_source(nr);need(np["functions"]==4518,"complete candidate4518")
  modified=set(I["candidate"]["callers"]);need(len(modified)==2,"exact two changed v4 functions")
  for name,body in parsed["definitions"].items():
   if name not in modified:need(np["definitions"][name]==body,"all4510 other complete bodies unchanged")
  inverse=nr[:-len(append)]
  for row in reversed(changes):inverse=once(inverse,row["full_after"].encode(),row["full_before"].encode(),"runtime inverse "+row["function"])
  need(inverse==rb,"entire runtime forward/inverse")
  pu=B.parse_source(ub,unit=True);nu=ub
  for row in changes:nu=once(nu,row["full_before"].encode(),row["full_after"].encode(),"unit "+row["function"])
  old_exports=("exports("+",".join(pu["exports"])+")\n").encode();new_exports=("exports("+",".join(pu["exports"]+list(extra))+")\n").encode();nu=once(nu,old_exports,new_exports,"complete unit exports")
  header_end=nu.index(b"\n",nu.index(b"exports("))+1
  needed=set()
  for body in extra.values():needed.update(x.decode()for x in B.CALL.findall(body.encode()))
  imports=sorted(needed-set(pu["signatures"])-set(extra))
  declarations=b""
  for name in imports:
   body=np["definitions"].get(name);need(body is not None,"real original callee body")
   first=body.split(b"\n",1)[0];external=re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)$",b"external()",first)+b"\n"
   need(external!=first+b"\n","one real import declaration");declarations+=external
  nu=nu[:header_end]+declarations+nu[header_end:]+append
  new_unit=B.parse_source(nu,unit=True);need(new_unit["functions"]==90 and set(new_unit["exports"])==set(new_unit["definitions"]),"all90 full unit bodies")
  unit_inverse=nu[:-len(append)];unit_inverse=once(unit_inverse,declarations,b"","new import inverse")if declarations else unit_inverse;unit_inverse=once(unit_inverse,new_exports,old_exports,"export inverse")
  for row in reversed(changes):unit_inverse=once(unit_inverse,row["full_after"].encode(),row["full_before"].encode(),"unit inverse")
  need(unit_inverse==ub,"entire unit inverse")
  M1=copy.deepcopy(M0);M1["name"]="rankn-sgd-v4-f64-layout-cache-v1";M1["runtime"].update(sha256=pin(nr)["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
  hit=[x for x in M1["units"]if x["name"]=="scan3920v1_24"];need(len(hit)==1,"one original unit24");hit[0]["sha256"]=pin(nu)["sha256"];nm=enc(M1)
  NP=copy.deepcopy(P);NP["name"]=M1["name"];NP["source_counts"]={**{k:np[k]for k in("functions","blocks","instructions")},"units_planned":64}
  need(NP["expected_native_sha256"]is None and "expected_native_sha256"not in M1,"no parent native identity inherited")
  for path,data in((rp,nr),(up,nu),(mp,nm)):NP["files"][path]=dict(bytes=len(data),sha256=pin(data)["sha256"])
  NP["source_derivation"]=dict(schema="heptatorch.rankn-sgd.v4-only-f64-layout-cache.source.v1",parent_profile=pin(pr),parent_source_derivation=P["source_derivation"],changed_source_members=[rp,up,mp],changed_existing_functions=sorted(modified),new_functions=list(extra),unchanged_parent_function_bodies=4510,complete_core_population=4518,original14_limits_unchanged=True,old_public_versions_preserved=[1,2,3],private_version4_only=True,all_shared_sort_functions_unchanged=True,metadata_whole_read_only_closure=list(I["metadata"]["functions"]),metadata_bounds_and_Owner_alias_separation_are_required_preconditions=True,whole_Owner_preconditions_proven=False,native_qualification=None,parent_native_qualification_inherited=False,full_SOURCE_admission=False,Core_gate_grant_issued=False)
  npr=enc(NP)
  revp=copy.deepcopy(NP);revp["name"]=P["name"];revp["source_counts"]=P["source_counts"];revp["source_derivation"]=P["source_derivation"]
  for path in(rp,up,mp):revp["files"][path]=P["files"][path]
  need(enc(revp)==pr,"whole profile inverse")
  revm=copy.deepcopy(M1);revm["name"]=M0["name"];revm["runtime"]=M0["runtime"];revm["units"]=M0["units"];need(enc(revm)==mb,"whole manifest inverse")
  expected=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]};need(len(expected)==113,"entire original113 set")
  actual={p.relative_to(a.parent_package).as_posix()for p in a.parent_package.rglob("*")if p.is_file()};need(actual==expected,"actual physical parent113 exact population")
  changed={rp:nr,up:nu,mp:nm,"PROFILE.json":npr};census=[]
  for path in sorted(expected):
   w=I["parent_profile"]if path=="PROFILE.json"else P["builder"]if path==P["builder"]["path"]else P["stack_inspector"]if path==P["stack_inspector"]["path"]else P["files"][path]
   raw,physical=read(a.parent_package/path,w);body=changed.get(path,raw);out=save(PK/path,body)
   census.append(dict(path=path,parent=pin(raw),candidate=pin(body),parent_physical_before=physical,parent_physical_after=identity(a.parent_package/path),candidate_physical=out["physical"],changed=raw!=body))
  need(sum(x["changed"]for x in census)==4 and len(census)==113,"exact four changes among113")
  del parsed,np,pu,new_unit,inverse,unit_inverse,rb,ub;gc.collect()
  bindings={}
  def bind(path,sha=None):
   raw,physical=read(path);need(sha is None or pin(raw)["sha256"]==sha,"original builder binding");bindings[path.relative_to(PK).as_posix()]=dict(**pin(raw),physical=physical);return raw
  whole,units,summary=B.check_sources(M1,PK/"source82/tools/current_runtime/source",bind)
  need(whole==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4518,"full original64 complete source check")
  worker,worker_phys=read(a.controls/"CHECK_PUBLIC.v9.py",I["original_controls"]["observer"])
  old_line=b'NEW=(15774103,"2537c6e86d926061fdab3fa99d53d68c02876071da38cd4476beee4076be44ad")'
  new_line=('NEW=('+str(len(nr))+',"'+pin(nr)["sha256"]+'")').encode()
  new_worker=once(worker,old_line,new_line,"observer exact source pin")
  new_worker=once(new_worker,b"candidate=source(newraw,4512)",b"candidate=source(newraw,4518)","observer exact source population")
  worker_inverse=once(new_worker,new_line,old_line,"observer pin inverse");worker_inverse=once(worker_inverse,b"candidate=source(newraw,4518)",b"candidate=source(newraw,4512)","observer population inverse")
  need(worker_inverse==worker,"entire observer inverse; all frames/limits unchanged")
  save(D/"CHECK_PUBLIC.v10.py",new_worker)
  for role,name in(("vm","ORIGINAL_SOURCE_VM.py"),("cases","CASES.json"),("launcher","RUN_STAGE.py")):read(a.controls/name,I["original_controls"][role])
  oldsource,oldphysical=read(a.original_runtime,I["original_runtime"])
  requests=[]
  for case in range(28):
   case_root=a.output/"cases"/("case-"+str(case).zfill(2))
   q=dict(schema="heptatorch.public61130.rankn-v4.source-stage.request.v1",stage="PREPARED_f64_layout_cache4518_case"+str(case)+"_fresh_physical_identity",worker=dict(path=str(D/"CHECK_PUBLIC.v10.py"),bytes=len(new_worker),sha256=pin(new_worker)["sha256"]),arguments=["--original",str(a.original_runtime),"--candidate",str(PK/rp),"--vm",str(a.controls/"ORIGINAL_SOURCE_VM.py"),"--cases",str(a.controls/"CASES.json"),"--case",str(case),"--output",str(case_root/"result")],limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),native_executed=False,Torch_executed=False)
   qraw=enc(q);save(D/"requests"/("case-"+str(case).zfill(2)+".json"),qraw);requests.append(dict(case=case,request=pin(qraw),dispatched=False))
  relations=dict(schema="heptatorch.rankn.f64-layout-cache.complete-inverses.v1",runtime=dict(parent=I["source_inputs"]["parent_runtime"],candidate=pin(nr),changes=changes,appended_functions=extra,whole_inverse_equal=True),unit=dict(full_before=(a.parent_package/up).read_text(),full_after=nu.decode(),added_imports=imports,added_declarations=declarations.decode(),whole_inverse_equal=True),manifest=dict(full_before=mb.decode(),full_after=nm.decode(),whole_inverse_equal=True),profile=dict(full_before=pr.decode(),full_after=npr.decode(),whole_inverse_equal=True),observer=dict(full_before=worker.decode(),full_after=new_worker.decode(),edits=[dict(before=old_line.decode(),after=new_line.decode()),dict(before="candidate=source(newraw,4512)",after="candidate=source(newraw,4518)")],whole_inverse_equal=True))
  save(D/"COMPLETE_SOURCE_AND_CONTROL_INVERSES.json",enc(relations));save(D/"ALL113_BINDINGS.json",enc(census));save(D/"ALL28_PREPARED_REQUESTS.json",enc(requests))
  zpath=D/"complete-package.zip"
  with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for path in sorted(expected):z.writestr(path,(PK/path).read_bytes())
  with zipfile.ZipFile(zpath)as z:
   need(z.namelist()==sorted(expected),"complete113 ZIP inventory")
   for row in census:need(pin(z.read(row["path"]))==row["candidate"],"complete member CRC/SHA/Git/EOF")
  need(identity(a.inputs)==iphys and identity(a.parent_package/"PROFILE.json")==pphys and identity(a.parent_package/rp)==rphys and identity(a.parent_package/up)==uphys and identity(a.parent_package/mp)==mphys and identity(a.parent_package/P["builder"]["path"])==bphys and identity(a.controls/"CHECK_PUBLIC.v9.py")==worker_phys and identity(a.original_runtime)==oldphysical,"all source inputs physically stable")
  report.update(parent_profile=pin(pr),candidate_profile=pin(npr),source=pin(nr),unit24=pin(nu),source_summary=summary,original14_limits=B.LIMITS,all64_source_bindings=bindings,all113_file_count=113,unchanged_complete_files=109,all4510_unchanged_bodies=True,whole_six_shared_sort_functions_unchanged=True,complete11_metadata_closure_bound=True,actual_unit24_imports_added=imports,original_observer=pin(worker),candidate_observer=pin(new_worker),original_source=pin(oldsource),complete_package_zip=pin(zpath.read_bytes()))
  need(time.process_time()-cpu<=10 and time.monotonic()-start<=15,"actual original source10CPU15wall")
  report["status"]="PASS_COMPLETE4518_PACKAGE_AND_ORIGINAL64_SOURCE_CHECK_ONLY"
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,python=sys.version,executable=sys.executable,argv=sys.argv,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
 raw=enc(report);save(D/"REPORT.json",raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],failure=report.get("failure"),report=pin(raw)),sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
