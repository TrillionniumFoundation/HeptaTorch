#!/usr/bin/env python3
"""Construct the same scoped graph admission on exact940, preserving its two complete view/seed repairs."""
import argparse,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
PARENT_RUNTIME={"bytes":16433051,"sha256":"9405176fc48843ef2d06a3f4b34c2f1e850c59c59f3a5cc70410b64eae24035e"}
PARENT_PROFILE={"bytes":40426,"sha256":"edc242208f41b2f494b591bff8c510a6b76426d45dca135715a217c8103093ba"}
PARENT_ENTRY={"bytes":11421,"sha256":"5ff5ce9e91f6891329d537d35c81ee7ed8b06bcae28837e94b4247845044d07a"}
PATCH_PIN={"bytes":276458,"sha256":"09a4b8bd3db360190ee03167e7cc20826fcad47d37220e16a9e40dbd44400c3d"}
RELATIVE_RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
PREFIX="source82/tools/current_runtime/source/"
NEW="native_half_clone_owned_graph_admit_r70_v1"
CHANGED=("native_f32_owned_graph_query_r46_v1","native_f32_graph_lease_r46_v1","native_f32_graph_external_owner_r46_v1")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def smallpin(raw):return {k:pin(raw)[k]for k in("bytes","sha256")}
def dump(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and not path.is_symlink(),"ordinary singly linked input")
 raw=path.read_bytes();after=path.lstat();need(before==after,"physical input changed")
 if expected is not None:need(smallpin(raw)=={k:expected[k]for k in("bytes","sha256")},"fixed input pin: "+str(path))
 return raw
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as h:need(h.write(raw)==len(raw),"complete write")
 os.chmod(path,mode);need(path.read_bytes()==raw,"complete write/readback")
def module(raw,path):
 m=types.ModuleType("_frozen_complete_source");m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def body_map(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",raw,re.M))
 return {m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))]for i,m in enumerate(ms)}
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for k in("package","entry","patch","output"):parser.add_argument("--"+k,type=Path,required=True)
 a=parser.parse_args();need(not a.output.exists(),"fresh independent output")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 started=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True)
 report={"schema":"heptatorch.lowp-clone-public-gradfn.complete113-construction-on940.v2","status":"RUNNING","limits":{"cpu_seconds":60,"wall_seconds":90,"address_space_bytes":2147483648},"native_execution":False,"model_execution":False,"torch_execution":False,"runtime_qualified":False}
 try:
  control=read(Path(__file__));patch_raw=read(a.patch,PATCH_PIN);patch=json.loads(patch_raw);entry_raw=read(a.entry,PARENT_ENTRY);profile_raw=read(a.package/"PROFILE.json",PARENT_PROFILE)
  E=module(entry_raw,a.entry);C=E.load(a.package);oldcheck=E.check(C);B=C["builder"]
  old={k:v for k,v in C["data"].items()};need(len(old)==113,"exact113 parent")
  need(smallpin(old[RELATIVE_RUNTIME])==PARENT_RUNTIME==patch["parent_runtime"],"exact940 runtime and patch parent")
  need(tuple(x["name"]for x in patch["changes"])==CHANGED,"only three old bodies")
  need(len(patch["new_functions"])==1 and patch["new_functions"][0]["name"]==NEW,"one private helper")
  oldf=body_map(old[RELATIVE_RUNTIME]);need(len(oldf)==4726,"parent population")
  new=dict(old);runtime=old[RELATIVE_RUNTIME];reverse_edits=[]
  for x in patch["changes"]:
   before=x["before"].encode();after=x["after"].encode()
   need(oldf[x["name"]]==before and pin(before)==x["before_pin"]and pin(after)==x["after_pin"],"complete old/new body pins")
   need(before.splitlines()[0]==after.splitlines()[0],"public/private ABI and entry unchanged")
   computed=before
   for edit in x["edits"]:
    oldline=edit["before"].encode();newline=edit["after"].encode()
    need(computed.count(oldline)==1,"unique complete original callee line")
    need(oldline.replace(b"native_half_complex_owned_graph_type_admit_r47_v1",NEW.encode())==newline,"only scoped callee identity changed")
    computed=computed.replace(oldline,newline,1)
   need(computed==after,"complete callee-only forward inverse")
   computed=after
   for edit in reversed(x["edits"]):computed=computed.replace(edit["after"].encode(),edit["before"].encode(),1)
   need(computed==before,"complete callee-only backward inverse")
   need(runtime.count(before)==1,"runtime exact full body occurrence")
   runtime=runtime.replace(before,after,1);reverse_edits.append(x)
  helper=patch["new_functions"][0]["body"].encode();need(pin(helper)==patch["new_functions"][0]["pin"]and NEW not in oldf,"new full helper")
  runtime+=helper;nf=body_map(runtime);need(list(nf)==list(oldf)+[NEW],"old function order and one append")
  need(all(nf[n]==body for n,body in oldf.items()if n not in CHANGED),"all4723 other old bodies")
  protected={n:{"before":pin(oldf[n]),"after":pin(nf[n]),"whole_body_equal":oldf[n]==nf[n]}for n in patch["composition"]["protected_parent_repairs"]}
  need(all(x["whole_body_equal"]for x in protected.values()),"both complete940 view/seed repairs preserved")
  inverse_runtime=runtime[:-len(helper)]
  for x in reversed(reverse_edits):inverse_runtime=inverse_runtime.replace(x["after"].encode(),x["before"].encode(),1)
  need(inverse_runtime==old[RELATIVE_RUNTIME],"entire runtime inverse")
  new[RELATIVE_RUNTIME]=runtime;parsed_runtime=B.parse_source(runtime)
  unit_changes=[];manifest_path=C["profile"]["source_manifest"];manifest=json.loads(old[manifest_path])
  for u in manifest["units"]:
   rel=PREFIX+u["path"];before=old[rel];q=B.parse_source(before,unit=True);after=before
   for x in reverse_edits:
    if x["name"] in q["definitions"]:
     need(q["definitions"][x["name"]]==x["before"].encode(),"unit exact old body")
     after=after.replace(x["before"].encode(),x["after"].encode(),1)
   if u["name"]==patch["new_functions"][0]["placement"]:
    lines=after.splitlines(keepends=True);need(lines[1].startswith(b"exports(")and lines[1].endswith(b")\n"),"original exports envelope")
    lines[1]=lines[1][:-2]+b","+NEW.encode()+b")\n";after=b"".join(lines)+helper
   if after!=before:
    defs=body_map(after)
    actual_defined=set(re.findall(rb"^fn ([A-Za-z0-9_]+)\([^\n]* entry\(",after,re.M))
    declared=set(re.findall(rb"^fn ([A-Za-z0-9_]+)\(",after,re.M))
    used=set(re.findall(rb'\{"function":"([^"]+)"\}',after))
    missing=sorted(used-declared);external_lines=[]
    for n in missing:
     name=n.decode();need(name in nf,"new call provider")
     header=nf[name].splitlines(keepends=True)[0]
     external=re.sub(rb"entry\([A-Za-z0-9_]+\)\n$",b"external()\n",header)
     need(external!=header,"exact complete provider external ABI")
     external_lines.append(external)
    if external_lines:
     lines=after.splitlines(keepends=True);after=b"".join(lines[:2])+b"".join(external_lines)+b"".join(lines[2:])
    nq=B.parse_source(after,unit=True)
    need(set(nq["imports"])==set(q["imports"])|{x.decode()for x in missing},"only new missing external declarations")
    need(all(nq["signatures"][n]==s for n,s in q["signatures"].items()),"all prior unit signatures")
    expected_exports=q["exports"]+([NEW]if u["name"]==patch["new_functions"][0]["placement"]else[])
    need(nq["exports"]==expected_exports,"old export order plus private helper only")
    undo=after
    for ext in external_lines:need(undo.count(ext)==1,"unique inserted external");undo=undo.replace(ext,b"",1)
    if u["name"]==patch["new_functions"][0]["placement"]:
     need(undo.endswith(helper),"helper trailing");undo=undo[:-len(helper)]
     lines=undo.splitlines(keepends=True);lines[1]=lines[1].replace(b","+NEW.encode()+b")\n",b")\n");undo=b"".join(lines)
    for x in reversed(reverse_edits):
     if x["name"]in q["definitions"]:undo=undo.replace(x["after"].encode(),x["before"].encode(),1)
    need(undo==before,"complete unit inverse")
    new[rel]=after;u["sha256"]=pin(after)["sha256"]
    if "expected_object_sha256"in u:del u["expected_object_sha256"]
    unit_changes.append({"unit":u["name"],"path":rel,"before":before.decode(),"after":after.decode(),"before_pin":pin(before),"after_pin":pin(after),"new_externals":[x.decode()for x in external_lines],"all_prior_signatures_equal":True,"complete_inverse_passed":True})
  need({x["unit"]for x in unit_changes}=={"scan3920v1_27","normalization_cast_low_r46_v1"},"exact two changed units")
  manifest["name"]="current4727-half-clone-owned-public-gradfn-on940-v2"
  manifest["runtime"].update(sha256=pin(runtime)["sha256"],**{k:parsed_runtime[k]for k in("functions","blocks","instructions")})
  if "expected_native_sha256"in manifest:del manifest["expected_native_sha256"]
  new[manifest_path]=dump(manifest)
  profile=json.loads(profile_raw);profile["name"]=manifest["name"];profile["expected_native_sha256"]=None
  profile["source_counts"]={k:parsed_runtime[k]for k in("functions","blocks","instructions")};profile["source_counts"]["units_planned"]=64
  profile["source_derivation"]={"schema":"heptatorch.lowp-clone-public-gradfn.source-derivation-on940.v2","parent_profile":smallpin(profile_raw),"parent_runtime":PARENT_RUNTIME,"parent_source_derivation":profile.get("source_derivation"),"generator":pin(control),"patch":pin(patch_raw),"changed_original_functions":list(CHANGED),"added_private_functions":[NEW],"changed_units":[x["unit"]for x in unit_changes],"all4723_other_original_bodies_unchanged":True,"all62_other_units_unchanged":True,"all_prior_ABI_imports_exports_unchanged":True,"original14_limits_unchanged":True,"native_qualification_inherited":False,"scope":patch["scope"]}
  for rel in profile["files"]:profile["files"][rel]=smallpin(new[rel])
  new["PROFILE.json"]=dump(profile)
  need(profile["original14_limits"]==C["profile"]["original14_limits"]==B.LIMITS,"all14 caps unchanged")
  need(profile["builder"]==C["profile"]["builder"]and profile["toolchain"]==C["profile"]["toolchain"]and profile["stack_inspector"]==C["profile"]["stack_inspector"],"exact REL8 compiler/linker/builder/inspector")
  expected_line=b"EXPECTED_PROFILE = "+json.dumps(smallpin(new["PROFILE.json"]),separators=(",",":")).encode()+b"\n"
  newentry,n=re.subn(rb"^EXPECTED_PROFILE = [^\n]*\n",expected_line,entry_raw,flags=re.M);need(n==1,"one entry pin binding")
  oldline=re.search(rb"^EXPECTED_PROFILE = [^\n]*\n",entry_raw,re.M).group()
  need(newentry.replace(expected_line,oldline,1)==entry_raw,"complete ENTRY pin-only inverse")
  package=a.output/"package"
  for rel,body in sorted(new.items()):write(package/rel,body,stat.S_IMODE((a.package/rel).stat().st_mode))
  write(a.output/"ENTRY.py",newentry,0o644)
  need(set(x.relative_to(package).as_posix()for x in package.rglob("*")if x.is_file())==set(new),"complete113 output membership")
  need(all(read(package/rel)==body for rel,body in new.items()),"all113 actual output reread")
  def bind(path,expected=None):
   rel=path.relative_to(package).as_posix();raw=read(path)
   need(raw==new[rel]and(expected is None or pin(raw)["sha256"]==expected),"complete new source binding")
   return raw
  _,units,summary=B.check_sources(manifest,package/PREFIX,bind)
  need(all(summary[k]==v for k,v in profile["source_counts"].items()),"new original64 source summary")
  E.recheck(C)
  file_rows=[{"path":rel,"before":pin(old[rel]),"after":pin(new[rel]),"unchanged":old[rel]==new[rel]}for rel in sorted(old)]
  propagation=[]
  for rel in(manifest_path,"PROFILE.json"):
   propagation.append({"path":rel,"before":old[rel].decode(),"after":new[rel].decode(),"before_pin":pin(old[rel]),"after_pin":pin(new[rel])})
  relation={"schema":"heptatorch.lowp-clone-public-gradfn.complete-source-inverse-on940.v2","parent_package":str(a.package),"candidate_package":str(package),"all113":file_rows,"runtime":{"before":pin(old[RELATIVE_RUNTIME]),"after":pin(runtime),"changes":reverse_edits,"appended_helper":helper.decode(),"complete_actual_reverse_equal":True},"units":unit_changes,"metadata":propagation,"entry":{"before":entry_raw.decode(),"after":newentry.decode(),"before_pin":pin(entry_raw),"after_pin":pin(newentry),"only_expected_profile_line_changed":True},"all14_limits_unchanged":True,"all_old_headers_equal":True,"all_old_other_bodies_equal":True,"no_native_execution":True,"same_three_D29_before_bodies_verified_against940":True,"composition":patch["composition"],"protected940_repairs":protected}
  raw=dump(relation);write(a.output/"COMPLETE_SOURCE_INVERSE.json",raw)
  compressed=zlib.compress(raw,9);write(a.output/"COMPLETE_SOURCE_INVERSE.json.zlib",compressed);d=zlib.decompressobj();decoded=d.decompress(compressed)+d.flush();need(decoded==raw and d.eof and not d.unused_data and not d.unconsumed_tail,"complete inverse zlib EOF")
  write(a.output/"INDEX113.json",dump({"schema":"heptatorch.lowp-clone-public-gradfn.index113.v1","files":[{"path":rel,**pin(body)}for rel,body in sorted(new.items())],"entry":pin(newentry)}))
  report.update(status="PASS_COMPLETE113_CONSTRUCTION_AND_ORIGINAL64_SOURCE",runtime=pin(runtime),profile=pin(new["PROFILE.json"]),entry=pin(newentry),source=summary,files=113,source_files_unchanged=sum(x["unchanged"]for x in file_rows),changed_units=[{"unit":x["unit"],"before":x["before_pin"],"after":x["after_pin"],"new_externals":x["new_externals"]}for x in unit_changes],whole_original_parent_check=oldcheck,complete_relation=pin(raw),complete_relation_zlib=pin(compressed),all_inputs_unchanged=True,all_output_files_reread=True,all14_caps_unchanged=True,protected940_repairs=protected,same_three_D29_before_bodies_verified_against940=True,constructed_under_60CPU_90wall_2GiB=True,separate_10CPU_source_gate_qualified=False)
 except BaseException as exc:
  report.update(status="FAIL",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc());raise
 finally:
  report.update(cpu_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
  write(a.output/"REPORT.json",dump(report))
 print(json.dumps({k:report[k]for k in("status","runtime","profile","entry","source_files_unchanged","cpu_seconds","wall_seconds")},sort_keys=True))
if __name__=="__main__":main()
