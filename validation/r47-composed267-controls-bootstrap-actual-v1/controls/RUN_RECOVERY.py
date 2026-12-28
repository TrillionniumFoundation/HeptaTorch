"""Run only the complete58 recovery bootstrap under its declared source-stage resources."""
import hashlib,json,os,pathlib,sys,time,traceback,types
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated Python")
 here=P(__file__).absolute().parent;q=json.loads((here/"REQUEST.json").read_bytes());cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in cm["files"].items():need(pin((here/n).read_bytes())==e,"actual control "+n)
 S=types.ModuleType("_exact_original_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
 exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
 repo=P(q["package"]);out=P(q["actual_output"]);need(not out.exists(),"fresh actual output");out.mkdir(parents=True)
 R=dict(schema="r47.composed267.actual-controls-recovery.v1",status="STARTING",new_local_execution=True,GitHub_execution=False,source_gate_reexecuted=False,models_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,started_time_ns=time.time_ns())
 try:
  need({p.relative_to(repo).as_posix()for p in repo.rglob("*")if p.is_file()}==set(q["package_files"]),"complete90 package membership")
  for n,e in q["package_files"].items():S.read(repo/n,e)
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
  rp,actual=S.run_bounded(q["stage"],repo,out,here,env,{"repository_inputs":{"PREPARE_CONTROLS.py":q["package_files"]["PREPARE_CONTROLS.py"]}})
  R["actual_receipt"]=rp
  need(actual["exit_code"]==0 and actual["observation_check"]is True and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"complete bootstrap full0")
  recovered=P(q["restored_output"]);rpath=recovered/"RECOVERY_REPORT.json";r=json.loads(S.read(rpath));inputs=json.loads(S.read(repo/"SOURCE_INPUTS.json",q["package_files"]["SOURCE_INPUTS.json"]))
  need(r["status"]=="PASS_EXACT58_SOURCE_CONTROLS_RECOVERY_ONLY" and r["logical_controls"]==58 and r["original_fixed_dependencies"]==55 and r["all_original_control_bytes_unchanged"],"exact bootstrap contract")
  need(all(r[k]is False for k in("original_reference_json_reencoded","source_gate_reexecuted","models_reexecuted","compiler_executed","native_executed","Torch_executed")),"scope unchanged")
  need(set(r["controls"])==set(inputs["logical_controls"]),"complete58 identities")
  for n,e in inputs["logical_controls"].items():
   p=recovered/"controls"/n;b=S.read(p,e);need(r["controls"][n]==dict(path=str(p),**pin(b)),"whole restored identity")
  need({p.relative_to(recovered/"controls").as_posix()for p in(recovered/"controls").rglob("*")if p.is_file()}==set(inputs["logical_controls"]),"exact restored member set")
  for n,e in q["package_files"].items():S.read(repo/n,e)
  R.update(status="PASS_ACTUAL_EXACT58_CONTROLS_RECOVERY_ONLY",recovery_report=S.entry(rpath),source_controller=inputs["source_controller"],all90_package_files_read=True,all58_restored_files_read=True,original55_dependencies_unchanged=True,complete_reference=inputs["logical_controls"]["high196/COMPLETE_ORIGINAL196.json"],old_source_qualification_transferred=False)
 except BaseException as e:R.update(status="FAIL_ACTUAL_CONTROLS_RECOVERY_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=S.put(out/"FINAL_REPORT.json",R)
  files={p.relative_to(out).as_posix():S.entry(p)for p in sorted(out.rglob("*"))if p.is_file()};ai=S.put(out/"ALL_ARTIFACTS.json",dict(files=files,count=len(files)))
  hp=S.put(out/"HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ai,actual_receipt=R.get("actual_receipt"),recovery_report=R.get("recovery_report"),source_gate=None,native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_EXACT58_CONTROLS_RECOVERY_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
