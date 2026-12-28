"""Execute the isolated integration reader under original source resource limits."""
import hashlib,json,os,pathlib,sys,types,time,traceback
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 here=P(__file__).absolute().parent;q=json.loads((here/"REQUEST.json").read_bytes());cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in cm["files"].items():assert pin((here/n).read_bytes())==e,n
 out=P(q["actual_output"]);assert not out.exists();out.mkdir(parents=True)
 S=types.ModuleType("_fixed_original_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
 exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
 result=dict(schema="r47.ci18.actual-integration-reader-execution.v1",status="STARTING",compiler_executed=False,native_executed=False,GitHub_execution=False,started_time_ns=time.time_ns())
 try:
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
  rp,a=S.run_bounded(q["stage"],here,out,here,env,{"repository_inputs":{"SOURCE_READER_CHECK.py":cm["files"]["SOURCE_READER_CHECK.py"]}});result["actual_receipt"]=rp
  assert a["exit_code"]==0 and a["output_complete"]and not a["supervisor_timeout"]and a["observation_check"]and a["error"]is None,"actual reader0"
  e=S.entry(P(q["reader_output"])/"REPORT.json");v=json.loads(S.read(e["path"],e))
  assert v["status"]=="PASS_ACTUAL_COMPLETE_HISTORY_INTEGRATION_READER"
  result.update(status="PASS_ACTUAL_COMPLETE_HISTORY_READER_EXECUTION",reader_report=e,integration=v["integration"])
 except BaseException as e:result.update(status="FAIL_ACTUAL_COMPLETE_HISTORY_READER_EXECUTION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  result["finished_time_ns"]=time.time_ns();rp=S.put(out/"FINAL_REPORT.json",result)
  ai=S.put(out/"ALL_ARTIFACTS.json",dict(files={p.relative_to(out).as_posix():S.entry(p)for p in sorted(out.rglob("*"))if p.is_file()}))
  hp=S.put(out/"HANDOFF.json",dict(status=result["status"],report=rp,actual_receipt=result.get("actual_receipt"),artifacts=ai))
  print(json.dumps(dict(status=result["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_ACTUAL_COMPLETE_HISTORY_READER_EXECUTION"else 1
if __name__=="__main__":raise SystemExit(main())
