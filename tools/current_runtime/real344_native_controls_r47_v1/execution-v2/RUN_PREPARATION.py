import pathlib,json,os,sys,types
P=pathlib.Path
here=P(__file__).absolute().parent;q=json.loads((here/"REQUEST.json").read_bytes())
S=types.ModuleType("_exact_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
for n,p in q["controls"].items():S.read(here/n,p)
repo=P(q["preparation_directory"]);S.read(repo/"PREPARE_FOR_NUMERIC.v2.py",q["entry"])
S.read(repo/"PREPARATION_INPUTS.v2.json",q["inputs"])
out=P(q["actual_output"]);out.mkdir(parents=True,exist_ok=False)
env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
rp,r=S.run_bounded(q["stage"],repo,out,here,env,{"repository_inputs":{"PREPARE_FOR_NUMERIC.v2.py":q["entry"],"PREPARATION_INPUTS.v2.json":q["inputs"]}})
R=dict(schema="r47.real344.native-preparation-actual.v1",status="PASS"if r["exit_code"]==0 and r["observation_check"]and r["output_complete"]and not r["supervisor_timeout"]and r["error"]is None else"FAIL",receipt=rp,preparation_output=q["preparation_output"],worker_executed=False,compiler=None,native=None,Torch=None)
S.put(out/"FINAL_REPORT.json",R);print(json.dumps(R,sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS"else 1)
