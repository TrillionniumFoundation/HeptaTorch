import hashlib,json,os,pathlib,sys,types
P=pathlib.Path;here=P(__file__).absolute().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
cm=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
for name,e in cm["files"].items():assert pin((here/name).read_bytes())==e
q=json.loads((here/"REQUEST.json").read_bytes());repo=P(q["controls"]);S=types.ModuleType("_original_graph_request_model_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
out=P(q["actual_output"]);out.mkdir(parents=True,exist_ok=False)
env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","XDG_RUNTIME_DIR":"/run/user/"+str(os.getuid()),"DBUS_SESSION_BUS_ADDRESS":"unix:path=/run/user/"+str(os.getuid())+"/bus"}
stage=q["stage"];cfg={"repository_inputs":{stage["script"]:S.entry(repo/stage["script"])}}
rp,r=S.run_bounded(stage,repo,out,here,env,cfg)
ok=r["exit_code"]==0 and r["observation_check"]and r["output_complete"]and not r["supervisor_timeout"]and r["error"]is None
report={"status":"PASS_ACTUAL_GRAPH_REQUEST_LIFECYCLE_MODEL"if ok else"FAIL_ACTUAL_GRAPH_REQUEST_LIFECYCLE_MODEL","receipt":rp,"compiler_executed":False,"native_executed":False}
if ok:
 h=S.entry(P(q["output"])/"HANDOFF.json");H=json.loads(S.read(h["path"],h));assert H["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL";report["handoff"]=h
z=S.put(out/"FINAL_REPORT.json",report);print(json.dumps({"report":z,"status":report["status"]},sort_keys=True),flush=True)
raise SystemExit(0 if ok else 1)
