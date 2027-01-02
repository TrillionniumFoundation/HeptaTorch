#!/usr/bin/env python3
"""Construct bounded Half/BF16 leaf-gradient audit admission on the frozen dc48 complete113 parent, retaining its F64 view-seed bridge."""
import argparse,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
PARENT_RUNTIME={"bytes":16428463,"sha256":"dc48e98f983949d8e3a25a4d311a8bd6898a54bd5eef4664a7f963668610874f"}
PARENT_PROFILE={"bytes":35622,"sha256":"15c17f7ca54115a3d7f8d8690bce724ab4effc504dfaaca9cc7d19b80d019b44"}
PARENT_ENTRY={"bytes":11421,"sha256":"78f35c11304beb84e43b63dc5254bf41427aa24cd1669d779f88b32c9992498b"}
PATCH_PIN={"bytes":35776,"sha256":"bde6d2fbdba5a20634d2bdc7c26eaae93af05dac0316772dfe40ee5a84b5f8e0"}
RELATIVE_RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
PREFIX="source82/tools/current_runtime/source/"
CHANGED=("halfclone2806_global_dtype_audit",)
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
 report={"schema":"heptatorch.lowp-contiguous.bound-leaf-on-dc48.complete113-construction.v1","status":"RUNNING","limits":{"cpu_seconds":60,"wall_seconds":90,"address_space_bytes":2147483648},"native_execution":False,"model_execution":False,"torch_execution":False,"runtime_qualified":False}
 try:
  control=read(Path(__file__));patch_raw=read(a.patch,PATCH_PIN);patch=json.loads(patch_raw);entry_raw=read(a.entry,PARENT_ENTRY);profile_raw=read(a.package/"PROFILE.json",PARENT_PROFILE)
  E=module(entry_raw,a.entry);C=E.load(a.package);oldcheck=E.check(C);B=C["builder"]
  old={k:v for k,v in C["data"].items()};need(len(old)==113,"exact113 parent")
  need(smallpin(old[RELATIVE_RUNTIME])==PARENT_RUNTIME,"exactdc48 runtime")
  need(tuple(x["name"]for x in patch["changes"])==CHANGED,"only one old global audit body")
  need(patch["new_functions"]==[],"no new functions")
  oldf=body_map(old[RELATIVE_RUNTIME]);need(len(oldf)==4726,"parent population")
  base4_raw=read(Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/result-v1/package")/RELATIVE_RUNTIME,{"bytes":16419917,"sha256":"4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533"})
  base4=body_map(base4_raw)
  bridge_names=("backward_command","seed64_f32_view_backward_v1","seed64_f32_view_checked_v1","seed64_f32_view_contribution_v1")
  contiguous_names=("native_half_cast_fill_audit_r47_v1","normalization_cast_maybe_direct_r46_v1","normalization_cast_backward_r46_v1","native_half_contiguous_view_graph_r70_v1")
  need(set(oldf)-set(base4)==set(bridge_names[1:])and not set(base4)-set(oldf),"exact three dc48 additions")
  need([n for n in base4 if oldf[n]!=base4[n]]==["backward_command"],"dc48 changes only its declared original backward body")
  need(all(oldf[n]==base4[n]for n in contiguous_names),"all four 4a contiguous bodies byte-identical in dc48")
  new=dict(old);runtime=old[RELATIVE_RUNTIME];reverse_edits=[]
  for x in patch["changes"]:
   before=x["before"].encode();after=x["after"].encode()
   need(oldf[x["name"]]==before and pin(before)==x["before_pin"]and pin(after)==x["after_pin"],"complete old/new body pins")
   need(before.splitlines()[0]==after.splitlines()[0],"public/private ABI and entry unchanged")
   need(before.count(x["before_line"].encode())==1,"unique old edge")
   computed=before.replace(x["before_line"].encode(),x["after_line"].encode())
   need(computed.endswith(b"end\n"),"whole old end")
   computed=computed[:-4]+x["blocks"].encode()+b"end\n"
   need(computed==after,"exact branch and complete appended blocks")
   need(after.replace(x["blocks"].encode(),b"").replace(x["after_line"].encode(),x["before_line"].encode())==before,"whole inverse")
   need(runtime.count(before)==1,"runtime exact full body occurrence")
   runtime=runtime.replace(before,after,1);reverse_edits.append(x)
  nf=body_map(runtime);need(list(nf)==list(oldf),"all original functions and order")
  need(all(nf[n]==body for n,body in oldf.items()if n not in CHANGED),"all4725 other old bodies")
  need(all(nf[n]==oldf[n]for n in bridge_names+contiguous_names),"all eight complete protected bridge and contiguous bodies")
  protected=[{"name":n,"before_pin":pin(oldf[n]),"after_pin":pin(nf[n]),"before":oldf[n].decode(),"after":nf[n].decode(),"complete_bytes_equal":True}for n in bridge_names+contiguous_names]
  inverse_runtime=runtime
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
    expected_exports=q["exports"]
    need(nq["exports"]==expected_exports,"all original exports and order")
    undo=after
    for ext in external_lines:need(undo.count(ext)==1,"unique inserted external");undo=undo.replace(ext,b"",1)
    for x in reversed(reverse_edits):
     if x["name"]in q["definitions"]:undo=undo.replace(x["after"].encode(),x["before"].encode(),1)
    need(undo==before,"complete unit inverse")
    new[rel]=after;u["sha256"]=pin(after)["sha256"]
    if "expected_object_sha256"in u:del u["expected_object_sha256"]
    unit_changes.append({"unit":u["name"],"path":rel,"before":before.decode(),"after":after.decode(),"before_pin":pin(before),"after_pin":pin(after),"new_externals":[x.decode()for x in external_lines],"all_prior_signatures_equal":True,"complete_inverse_passed":True})
  need({x["unit"]for x in unit_changes}=={"scan3920v1_11"},"exact one changed unit")
  manifest["name"]="current4726-half-contiguous-bound-leaf-nonleaf-f64-seed-v1"
  manifest["runtime"].update(sha256=pin(runtime)["sha256"],**{k:parsed_runtime[k]for k in("functions","blocks","instructions")})
  if "expected_native_sha256"in manifest:del manifest["expected_native_sha256"]
  new[manifest_path]=dump(manifest)
  profile=json.loads(profile_raw);profile["name"]=manifest["name"];profile["expected_native_sha256"]=None
  profile["source_counts"]={k:parsed_runtime[k]for k in("functions","blocks","instructions")};profile["source_counts"]["units_planned"]=64
  profile["source_derivation"]={"schema":"heptatorch.lowp-contiguous.bound-leaf-on-dc48.source-derivation.v1","parent_profile":smallpin(profile_raw),"parent_runtime":PARENT_RUNTIME,"parent_source_derivation":profile.get("source_derivation"),"generator":pin(control),"patch":pin(patch_raw),"changed_original_functions":list(CHANGED),"added_private_functions":[],"changed_units":[x["unit"]for x in unit_changes],"all4725_other_original_bodies_unchanged":True,"all63_other_units_unchanged":True,"all_prior_ABI_imports_exports_unchanged":True,"original14_limits_unchanged":True,"native_qualification_inherited":False,"scope":patch["scope"]}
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
  relation={"schema":"heptatorch.lowp-contiguous.bound-leaf-on-dc48.complete-source-inverse.v1","parent_package":str(a.package),"candidate_package":str(package),"all113":file_rows,"runtime":{"before":pin(old[RELATIVE_RUNTIME]),"after":pin(runtime),"changes":reverse_edits,"appended_helper":"","complete_actual_reverse_equal":True},"units":unit_changes,"metadata":propagation,"entry":{"before":entry_raw.decode(),"after":newentry.decode(),"before_pin":pin(entry_raw),"after_pin":pin(newentry),"only_expected_profile_line_changed":True},"all14_limits_unchanged":True,"all_old_headers_equal":True,"all_old_other_bodies_equal":True,"no_native_execution":True}
  relation["protected_dc48_bridge_and_4a_contiguous_complete_bodies"]=protected
  relation["full4a_to_dc48_parent_difference"]={"before":pin(base4_raw),"after":pin(old[RELATIVE_RUNTIME]),"changed_original":["backward_command"],"added_private":list(bridge_names[1:]),"other4722_original_bodies_equal":True}
  raw=dump(relation);write(a.output/"COMPLETE_SOURCE_INVERSE.json",raw)
  compressed=zlib.compress(raw,9);write(a.output/"COMPLETE_SOURCE_INVERSE.json.zlib",compressed);d=zlib.decompressobj();decoded=d.decompress(compressed)+d.flush();need(decoded==raw and d.eof and not d.unused_data and not d.unconsumed_tail,"complete inverse zlib EOF")
  write(a.output/"INDEX113.json",dump({"schema":"heptatorch.lowp-contiguous.bound-leaf-on-dc48.index113.v1","files":[{"path":rel,**pin(body)}for rel,body in sorted(new.items())],"entry":pin(newentry)}))
  report.update(status="PASS_COMPLETE113_CONSTRUCTION_AND_ORIGINAL64_SOURCE",runtime=pin(runtime),profile=pin(new["PROFILE.json"]),entry=pin(newentry),source=summary,files=113,source_files_unchanged=sum(x["unchanged"]for x in file_rows),changed_units=[{"unit":x["unit"],"before":x["before_pin"],"after":x["after_pin"],"new_externals":x["new_externals"]}for x in unit_changes],whole_original_parent_check=oldcheck,complete_relation=pin(raw),complete_relation_zlib=pin(compressed),all_inputs_unchanged=True,all_output_files_reread=True,all14_caps_unchanged=True,constructed_under_60CPU_90wall_2GiB=True,separate_10CPU_source_gate_qualified=False)
 except BaseException as exc:
  report.update(status="FAIL",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc());raise
 finally:
  report.update(cpu_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
  write(a.output/"REPORT.json",dump(report))
 print(json.dumps({k:report[k]for k in("status","runtime","profile","entry","source_files_unchanged","cpu_seconds","wall_seconds")},sort_keys=True))
if __name__=="__main__":main()
