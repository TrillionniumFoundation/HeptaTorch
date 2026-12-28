"""Run the isolated retained93 source gate once under the original source cgroup."""
import hashlib,json,os,pathlib,sys,time,traceback,types
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated Python")
 here=P(__file__).absolute().parent;q=json.loads((here/"REQUEST.json").read_bytes());cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in cm["files"].items():need(pin((here/n).read_bytes())==e,"complete actual control "+n)
 repo=P(q["package"]);out=P(q["actual_output"]);need(not out.exists(),"fresh actual output");out.mkdir(parents=True)
 S=types.ModuleType("_frozen_operator_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
 exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
 R=dict(schema="r47.retained93.actual-source.v1",status="STARTING",compiler_executed=False,native_executed=False,GitHub_execution=False,old_native_qualification_transferred=False,started_time_ns=time.time_ns())
 try:
  for n,e in q["package_files"].items():S.read(repo/n,e)
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
  rp,actual=S.run_bounded(q["stage"],repo,out,here,env,{"repository_inputs":{"SOURCE.py":q["package_files"]["SOURCE.py"]}});R["actual_receipt"]=rp
  need(actual["exit_code"]==0 and actual["observation_check"]is True and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"retained93 source actual full0")
  proposal=P(q["proposal"]);report=json.loads(S.read(proposal/"REPORT.json"))
  need(report["status"]=="PASS_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY"and report["complete82_forward_inverse"]and report["complete28_forward_inverse"]and report["all28_clients_unchanged"],"complete110")
  need(report["all_declarations_unique"]and report["all64_original14_passed"]and report["all_functions_and64_native_ssa_passed"]and report["original_native_ssa_limit"]==2047,"original64/14/SSA")
  need(report["all_models_unchanged"]and report["unchanged_function_count"]==4452 and report["changed_functions"]==["retained_enable","normalization_cast_assign_r46_v1","normalization_cast_add_into_r46_v1"],"exact frozen three-function source and models")
  ix=report["source_index"];index=json.loads(S.read(ix["path"],ix));count=0
  for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[g])==n,"whole population")
   for name,e in index[g].items():S.read(e["path"],e);count+=1
  for n,e in q["package_files"].items():S.read(repo/n,e)
  R.update(status="PASS_ACTUAL_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY",report=S.entry(proposal/"REPORT.json"),index=ix,assembly=report["assembly"],complete_files=count,model_source_bindings=report["model_source_bindings"],source_inverse=report["full_source_inverse"],changed_functions=len(report["changed_functions"]),all_models_unchanged=report["all_models_unchanged"],counts_before=report["counts_before"],counts_after=report["counts_after"])
 except BaseException as e:R.update(status="FAIL_ACTUAL_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=S.put(out/"FINAL_REPORT.json",R)
  files={p.relative_to(out).as_posix():S.entry(p)for p in sorted(out.rglob("*"))if p.is_file()};ai=S.put(out/"ALL_ARTIFACTS.json",dict(files=files,count=len(files)))
  hp=S.put(out/"HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ai,index=R.get("index"),actual_receipt=R.get("actual_receipt"),native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
