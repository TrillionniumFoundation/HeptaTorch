#!/usr/bin/env python3
"""Exact af72 to guarded-address profile, retaining the complete original64 source gates."""
import argparse,copy,gc,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zipfile
from pathlib import Path
PARENT_PROFILE={"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
UNIT="source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
HELPER="r56_sgd_rankn_guarded_metadata_address_v5"
PERM="r56_sgd_rankn_shared_cached_permutation_v4"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"whole regular physical input")
 return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p,w=None):
 before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable complete read")
 if w:
  actual=pin(b)
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(actual[k]==w[k],"whole fixed input "+str(p)+" "+k)
 return b,before
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole saved bytes");return {**pin(b),"physical":physical(p)}
def module(name,path,expected):
 raw,_=read(path,expected);m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m,raw
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("package","source","cache","abi","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),"new whole package identity")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True);E=a.output/"evidence";E.mkdir();PK=a.output/"package";phases=[];report={"status":"FAIL","native_executed":False,"source_VM_executed":False,"runtime_qualification":False,"full_SOURCE_admission":None,"Core":False,"parent_qualification_inherited":False}
 def phase(name):
  row={"name":name,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start};phases.append(row)
  with (E/"PHASE_TIMINGS.jsonl").open("ab")as f:f.write(enc(row));f.flush();os.fsync(f.fileno())
 try:
  pr,_=read(a.package/"PROFILE.json",PARENT_PROFILE);P=json.loads(pr);need(enc(P)==pr,"complete original profile literal")
  B,br=module("_original_complete64_builder",a.package/P["builder"]["path"],P["builder"])
  need(B.LIMITS==P["original14_limits"]and len(B.LIMITS)==14,"all original14 limits unchanged")
  cache_mod,cache_raw=module("_original_exact_parse_cache",a.cache,{"bytes":4020,"sha256":"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"})
  cache=cache_mod.AggregateParseCache(br,B.LIMITS);cache.install(B,br,"guarded-address-parent-and-candidate")
  ABI,abi_raw=module("_original_exact_ABI_encoder",a.abi,{"bytes":2122,"sha256":"c283f5a874e44f3b897400905c7f28b1cdf821562c40472e9d7b39660564a297"})
  rb,_=read(a.package/RUNTIME,P["files"][RUNTIME]);ub,_=read(a.package/UNIT,P["files"][UNIT]);mp=P["source_manifest"];mb,_=read(a.package/mp,P["files"][mp]);M0=json.loads(mb)
  need(pin(rb)["sha256"]=="af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129"and pin(ub)["sha256"]=="cade81a31579ccba933bfbb683644353cec00d339dc366e7a36aad2793f10e1a","actual af72 exact whole source")
  rel_raw,_=read(a.source/"COMPLETE_SOURCE_RELATION.json",{"bytes":41139,"sha256":"981c779061352afaf4877133c7835501172e0c6675be8101a874f61e912dbb95"});relation=json.loads(rel_raw)
  nr,_=read(a.source/"runtime.hepta",relation["new_runtime"]);nu,_=read(a.source/"unit24.hepta",relation["new_unit"])
  need(rb.decode().count(relation["before_function"])==1 and rb.decode().replace(relation["before_function"],relation["after_function"])+relation["new_helper"]+"\n"==nr.decode(),"whole runtime exact forward")
  need(nr.decode().removesuffix(relation["new_helper"]+"\n").replace(relation["after_function"],relation["before_function"])==rb.decode(),"whole runtime exact inverse")
  back=nu.decode().removesuffix(relation["new_helper"]+"\n").replace(relation["new_existing_provider_import"],"",1).replace(relation["new_exports"],relation["old_exports"],1).replace(relation["after_function"],relation["before_function"])
  need(back==ub.decode(),"whole unit/export/import inverse")
  before_bindings={}
  def parent_bind(path,sha=None):
   raw,ph=read(path);identity=pin(raw);need(sha is None or identity["sha256"]==sha,"complete parent64 binding")
   before_bindings[path.relative_to(a.package).as_posix()]={**identity,"physical":ph};return raw
  whole,units,oldsummary=B.check_sources(M0,a.package/"source82/tools/current_runtime/source",parent_bind)
  need(whole==rb and len(units)==64 and oldsummary["complete_core_bodies_matched"]==4524,"all original complete64 parent gates")
  del whole,units;gc.collect();phase("parent_original64")
  old=B.parse_source(rb);new=B.parse_source(nr);ou=B.parse_source(ub,unit=True);nn=B.parse_source(nu,unit=True)
  need(old["functions"]==4524 and new["functions"]==4525 and set(new["definitions"])==set(old["definitions"])|{HELPER},"complete populations")
  need(all(new["definitions"][n]==b for n,b in old["definitions"].items()if n!=PERM),"all4523 other complete bodies unchanged")
  need(all(old["signatures"][n]==new["signatures"][n]for n in old["signatures"]),"all4524 full original ABIs exact")
  need(set(nn["exports"])==set(ou["exports"])|{HELPER}and set(nn["imports"])==set(ou["imports"])|{"object_address"},"only new helper export and original provider import")
  need(all(ou["signatures"][n]==nn["signatures"][n]for n in ou["signatures"]),"all185 original unit declaration ABIs exact")
  abi_bytes,abi_stats=ABI.encode_all_retained(old["signatures"],new["signatures"],sorted(old["signatures"]))
  save(E/"ALL4524_RETAINED_ABI.json",abi_bytes)
  M1=copy.deepcopy(M0);M1["name"]="current4525-sgd-guarded-metadata-address-v1"
  M1["runtime"]={**M1["runtime"],"sha256":pin(nr)["sha256"],**{k:new[k]for k in("functions","blocks","instructions")}}
  affected=[x for x in M1["units"]if x["name"]=="scan3920v1_24"];need(len(affected)==1 and "expected_object_sha256"not in affected[0],"one source unit no inherited object pin");affected[0]["sha256"]=pin(nu)["sha256"];nm=enc(M1)
  NP=copy.deepcopy(P);NP["name"]=M1["name"];need(NP["expected_native_sha256"]is None,"no inherited native image")
  for name,b in((RUNTIME,nr),(UNIT,nu),(mp,nm)):NP["files"][name]={"bytes":len(b),"sha256":pin(b)["sha256"]}
  NP["source_counts"]={**{k:new[k]for k in("functions","blocks","instructions")},"units_planned":64}
  NP["source_derivation"]={"schema":"heptatorch.sgd-guarded-metadata-address.profile.v1","parent_profile":pin(pr),"parent_runtime":pin(rb),"parent_source_derivation":P["source_derivation"],"changed_function":PERM,"new_helper":HELPER,"complete_source_relation":pin(rel_raw),"all_original4524_ABIs_preserved":True,"other4523_complete_bodies_unchanged":True,"all_original14_limits_unchanged":True,"whole_Owner_preconditions_proven":False,"full_SOURCE_admission":None,"runtime_qualification":False,"native_qualification":None,"parent_native_qualification_inherited":False,"generic_export_independently_qualified":False,"Core":False}
  npr=enc(NP);reversed_profile=copy.deepcopy(NP)
  for name in("name","source_counts","source_derivation"):reversed_profile[name]=P[name]
  for name in(RUNTIME,UNIT,mp):reversed_profile["files"][name]=P["files"][name]
  need(enc(reversed_profile)==pr,"whole complete profile inverse")
  reverse_manifest=copy.deepcopy(M1)
  for name in("name","runtime","units"):reverse_manifest[name]=M0[name]
  need(enc(reverse_manifest)==mb,"whole complete manifest inverse")
  counts=NP["source_counts"];phase("full_body_ABI_and_profile_relation")
  expected=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]}
  need(len(expected)==113 and {p.relative_to(a.package).as_posix()for p in a.package.rglob("*")if p.is_file()}==expected,"complete113 inventory")
  changed={RUNTIME:nr,UNIT:nu,mp:nm,"PROFILE.json":npr};census=[]
  for name in sorted(expected):
   wanted=PARENT_PROFILE if name=="PROFILE.json"else P["builder"]if name==P["builder"]["path"]else P["stack_inspector"]if name==P["stack_inspector"]["path"]else P["files"][name]
   raw,ph=read(a.package/name,wanted);data=changed.get(name,raw);outpin=save(PK/name,data)
   census.append({"path":name,"before":pin(raw),"after":pin(data),"changed":raw!=data,"original_physical":ph,"new_physical":outpin["physical"]})
  need(sum(row["changed"]for row in census)==4,"only runtime unit24 manifest profile change")
  phase("all113_saved_and_whole_read")
  del old,new,ou,nn;gc.collect()
  after_bindings={}
  def candidate_bind(path,sha=None):
   raw,ph=read(path);identity=pin(raw);need(sha is None or identity["sha256"]==sha,"complete candidate64 binding")
   after_bindings[path.relative_to(PK).as_posix()]={**identity,"physical":ph};return raw
  whole,units,summary=B.check_sources(M1,PK/"source82/tools/current_runtime/source",candidate_bind)
  need(whole==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4525,"all complete original64 candidate gates")
  provider=[(entry["name"],unit["definitions"]["object_address"])for entry,raw,unit in units if "object_address"in unit["definitions"]]
  need(len(provider)==1,"whole single original object_address provider")
  need(all(HELPER not in unit["imports"]for entry,raw,unit in units if entry["name"]!="scan3920v1_24"),"no new cross-unit helper caller")
  phase("candidate_original64_and_complete_provider")
  full_relation={"source_relation":relation,"manifest":{"full_before":mb.decode(),"full_after":nm.decode(),"whole_inverse":True},"profile":{"full_before":pr.decode(),"full_after":npr.decode(),"whole_inverse":True},"unit":{"full_before":ub.decode(),"full_after":nu.decode(),"whole_inverse":True},"builder":pin(br),"all_original14_limits":B.LIMITS,"all4524_ABIs_retained":True,"all185_unit_declaration_ABIs_retained":True,"object_address_provider":{"unit":provider[0][0],"whole_body":provider[0][1].decode()},"complete_new_helper_exports":1,"native_qualification_inherited":False}
  save(E/"COMPLETE_SOURCE_PROFILE_INVERSES.json",enc(full_relation));save(E/"ALL113_BINDINGS.json",enc(census))
  zpath=E/"complete-package.zip"
  with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   for name in sorted(expected):z.writestr(name,(PK/name).read_bytes())
  with zipfile.ZipFile(zpath)as z:
   need(z.namelist()==sorted(expected),"whole113 unique ZIP inventory")
   for row in census:need(pin(z.read(row["path"]))==row["after"],"all113 ZIP whole CRC/SHA/Git/EOF")
  for row in census:need(physical(a.package/row["path"])==row["original_physical"],"complete parent physical identity final recheck")
  phase("full113_ZIP_CRC_and_original_final_physical_recheck")
  report.update(status="PASS_COMPLETE113_GUARDED_METADATA_ADDRESS_ORIGINAL64_SOURCE_GATES",parent_profile=pin(pr),candidate_profile=pin(npr),runtime=pin(nr),unit=pin(nu),source_counts=counts,original14_limits=B.LIMITS,all113=census,unchanged_files=109,before_original64=oldsummary,after_original64=summary,before_original64_bindings=before_bindings,after_original64_bindings=after_bindings,complete_package_zip=pin(zpath.read_bytes()),complete_source_profile_inverses=pin((E/"COMPLETE_SOURCE_PROFILE_INVERSES.json").read_bytes()),complete_retained_ABI=pin(abi_bytes),ABI_serializer_stats=abi_stats,aggregate_cache=cache.snapshot(),all4524_original_ABIs_preserved=True,all185_unit_declarations_preserved=True)
  need(time.process_time()-cpu<=10 and time.monotonic()-start<=15,"actual original complete-source10CPU15wall")
 except BaseException:report.update(status="FAIL_COMPLETE113_GUARDED_METADATA_ADDRESS_SOURCE",error=traceback.format_exc())
 report.update(phases=phases,CPU_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start,limits={"CPU":resource.getrlimit(resource.RLIMIT_CPU),"AS":resource.getrlimit(resource.RLIMIT_AS),"nice":os.nice(0),"wall":15},maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 raw=enc(report);save(E/"REPORT.json",raw);print(json.dumps({"status":report["status"],"report":pin(raw),"CPU_seconds":report["CPU_seconds"],"elapsed_seconds":report["elapsed_seconds"],"error":report.get("error"),"runtime":report.get("runtime")},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
