#!/usr/bin/env python3
"""Exactc9a using explicit frozen85 and aggregate-cache source programs with original strict bounds."""
import argparse, ast, copy, hashlib, json, os, resource, signal, stat, subprocess
import sys, time, traceback, types, zlib
from pathlib import Path, PurePosixPath

PARENT={"bytes":35324,"sha256":"a2d343a3daed085de2a5a456748acea31c25428ee441b1e7d8d83c20f6cffaa4"}
C9A={"bytes":15662283,"sha256":"c9a069aa59f8e35ea53b35b52b5584ee9af95ad9125b4c5c5997bfc195c6ef2b"}
FIXED={
 "ORIGINAL263_FROZEN85_SCOPE.json":{"bytes":76598,"sha256":"3e5416c8cf8e42d88cf15e2e786c463ca55d20fe24c06287a1029d09e4f4b424"},
 "AGGREGATE_PARSE_CACHE.py":{"bytes":4020,"sha256":"b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"},
 "TRANSFORM_FROZEN85_BATCH_TEMPLATE.py":{"bytes":14736,"sha256":"16a3e74659045b7ba6fe5e04ab09c558bba5bc5ca25472c7f83ea0d889b0b875"},
 "CONSTRUCT_CACHE_TEMPLATE.py":{"bytes":42478,"sha256":"48ed4e387726277f598cb06e1f90788bca20932ae82191776d1e0b46fba7671c"},
 "ORIGINAL_SOURCE_VM.py":{"bytes":7092,"sha256":"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"},
 "PRIOR_ACTUAL_BUILD.json":{"bytes":106463,"sha256":"6aba3360b3dbb7d8c61f5afb4484b7aad99aa65366494f8a82970cf5a0186fe9"},
 "REFERENCE_C9A_PROFILE.json":{"bytes":41657,"sha256":"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"}}
ALLOWED=("generator","complete_source_relation")
READS={}
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def ident(x):return {k:x[k] for k in ("bytes","sha256")}
def physical(p):
 s=p.lstat();return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
def clean(p):
 p=Path(os.path.abspath(p));need(not any(x.is_symlink() for x in (p,*p.parents)),"no symlink in path")
 return p
def relative(root,name):
 p=PurePosixPath(name)
 need(type(name)is str and str(p)==name and not p.is_absolute() and ".."not in p.parts and "\\"not in name,"canonical relative path")
 return root.joinpath(*p.parts)
def read(p,w=None):
 p=clean(p);a=physical(p)
 need(stat.S_ISREG(a["mode"]) and a["nlink"]==1,"single ordinary file: "+str(p))
 b=p.read_bytes();need(a==physical(p),"stable entire input: "+str(p))
 if w is not None:need(pin(b)==ident(w),"whole input pin: "+str(p))
 rec={"pin":pin(b),"physical":a}
 if str(p)in READS:need(READS[str(p)]==rec,"input recheck: "+str(p))
 else:READS[str(p)]=rec
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole fresh output: "+str(p))
 return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
def extract(raw):
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.Assign) and
  any(isinstance(x,ast.Name)and x.id=="I" for x in n.targets)]
 need(len(nodes)==1,"one top-level I assignment");n=nodes[0]
 need(n.lineno==n.end_lineno and isinstance(n.value,ast.Call) and
      ast.unparse(n.value.func)=="json.loads" and len(n.value.args)==1 and not n.value.keywords,
      "one literal json.loads I line")
 line=raw.splitlines(keepends=True)[n.lineno-1]
 need(line.startswith(b"I=json.loads(") and line.endswith(b")\n"),"exact I physical line")
 value=json.loads(ast.literal_eval(n.value.args[0]));need(type(value)is dict,"I object")
 return value,n.lineno-1,line
def derive(raw,new_inputs,path,allowed):
 old,index,before=extract(raw)
 need(set(new_inputs)==set(old),"I key population unchanged")
 changed=[k for k in old if old[k]!=new_inputs[k]]
 need(set(changed)<=set(allowed),"only explicit input identities changed")
 after=("I=json.loads("+json.dumps(json.dumps(new_inputs,separators=(",",":"),ensure_ascii=True))+")\n").encode()
 lines=raw.splitlines(keepends=True);lines[index]=after;new=b"".join(lines)
 need(new.count(after)==1 and new.replace(after,before,1)==raw,"whole template inverse")
 ast.parse(new);row=put(path,new)
 relation={"original":pin(raw),"derived":pin(new),"derived_git_blob_sha":git(new),
  "before_complete_utf8":raw.decode(),"after_complete_utf8":new.decode(),
  "input_line_number":index+1,"before_line":before.decode(),"after_line":after.decode(),
  "old_I":old,"new_I":new_inputs,"changed_I_keys":changed,"allowed_I_keys":list(allowed),
  "all_non_I_bytes_identical":True,"full_forward_and_reverse_equal":True}
 return row,relation
def profile_without_two(p):
 p=copy.deepcopy(p)
 need(all(k in p["source_derivation"] for k in ALLOWED),"both explicit provenance fields exist")
 for k in ALLOWED:del p["source_derivation"][k]
 return p
def rows(p):
 d=dict(p["files"])
 for k in ("builder","stack_inspector"):
  x=p[k];need(x["path"]not in d,"distinct helper");d[x["path"]]=ident(x)
 need(len(d)==112,"full112 nonprofile files");return d
def entry(raw_inputs,parent,controls):
 old=raw_inputs["original_entry"]["raw"].encode()
 need(pin(old)==ident(raw_inputs["original_entry"]["pin"]),"complete original entry")
 oldline=raw_inputs["profile_line_before"].encode()
 newline=("EXPECTED_PROFILE = "+json.dumps(PARENT,separators=(",",":"))).encode()
 need(old.count(oldline)==1,"one original profile literal");new=old.replace(oldline,newline,1)
 need(new.replace(newline,oldline,1)==old,"whole precheck entry inverse")
 p=controls/"PARENT_PRECHECK_ENTRY.py";put(p,new)
 E=types.ModuleType("_portable_exact_parent");E.__file__=str(p);exec(compile(new,str(p),"exec"),E.__dict__)
 c=E.load(parent);check=E.check(c);E.recheck(c)
 need(len(c["data"])==113 and check["source"]["complete_core_bodies_matched"]==4483,"exact113 original64 precheck")
 return E,c,check,{"before":pin(old),"after":pin(new),"before_line":oldline.decode(),"after_line":newline.decode(),"whole_inverse":True}
def run(script,directory):
 directory.mkdir(parents=True,exist_ok=False);raw=read(script)
 request={"argv":[sys.executable,str(script)],"cwd":"/","control":pin(raw),
  "CPU_seconds":10,"wall_seconds":15,"address_space_bytes":268435456,
  "native_executed":False,"new_execution_identity":str(directory)}
 put(directory/"REQUEST.json",enc(request))
 start=time.monotonic();usage_before=resource.getrusage(resource.RUSAGE_CHILDREN)
 p=subprocess.Popen(request["argv"],cwd="/",stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 timeout=False
 try:stdout,stderr=p.communicate(timeout=15)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
 put(directory/"stdout",stdout);put(directory/"stderr",stderr)
 terminal={"pid":p.pid,"returncode":p.returncode,"timeout":timeout,"stdout_EOF":True,"stderr_EOF":True,
  "stdout":pin(stdout),"stderr":pin(stderr),"elapsed_seconds":time.monotonic()-start,
  "CPU_seconds":(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-usage_before.ru_utime)+
                (resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime-usage_before.ru_stime)}
 put(directory/"TERMINAL.json",enc(terminal))
 need(not timeout and p.returncode==0 and not stderr,"original bounded source program failed; original streams preserved")
 need(terminal["CPU_seconds"]<=10 and terminal["elapsed_seconds"]<=15,
      "observed child CPU/wall exceeds original bound; complete actual streams preserved")
 parsed=json.loads(stdout)
 need(type(parsed)is dict and parsed.get("status","").startswith("PASS_"),"whole original stdout status")
 rb=read(Path(parsed["report"]["path"]),parsed["report"])
 need(json.loads(rb)["status"]==parsed["status"],"actual report/terminal/stdout join")
 return json.loads(rb),parsed,terminal
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("package","frozen","output"):p.add_argument("--"+name,required=True,type=Path)
 a=p.parse_args();package=clean(a.package);frozen=clean(a.frozen);out=clean(a.output)
 need(not out.exists()and package not in out.parents and out not in package.parents and
      frozen not in out.parents and out not in frozen.parents,"fresh disjoint output")
 out.mkdir(parents=True,exist_ok=False);controls=out/"controls";controls.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
 signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("180 second parent wall bound")));signal.alarm(180)
 need(os.getpriority(os.PRIO_PROCESS,0)<=19,"valid initial nice");os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 started=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.portable-exact9d-to-c9a.frozen85-cache.v2","status":"FAIL",
  "native_executed":False,"production_models_executed":False,"full_SOURCE_admission":None,
  "new_native_qualification":None,"prior_native_qualification_inherited":False,
  "aggregate_cgroup_qualification":None,
  "historical_build_role":"exact original9d native source-population reference only; this adapter does not run compiler/linker",
  "allowed_profile_differences":["source_derivation."+k for k in ALLOWED]}
 try:
  put(controls/"PORTABLE_9D_TO_C9A.py",Path(__file__).read_bytes())
  data={n:read(frozen/n,w)for n,w in FIXED.items()}
  trans_i,_,_=extract(data["TRANSFORM_FROZEN85_BATCH_TEMPLATE.py"]);cons_i,_,_=extract(data["CONSTRUCT_CACHE_TEMPLATE.py"])
  need(cons_i["parent_profile"]==PARENT,"exact9d profile pin kept")
  read(package/"PROFILE.json",PARENT)
  E,c,parent_check,entry_inverse=entry(cons_i,package,controls)
  parent=json.loads(c["data"]["PROFILE.json"]);need(len(parent["files"])==110,"same110 source files")
  need(parent["original14_limits"]==cons_i["original14_limits"],"all14 unchanged")
  for n,w in rows(parent).items():read(relative(package,n),w)
  history=out/"historical-source-population";history.mkdir()
  build=json.loads(data["PRIOR_ACTUAL_BUILD.json"])
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and len(build["units"])==64 and len(build["processes"])==65,
       "original actual65 historical source population")
  put(history/"build.json",data["PRIOR_ACTUAL_BUILD.json"])
  mn=parent["source_manifest"];manifest=json.loads(c["data"][mn])
  srcbase=PurePosixPath(mn).parent;unit_rows=[]
  need(len(manifest["units"])==64,"all64 original source units")
  for u,pr,m in zip(build["units"],build["processes"],manifest["units"]):
   need(u["name"]==pr["name"]==m["name"] and pr["started"]is True and pr["exit_code"]==0 and
        pr["stdout_EOF"]is True and pr["stderr_EOF"]is True and pr["stderr_bytes"]==0,
        "actual old65 source record")
   rel=str(srcbase/PurePosixPath(m["path"]));raw=c["data"][rel]
   need(pin(raw)=={"bytes":pr["input_bytes"],"sha256":pr["input_sha256"]} and
        pr["input_sha256"]==u["source_sha256"]==m["sha256"],"complete original unit/real process pin")
   unit_rows.append({"unit":u["name"],"package_path":rel,
                     "copy":put(history/(u["name"]+".hepta"),raw),"original_native_process":pr})
  runtime_rel=str(srcbase/PurePosixPath(manifest["runtime"]["path"]))
  runtime=c["data"][runtime_rel];need(pin(runtime)==ident(trans_i["runtime"]),"exact9d whole runtime")
  put(history/"runtime.hepta",runtime)
  source_reference={"original_build_pin":FIXED["PRIOR_ACTUAL_BUILD.json"],
   "original_build_bytes_unmodified":True,"new_native_execution":False,
   "exact64_source_process_population":unit_rows,"runtime":pin(runtime)}
  put(out/"HISTORICAL_SOURCE_POPULATION.json",enc(source_reference))
  t=copy.deepcopy(trans_i);t["root"]=str(out/"transformed")
  t["build"]={"path":str(history/"build.json"),**FIXED["PRIOR_ACTUAL_BUILD.json"]}
  t["builder"]={"path":str(relative(package,parent["builder"]["path"])),**ident(parent["builder"])}
  t["VM"]={"path":str(frozen/"ORIGINAL_SOURCE_VM.py"),**FIXED["ORIGINAL_SOURCE_VM.py"]}
  t["runtime"]={"path":str(history/"runtime.hepta"),**pin(runtime)}
  t["frozen_scope"]={"path":str(frozen/"ORIGINAL263_FROZEN85_SCOPE.json"),**FIXED["ORIGINAL263_FROZEN85_SCOPE.json"]}
  need(t["excluded_units"]==["rng03","owners","scan3920v1_24"],"exact original exclusions")
  generator,rinv=derive(data["TRANSFORM_FROZEN85_BATCH_TEMPLATE.py"],t,controls/"ACTUAL_TRANSFORM.py",("root","build","builder","VM","runtime","frozen_scope"))
  put(out/"TRANSFORM_COMPLETE_INVERSE.json",enc(rinv))
  transformed,tstdout,tterminal=run(controls/"ACTUAL_TRANSFORM.py",out/"transform-process")
  need(transformed["status"]=="PASS_FROZEN85_TOTAL_DEAD_SCALAR_SOURCE_REWRITE" and
       transformed["counts"]=={"changed_functions":85,"functions_examined":85,"operations_examined":11227,"functions_whole_bound_without_typed_reanalysis":4343,"removed_operations":263},
       "exact85/263 original rewrite")
  need(ident(transformed["source"])==C9A,"exactc9a resulting runtime")
  read(Path(transformed["source"]["path"]),C9A)
  changed=[u for u in transformed["units"]if u["changed_functions"]]
  need(len(transformed["units"])==64 and len(changed)==32 and sum(x["removed_operations"]for x in changed)==263,
       "complete64/changed32")
  packed=read(Path(transformed["proof"]["compressed"]["path"]),transformed["proof"]["compressed"])
  d=zlib.decompressobj();decoded=d.decompress(packed,transformed["proof"]["decoded"]["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==transformed["proof"]["decoded"],"whole new proof EOF")
  proof=json.loads(decoded);need(proof["fixed_inputs"]==t,"actual proof follows new physical inputs")
  ci=copy.deepcopy(cons_i);ci["root"]=str(out/"complete113");ci["parent_package"]=str(package)
  ci["transformation_report"]={"path":tstdout["report"]["path"],**ident(tstdout["report"])}
  ci["proof"]=transformed["proof"];ci["runtime"]=transformed["source"];ci["units"]=changed
  ci["generator"]={"sha":generator["git_blob_sha"],**ident(generator)}
  ci["aggregate_cache"]={"path":str(frozen/"AGGREGATE_PARSE_CACHE.py"),**FIXED["AGGREGATE_PARSE_CACHE.py"]}
  constructor,cinv=derive(data["CONSTRUCT_CACHE_TEMPLATE.py"],ci,controls/"ACTUAL_CONSTRUCT.py",
    ("root","parent_package","transformation_report","proof","runtime","units","generator","aggregate_cache"))
  put(out/"CONSTRUCT_COMPLETE_INVERSE.json",enc(cinv))
  constructed,cstdout,cterminal=run(controls/"ACTUAL_CONSTRUCT.py",out/"construct-process")
  need(constructed["status"]=="PASS_COMPLETE113_PURE_SCALAR_COMPOSITION_ORIGINAL64_AGGREGATE_CACHE","original complete113 gates with explicit aggregate cache PASS")
  cs=constructed["aggregate_parser_cache"]
  need(all(cs[k]==v for k,v in {"aggregate_requests":4,"original_aggregate_calls":2,"aggregate_cache_hits":2,"unit_original_calls":192,"other_uncached_calls":0,"aggregate_failures":0,"fresh_deepcopies_returned":4,"cache_entries":2}.items()),"complete original parse invocation census with only two exact aggregate hits")
  need(cs["all_unit_parses_uncached"]is True and cs["every_successful_aggregate_return_is_deepcopy"]is True and len(cs["installed_builders"])==2,"complete cache isolation and both builders")
  target=out/"complete113"/"package"
  actual_raw=read(target/"PROFILE.json",constructed["candidate_profile"]);actual=json.loads(actual_raw)
  reference=json.loads(data["REFERENCE_C9A_PROFILE.json"])
  need(enc(profile_without_two(actual))==enc(profile_without_two(reference)),"whole profile equal except exactly two provenance fields")
  need(actual["source_derivation"]["generator"]==ci["generator"] and
       actual["source_derivation"]["complete_source_relation"]==transformed["proof"],
       "both differing fields are exact new actual provenance")
  need(rows(actual)==rows(reference),"all112 other complete file pins remain exact")
  out_rows=[]
  for name,w in sorted(rows(reference).items()):
   b=read(relative(target,name),w);out_rows.append({"name":name,**pin(b),"git_blob_sha":git(b)})
  need({p.relative_to(target).as_posix() for p in target.rglob("*")if p.is_file()}==
       set(rows(reference))|{"PROFILE.json"},"exact113 output membership")
  E.recheck(c)
  for path,rec in list(READS.items()):read(Path(path),rec["pin"])
  report.update(status="PASS_PORTABLE_EXACT9D_TO_C9A_COMPLETE113_FROZEN85_CACHE",
    exact_parent_profile=PARENT,candidate_profile={**pin(actual_raw),"git_blob_sha":git(actual_raw)},
    candidate_package=str(target),runtime=C9A,source_counts=actual["source_counts"],
    parent_original64_source_check=parent_check,precheck_entry_inverse=entry_inverse,
    complete_template_inverses={"transform":pin(enc(rinv)),"construct":pin(enc(cinv))},
    actual_transform_generator=ci["generator"],actual_constructor=constructor,
    transformation_report=tstdout["report"],construction_report=cstdout["report"],
    actual_processes={"transform":tterminal,"construct":cterminal},aggregate_parser_cache=cs,
    all112_nonprofile_files=out_rows,complete_profile_equal_outside_two_provenance_fields=True,
    reference_profile=FIXED["REFERENCE_C9A_PROFILE.json"],
    actual_profile_differences={k:{"reference":reference["source_derivation"][k],
                                 "actual":actual["source_derivation"][k]}for k in ALLOWED},
    original14_limits=actual["original14_limits"],all_inputs_unchanged=True,
    complete_actual_input_reads=READS)
 except BaseException as exc:
  report["exception"]={"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
 finally:
  report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
    limits={"parent_CPU_seconds":120,"parent_wall_seconds":180,"parent_AS_bytes":2<<30,
            "child_CPU_seconds":10,"child_wall_seconds":15,"child_AS_bytes":268435456},
    observed={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),
              "nice":os.getpriority(os.PRIO_PROCESS,0),"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
  signal.alarm(0);rp=put(out/"REPORT.json",enc(report))
  print(json.dumps({"status":report["status"],"report":rp,"candidate_profile":report.get("candidate_profile"),
                    "exception":report.get("exception")},sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_PORTABLE_EXACT9D_TO_C9A_COMPLETE113_FROZEN85_CACHE"else 1
if __name__=="__main__":raise SystemExit(main())
