#!/usr/bin/env python3
"""Materialize the exact compact/shared HIA candidate and run the original source checker."""
import argparse,hashlib,json,os,resource,signal,subprocess,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
 "EXPECTED_PROFILE.json":(22499,"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"),
 "EXPECTED_MANIFEST.json":(12255,"b36d7c9ffbb498ae96346b1c33c5245532b4bd28a3ae570023b34e01393ccda1"),
 "COMPLETE_SOURCE_RELATION.json":(139060,"d0d4525d7037675e9497f882c4b651d691266846a7671157983afbd5bef937ee"),
 "EXPECTED_COMPLETE_PACKAGE.json":(32557,"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747")}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(items):
 result={}
 for k,v in items:need(k not in result,"duplicate JSON key");result[k]=v
 return result
def J(raw):return json.loads(raw,object_pairs_hook=pairs)
def version(p):s=p.lstat();return{k:getattr(s,k)for k in F}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--parent-package",type=Path,required=True);ap.add_argument("--inputs",type=Path,default=HERE);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(__debug__ and os.name=="posix","assertion-enabled POSIX source preparation")
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));os.nice(19)
 def alarm(signum,frame):raise TimeoutError("120-second source-composition preparation bound")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(120);start=time.monotonic();a.output.mkdir(parents=True,exist_ok=False)
 watched={};report=dict(schema="heptatorch.final-compact-shared.actual-original-source-check.v1",status="FAIL",native_executed=False,model_executed=False,qualification=False);failure=None
 def read(p,want=None):
  need(p.is_file()and not p.is_symlink(),"regular complete input "+str(p));v=version(p);raw=p.read_bytes();need(version(p)==v,"stable whole input")
  if want is not None:need(pin(raw)=={k:want[k]for k in("bytes","sha256")},"whole fixed input "+str(p))
  need(str(p)not in watched or watched[str(p)]==(v,pin(raw)),"one input version");watched[str(p)]=(v,pin(raw));return raw
 def once(raw,before,after):
  need(raw.count(before)==1,"one complete function or declaration occurrence");return raw.replace(before,after,1)
 try:
  read(Path(__file__).resolve())
  controls={}
  for name,(size,sha)in PINS.items():controls[name]=read(a.inputs/name,dict(bytes=size,sha256=sha))
  relation=J(controls["COMPLETE_SOURCE_RELATION.json"]);expected=J(controls["EXPECTED_COMPLETE_PACKAGE.json"]);new_profile=J(controls["EXPECTED_PROFILE.json"]);manifest=J(controls["EXPECTED_MANIFEST.json"])
  need(relation["schema"]=="heptatorch.final-compact-shared-source-composition.v1"and len(relation["all9_complete_function_edits"])==9,"complete frozen nine-function relation")
  pr=read(a.parent_package/"PROFILE.json",expected["parent_profile"]);profile=J(pr);old={"PROFILE.json":pr}
  need(len(profile["files"])==110 and profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False,"original110 source-only profile")
  for name,want in profile["files"].items():old[name]=read(a.parent_package/name,want)
  bn=profile["builder"]["path"];old[bn]=read(a.parent_package/bn,profile["builder"]);need(len(old)==112,"whole original112 source package")
  B=types.ModuleType("unchanged_original_source_checker");B.__file__=str(a.parent_package/bn);exec(compile(old[bn],B.__file__,"exec",dont_inherit=True,optimize=0),B.__dict__)
  need(B.LIMITS==profile["original14_limits"]==relation["original14_limits"]==new_profile["original14_limits"],"every original14 limit unchanged")
  rname="source82/tools/current_runtime/source/runtime.hepta";mname=profile["source_manifest"];old_runtime=old[rname];before=B.parse_source(old_runtime);need(before["functions"]==4482 and pin(old_runtime)==relation["parent_runtime"],"whole original runtime")
  new=dict(old);forward=old_runtime;other_order=old_runtime;edits=relation["all9_complete_function_edits"];seen=set()
  for e in edits:
   name=e["name"];need(name not in seen,"disjoint complete edits");seen.add(name);b=e["before"].encode();c=e["after"].encode();need(before["definitions"][name]==b and pin(b)==e["before_pin"]and pin(c)==e["after_pin"],"whole fixed original and replacement")
   forward=once(forward,b,c);u="source82/tools/current_runtime/source/units/"+e["unit"]+".hepta";new[u]=once(new[u],b,c)
  for e in reversed(edits):other_order=once(other_order,e["before"].encode(),e["after"].encode())
  need(forward==other_order,"both complete disjoint composition orders")
  shared=relation["whole_new_function"].encode();sn=relation["new_function"];need(sn not in before["definitions"],"one added complete function");forward+=shared
  backward=forward[:-len(shared)]
  for e in reversed(edits):backward=once(backward,e["after"].encode(),e["before"].encode())
  need(backward==old_runtime,"whole runtime inverse exact")
  new[rname]=forward;u28="source82/tools/current_runtime/source/units/scan3920v1_28.hepta";declaration=relation["original_unit28_removed_import"].encode()
  unit=once(new[u28],declaration,b"");export_at=unit.index(b")\n",unit.index(b"exports("));new[u28]=unit[:export_at]+b","+sn.encode()+unit[export_at:]+shared
  for unit_name in sorted({e["unit"]for e in edits}):
   path="source82/tools/current_runtime/source/units/"+unit_name+".hepta";back=new[path]
   if unit_name=="scan3920v1_28":need(back.endswith(shared),"whole new helper at end");back=back[:-len(shared)];back=once(back,b","+sn.encode()+b")\n",b")\n")
   for e in reversed(edits):
    if e["unit"]==unit_name:back=once(back,e["after"].encode(),e["before"].encode())
   if unit_name=="scan3920v1_28":
    at=relation["original_unit28_import_offset"];need(old[path].index(declaration)==at,"fixed original declaration offset");back=back[:at]+declaration+back[at:]
   need(back==old[path],"whole complete unit inverse "+unit_name)
  after=B.parse_source(forward)
  need(after["functions"]==4483 and set(after["definitions"])==set(before["definitions"])|{sn},"exact4483 source population")
  need(sorted(n for n,b in before["definitions"].items()if after["definitions"][n]!=b)==sorted(seen),"exact9 changed4473 unchanged bodies")
  need(all(after["signatures"][n]==s for n,s in before["signatures"].items()),"all4482 original ordered ABIs and effects")
  need(sorted(n for n,c in after["calls"].items()if sn in c)==relation["only_three_original_wrappers_call_shared"],"only original three fixed-mode callers")
  need(pin(forward)==relation["current_runtime"],"whole final runtime pin")
  new[mname]=controls["EXPECTED_MANIFEST.json"];new["PROFILE.json"]=controls["EXPECTED_PROFILE.json"]
  need(new_profile["runtime_qualified"]is False and new_profile["expected_native_sha256"]is None and new_profile["source_origin_index"]is None,"source-only candidate does not inherit native or historical source-index qualification")
  need(set(new_profile["files"])==set(profile["files"])and new_profile["builder"]==profile["builder"],"same complete source110 and unchanged original builder")
  expected_rows={r["path"]:r for r in expected["files"]};need(len(expected_rows)==112 and set(expected_rows)==set(new),"every expected private source file")
  changed=[];installed=[];package=a.output/"package";package.mkdir()
  for name,raw in new.items():
   want=expected_rows[name];need(pin(raw)=={k:want[k]for k in("bytes","sha256")}and git(raw)==want["git_blob_sha"],"whole final expected112 byte identity "+name)
   different=raw!=old[name];need(different==want["changed"],"exact changed source population")
   if different:changed.append(name)
   rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts,"ordinary private output")
   p=package/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
   need(p.read_bytes()==raw,"whole newly materialized source readback");installed.append(dict(path=name,**pin(raw),git_blob_sha=git(raw),changed=different))
  need(len(changed)==7,"exact seven changed private files")
  clients=[n for n in old if n.startswith(("client14/","canonical-client14/"))];need(len(clients)==28 and all(old[n]==new[n]for n in clients),"all28 original clients byte-identical")
  _,units,summary=B.check_sources(manifest,package/"source82/tools/current_runtime/source",B.read_file)
  need({k:summary[k]for k in("functions","blocks","instructions","units_planned")}==new_profile["source_counts"]==expected["actual_cloud_counts"]["runtime"],"actual original Python complete source checker matches frozen cloud counts")
  counts=dict(functions=sum(p["functions"]for _,_,p in units),blocks=sum(p["blocks"]for _,_,p in units),assignment_instructions=sum(p["instructions"]for _,_,p in units),total_call_sites=0,imported_call_sites=0)
  for entry,raw,p in units:
   for body in p["definitions"].values():
    targets=B.CALL.findall(body);counts["total_call_sites"]+=len(targets);counts["imported_call_sites"]+=sum(n.decode("ascii")in p["imports"]for n in targets)
  need(counts==expected["actual_cloud_counts"]["physical64"],"all actual physical64 counts match the frozen complete source")
  report.update(status="PASS_COMPLETE112_SOURCE_COMPOSITION_AND_ORIGINAL64_CHECK",files=installed,source_summary=summary,physical64_counts=counts,original14_limits=B.LIMITS,all4473_other_original_bodies_unchanged=True,all4482_original_ABIs_retained=True,whole_runtime_and_all4_unit_inverses_equal=True,both_complete_composition_orders_equal=True,complete_matching14_and_canonical14_clients_unchanged=True,all_source_input_hashes_pinned=True,active_stack_inspector_added=False,native_processes=0)
 except BaseException as e:failure=e;report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 finally:
  try:
   for path,(v,p)in watched.items():need(version(Path(path))==v and pin(Path(path).read_bytes())==p,"whole original input and all9 physical fields unchanged")
   report["all_original_inputs_unchanged"]=True
  except BaseException as e:failure=failure or e;report["status"]="FAIL";report["stability_error"]=traceback.format_exc()
  report["elapsed_seconds"]=time.monotonic()-start;report["complete_input_bindings"]={p:dict(version=v,**q)for p,(v,q)in watched.items()};(a.output/"COMPOSITION_REPORT.json").write_bytes(enc(report))
  print(json.dumps(dict(status=report["status"],seconds=report["elapsed_seconds"],source_counts=report.get("source_summary"),physical64_counts=report.get("physical64_counts"),error=report.get("error")),sort_keys=True),flush=True)
 signal.alarm(0)
 return 1 if failure else 0
if __name__=="__main__":raise SystemExit(main())
