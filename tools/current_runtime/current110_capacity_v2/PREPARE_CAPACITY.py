#!/usr/bin/env python3
"""Prepare a private capacity experiment using the complete original machine reader.

This entry never compiles, links, executes an application, changes active PROFILE,
or transfers prior qualification. Cold65 and candidate machine64 run separately.
"""
import argparse,ast,gc,hashlib,json,os,runpy,stat,sys,time,traceback,types
from pathlib import Path
EXPECTED_ASSETS = {'bytes': 2782, 'sha256': '9de77c2daa84284b3a91a2c31d92f3df1fcff92962a7e987a84142279eb609bd'}
WATCH={}
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):
 def bad(value):raise ValueError("nonfinite JSON value")
 return json.loads(raw,object_pairs_hook=unique,parse_constant=bad)
def identity(row):return {k:row[k]for k in("bytes","sha256")}
def clean(value):
 p=Path(os.path.abspath(value));need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path")
 return p
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,expected=None):
 p=clean(path);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and 0<=a.st_size<=33554432,"bounded regular single-link input")
  pieces=[];total=0
  while total<=a.st_size:
   b=os.read(fd,min(65536,a.st_size-total+1))
   if not b:break
   pieces.append(b);total+=len(b)
  raw=b"".join(pieces);z=os.fstat(fd)
  need(len(raw)==a.st_size and version(a)==version(z)==version(p.lstat()),"whole stable input")
 finally:os.close(fd)
 need(expected is None or pin(raw)==identity(expected),"whole fixed identity: "+str(p))
 row={"path":str(p),**pin(raw)};prior=WATCH.setdefault(str(p),(row,version(a)))
 need(prior==(row,version(a)),"one observed input identity/version")
 return raw
def recheck():
 for path,(row,v)in list(WATCH.items()):
  read(path,row);need(version(Path(path).lstat())==v,"whole stable final readback")
def relative(root,name):
 need(type(name)is str and name and "\\"not in name,"relative file name")
 p=Path(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts,"canonical relative path")
 return root/p
def put(root,name,raw):
 p=relative(root,name);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary output path")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"whole durable output")
 return {"path":str(p),**pin(raw)}
def module(name,raw,path):
 ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path)
 sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def verify_inverse(raw):
 d=parse(raw);before=d["before"]["whole_utf8"].encode();after=d["after"]["whole_utf8"].encode()
 need(pin(before)==identity(d["before"])and pin(after)==identity(d["after"]),"whole inverse endpoints")
 current=before
 for step in d["steps"]:
  at=step["offset"];a=step["before"].encode();b=step["after"].encode()
  need(pin(current)==step["input"]and current[at:at+len(a)]==a,"whole positioned forward input")
  current=current[:at]+b+current[at+len(a):];need(pin(current)==step["output"],"whole forward output")
 need(current==after,"entire forward identity")
 for step in reversed(d["steps"]):
  at=step["offset"];a=step["before"].encode();b=step["after"].encode()
  need(pin(current)==step["output"]and current[at:at+len(b)]==b,"whole positioned reverse input")
  current=current[:at]+a+current[at+len(b):];need(pin(current)==step["input"],"whole reverse output")
 need(current==before,"entire reverse identity")
 ot,nt=ast.parse(before),ast.parse(after)
 def functions(tree,text):
  return {n.name:ast.get_source_segment(text,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(functions(ot,before.decode())==functions(nt,after.decode()),"all original functions/classes unchanged")
 return before,after,len(d["steps"])
def fixed_assets(root):
 manifest=read(root/"CI_ASSETS.json",EXPECTED_ASSETS);q=parse(manifest)
 need(q["schema"]=="heptatorch.current110.capacity-ci.assets.v2"and type(q["files"])is dict,"fixed complete asset manifest")
 data={n:read(relative(root,n),e)for n,e in q["files"].items()}
 for name,count in(("current110.py",1),("current110_supervised65.py",3),("current110_machine64.py",6)):
  old,new,n=verify_inverse(data["inverses/"+name+".json"])
  need(old==data["original/"+name]and new==data["derived/"+name]and n==count,"exact original identity-only controller derivation")
 return q,data
def source_candidate(E,ctx,data):
 M=ctx["builder"];base=ctx["profile"];source=ctx["data"];p=parse(data["PROFILE.candidate.json"])
 index=parse(data["SOURCE_CANDIDATE_INDEX.json"]);patch=parse(data["SOURCE_PATCH.json"])
 need(data["original/PROFILE.json"]==source["PROFILE.json"]and patch["baseline_profile"]==pin(source["PROFILE.json"]),"actual whole baseline profile")
 need(p["source_origin_index"]==pin(data["SOURCE_CANDIDATE_INDEX.json"])and index["source_patch"]==pin(data["SOURCE_PATCH.json"])and index["files"]==p["files"]and index["source_counts"]==p["source_counts"]and index["external_call_occurrences"]==26562,"explicit new prepared source lineage")
 need(p["original14_limits"]==base["original14_limits"]==M.LIMITS and len(M.LIMITS)==14,"all original14 limits")
 need(p["original_supervised_gate"]==base["original_supervised_gate"]=={"memory_max_bytes":4294967296,"timeout_seconds":600}
      and p["original_tool_calls"]==base["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120},"unchanged original build population/resources")
 need(p["expected_native_sha256"]is None and p["runtime_qualified"]is False and p["full_pytorch_rewrite_complete"]is False,"no inherited native qualification")
 current={n:source[n]for n in base["files"]};changes=[]
 for step in patch["source_changes"]:
  name=step["path"];old=current[name];need(pin(old)==step["before"],"complete old source pin")
  if "offset"in step:
   at=step["offset"];a=step["before_span"].encode();b=step["after_span"].encode()
   need(old.count(a)==1 and old[at:at+len(a)]==a and a==data["source/FUNCTION.before.hepta"]
        and b==data["source/FUNCTION.after.hepta"],"unique full old function and exact new body")
   new=old[:at]+b+old[at+len(a):]
   need(new[:at]+a+new[at+len(b):]==old,"whole source reverse")
  else:
   need(old==step["before_whole_utf8"].encode(),"entire manifest before")
   new=step["after_whole_utf8"].encode();need(new==data["source/MANIFEST.after.json"],"entire manifest after")
  need(pin(new)==step["after"]==p["files"][name],"entire candidate source identity")
  current[name]=new;changes.append(name)
 expected={"source82/tools/current_runtime/source/runtime.hepta","source82/tools/current_runtime/source/units/scan3920v1_00.hepta","source82/tools/current_runtime/source/manifest.json"}
 need(set(changes)==expected and len(changes)==3 and len(current)==110,"exact three changes and complete110")
 need({n for n in base["files"]if source[n]!=current[n]}==expected and all(pin(b)==p["files"][n]for n,b in current.items()),"107 unchanged entire members")
 def checked(values):
  root=ctx["package"]/"source82/tools/current_runtime/source"
  def bind(path,sha=None):
   name=Path(path).relative_to(ctx["package"]).as_posix();need(name in values,"complete indexed source read")
   raw=values[name];need(sha is None or pin(raw)["sha256"]==sha,"exact source manifest pin");return raw
  return M.check_sources(parse(values["source82/tools/current_runtime/source/manifest.json"]),root,bind)
 oldrt,oldunits,oldsum=checked(source);newrt,newunits,newsum=checked(current)
 need(all(oldsum[k]==v for k,v in base["source_counts"].items())and all(newsum[k]==v for k,v in p["source_counts"].items()),"complete original and candidate source census")
 old=M.parse_source(oldrt);new=M.parse_source(newrt)
 need(old["signatures"]==new["signatures"]and old["calls"]==new["calls"]and
      {n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}=={"u1524_rankn_leaf_state_valid"},"all4470 ABI/callee sets and sole changed whole body")
 need(newsum["module_dependencies"]==oldsum["module_dependencies"]and newsum["global_exports"]==oldsum["global_exports"],"complete unchanged module DAG/exports")
 need(len(oldunits)==len(newunits)==64,"complete original64 units")
 for(oe,ob,op),(ne,nb,np)in zip(oldunits,newunits):
  need(oe["name"]==ne["name"]and op["imports"]==np["imports"]and op["exports"]==np["exports"]and op["signatures"]==np["signatures"]and op["calls"]==np["calls"],"every original unit ABI/export/callee set")
  need((ob!=nb)==(oe["name"]=="scan3920v1_00"),"one changed unit and63 source-identical units")
 need(len(patch["protected10"])==10 and all(pin(old["definitions"][n])==e and old["definitions"][n]==new["definitions"][n]for n,e in patch["protected10"].items()),"ten protected whole functions")
 imported=sum(sum(t.decode()in unit["imports"]for t in M.CALL.findall(raw))for entry,raw,unit in newunits)
 need(imported==index["external_call_occurrences"]==26562,"all64 complete imported call census")
 return current,{"before":oldsum,"after":newsum,"source_changes":changes,"protected10":patch["protected10"],"all_original_14_limits":M.LIMITS,"imported_calls":imported,"all_ABI_exports_DAG_callee_sets_preserved":True}

def no_native(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise AssertionError("candidate preparation cannot execute children or use the network")
def baseline_readback(assets,package,report,output):
 old_argv=sys.argv[:]
 try:
  sys.argv=[str(assets/"original/current110_machine64.py"),"--package",str(package),"--report",str(report),"--output",str(output)]
  try:runpy.run_path(sys.argv[0],run_name="__main__")
  except SystemExit as e:need(type(e.code)is int and e.code==0,"entire original baseline machine reader must pass")
  else:raise AssertionError("original reader must retain its process exit")
 finally:sys.argv=old_argv
 gc.collect()
 raw=read(output/"REPORT.json");r=parse(raw)
 need(r["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and r["units_decoded"]==64 and r["error"]is None,"actual baseline machine result")
 need(identity(r["native"])=={"bytes":16756736,"sha256":"8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"},"entire known baseline native")
 need(r["actual_ci65_report"]=={"path":str(report),**pin(read(report))},"exact genuine baseline65 report")
 return {"report":{"path":str(output/"REPORT.json"),**pin(raw)},"proof":r["complete_machine_proof"],"native":r["native"],"stack":r["stack"]}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled Python")
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("assets","baseline-package","baseline-native-report","output"):parser.add_argument("--"+name,type=Path,required=True)
 a=parser.parse_args();assets=clean(a.assets);package=clean(a.baseline_package);native=clean(a.baseline_native_report);out=clean(a.output)
 need(native.name=="REPORT.json"and not out.exists(),"exact actual report and fresh output")
 for p in(assets,package,native.parent):
  need(out!=p and p not in out.parents and out not in p.parents,"output disjoint from every input root")
 started=time.monotonic();sys.addaudithook(no_native)
 q,data=fixed_assets(assets)
 E=module("_fixed_capacity_original_entry",data["original/current110.py"],assets/"original/current110.py")
 ctx=E.load(package)
 need(ctx["data"]["PROFILE.json"]==data["original/PROFILE.json"],"entire untouched active baseline profile")
 current,source_fact=source_candidate(E,ctx,data)
 E.recheck(ctx);recheck()
 out.mkdir(parents=True,exist_ok=False)
 put(out,"REQUEST.json",enc({"schema":"heptatorch.current110.capacity-prepare.request.v2","assets":str(assets),
  "fixed_assets":EXPECTED_ASSETS,"baseline_package":str(package),"genuine_baseline_native_report":str(native),"output":str(out),
  "argv":list(sys.argv),"native_execution":False,"qualification":None}))
 try:
  baseline=baseline_readback(assets,package,native,out/"baseline-machine")
  private=out/"package";private.mkdir(exist_ok=False)
  outputs=[]
  for name,raw in sorted(current.items()):outputs.append(put(private,name,raw))
  p=parse(data["PROFILE.candidate.json"])
  for field in("builder","stack_inspector"):
   row=p[field];name=row["path"];need(name not in current and identity(row)==pin(ctx["data"][name]),"exact original production helper")
   outputs.append(put(private,name,ctx["data"][name]))
  outputs.append(put(private,"PROFILE.json",data["PROFILE.candidate.json"]))
  controls={}
  for name in("current110.py","current110_supervised65.py","current110_machine64.py"):
   controls[name]=put(out,"controls/"+name,data["derived/"+name])
  controls["CHECK_COMPLETE_ORIGINAL_HEADER.py"]=put(out,"controls/CHECK_COMPLETE_ORIGINAL_HEADER.py",data["CHECK_COMPLETE_ORIGINAL_HEADER.py"])
  for name in("SOURCE_PATCH.json","SOURCE_CANDIDATE_INDEX.json","PROFILE_WHOLE_RELATION.json"):
   outputs.append(put(out,"relations/"+name,data[name]))
  for name in("current110.py","current110_supervised65.py","current110_machine64.py"):
   outputs.append(put(out,"relations/"+name+".inverse.json",data["inverses/"+name+".json"]))
  CE=module("_capacity_private_entry",data["derived/current110.py"],out/"controls/current110.py")
  newctx=CE.load(private);actual_check=CE.check(newctx)
  need(actual_check["source"]==source_fact["after"]and len(newctx["profile"]["files"])==110,"whole physical private source readback")
  need(newctx["profile"]["builder"]==ctx["profile"]["builder"]and newctx["profile"]["stack_inspector"]==ctx["profile"]["stack_inspector"]
       and newctx["profile"]["toolchain"]==ctx["profile"]["toolchain"],"original builder/inspector/compiler/linker")
  CE.recheck(newctx);E.recheck(ctx);recheck()
  readback={"schema":"heptatorch.current110.capacity-prepare.input-readback.v2",
            "asset_and_actual_report_rows":[v[0]for k,v in sorted(WATCH.items())],
            "baseline_versions":ctx["versions"],"candidate_versions":newctx["versions"],
            "all_full_input_versions_unchanged":True,"active_PROFILE_bytes_unchanged":True}
  rb=put(out,"COMPLETE_INPUT_READBACK.json",enc(readback))
  report={"schema":"heptatorch.current110.capacity-prepare.v2","status":"PASS_PRIVATE110_PREPARATION_AND_BASELINE64_READBACK_ONLY",
          "baseline":baseline,"candidate_package":str(private),"candidate_profile":{"path":str(private/"PROFILE.json"),**pin(data["PROFILE.candidate.json"])},
          "candidate_source_index":{"path":str(out/"relations/SOURCE_CANDIDATE_INDEX.json"),**pin(data["SOURCE_CANDIDATE_INDEX.json"])},
          "source_relation":source_fact,"actual_private_source_check":actual_check,"controls":controls,"outputs":outputs,
          "complete_input_readback":rb,"candidate_cold_report":None,"candidate_machine_report":None,
          "full_SOURCE_admission":None,"numerical_qualification":None,"native_execution":False,"runtime_qualified":False,
          "old_v1_diagnostic_result_inherited":False,"elapsed_seconds":time.monotonic()-started}
  rp=put(out,"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp},sort_keys=True));return 0
 except BaseException as e:
  failure={"schema":"heptatorch.current110.capacity-prepare.v2","status":"FAIL_PRIVATE_CANDIDATE_PREPARATION",
           "error_type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"native_execution":False,"qualification":None}
  rp=put(out,"FAILURE.json",enc(failure));print(json.dumps({"status":failure["status"],"report":rp},sort_keys=True));return 1
if __name__=="__main__":raise SystemExit(main())
