"""Run the high-rank half release SOURCE gate with original180s/2GiB limits."""
import hashlib,json,os,pathlib,sys,time,traceback,types
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 here=P(__file__).absolute().parent;cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in cm["files"].items():need(pin((here/n).read_bytes())==e,"frozen execution control")
 q=json.loads((here/"REQUEST.json").read_bytes());S=types.ModuleType("_original_release_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
 exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
 prep=json.loads(S.read(q["preparation"]["path"],q["preparation"]));repo=P(prep["controls_root"])
 for e in prep["files"].values():S.read(e["path"],e)
 out=P(q["actual_output"]);need(not out.exists(),"fresh actual output");out.mkdir(parents=True)
 R=dict(schema="r47.high-half-release.actual-source.v1",status="STARTING",started_time_ns=time.time_ns(),new_local_execution=True,GitHub_execution=False,compiler_executed=False,native_executed=False,actual_native=None)
 try:
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
  rp,a=S.run_bounded(q["stage"],repo,out,here,env,{"repository_inputs":{"SOURCE.py":prep["files"]["SOURCE.py"]}});R["actual_receipt"]=rp
  need(a["exit_code"]==0 and a["output_complete"]and not a["supervisor_timeout"]and a["observation_check"]and a["error"]is None,"actual SOURCE0")
  sp=S.entry(P(q["source_output"])/"REPORT.json");sr=json.loads(S.read(sp["path"],sp))
  need(sr["status"]=="PASS_HIGH_HALF_VIEW_RELEASE_SOURCE_ONLY"and sr["all64_original14_passed"]and sr["all_functions_and64_native_ssa_passed"]and sr["all_declarations_unique"],"original64/14/SSA")
  need(sr["complete82_forward_inverse"]and sr["complete28_forward_inverse"]and sr["all28_clients_unchanged"]and sr["all_inputs_unchanged"],"whole inverse and inputs")
  need(sr["changed_functions"]==["unifiedhalf2876_previous_tensor_row_release"]and sr["unchanged_function_count"]==4455,"one function")
  need(sr["counts_after"]==dict(functions=4456,blocks=44288,instructions=211235,external_calls=25064,unit_count=64),"exact release counts")
  I=json.loads(S.read(sr["source_index"]["path"],sr["source_index"]))
  for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(I[g])==n,"complete endpoints")
   for e in I[g].values():S.read(e["path"],e)
  for e in prep["files"].values():S.read(e["path"],e)
  R.update(status="PASS_ACTUAL_HIGH_HALF_RELEASE_SOURCE_ONLY",report=sp,source_index=sr["source_index"],assembly=sr["assembly"],counts_after=sr["counts_after"],model_summary=sr["model_summary"],all110_endpoint_files_read=True,all_controls_unchanged=True)
 except BaseException as e:R.update(status="FAIL_ACTUAL_HIGH_HALF_RELEASE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=S.put(out/"FINAL_REPORT.json",R)
  ai=S.put(out/"ALL_ARTIFACTS.json",dict(files={p.relative_to(out).as_posix():S.entry(p)for p in sorted(out.rglob("*"))if p.is_file()}))
  hp=S.put(out/"HANDOFF.json",dict(status=R["status"],report=rp,actual_receipt=R.get("actual_receipt"),artifacts=ai,source_index=R.get("source_index")))
  print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_HIGH_HALF_RELEASE_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
