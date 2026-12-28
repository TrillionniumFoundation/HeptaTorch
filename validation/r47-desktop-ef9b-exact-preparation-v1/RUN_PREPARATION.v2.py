"""Observe one fresh desktop input-materialization task under180s/2GiB."""
import hashlib,json,os,pathlib,socket,sys,time,traceback,types
P=pathlib.Path
EXPECTED={"bytes":16286,"sha256":"92429ac01b61cbbefa3c4e80bb51882df27fb2f9f82095bd5063564dd462b80c"}
SUPERVISOR={"bytes":18375,"sha256":"ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31"}
OBSERVER={"bytes":4251,"sha256":"dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B")
 base=P(__file__).absolute().parent;out=base/"actual-preparation-v2";need(not out.exists(),"fresh actual preparation output");out.mkdir()
 def put(n,v):
  b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=out/n
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole actual preparation output");return dict(path=str(p),**pin(b))
 R=dict(schema="r47.highcomplex196.desktop-preparation-observation.v1",status="STARTING",host_alias="desktop",hostname=socket.gethostname(),uid=os.getuid(),SOURCE_executed=False,model_executed=False,native_executed=False,old_qualification_transferred=False)
 try:
  raw=(base/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes();need(pin(raw)==SUPERVISOR and pin((base/"LOCAL_STAGE_ENTRY.py").read_bytes())==OBSERVER,"original supervisor and observer")
  need(pin((base/"PREPARE_INPUTS.v2.py").read_bytes())==EXPECTED,"fixed complete preparation controller")
  S=types.ModuleType("_highcomplex196_desktop_original_supervisor");S.__file__=str(base/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S;exec(compile(raw,S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(P(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  name="highcomplex196-desktop-preparation-v2";stage=dict(name=name,unit="heptatorch-r47-c188-"+name+"-followupv2.service",script="PREPARE_INPUTS.v2.py",command=["/usr/bin/python3","-I","-S","-B",str(base/"PREPARE_INPUTS.v2.py")],timeout_seconds=180,memory_max_bytes=2147483648)
  receipt,actual=S.run_bounded(stage,base,out,base,env,dict(repository_inputs={"PREPARE_INPUTS.v2.py":EXPECTED}));R["actual_receipt"]=receipt
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"complete bounded materialization actual0")
  report_path=base/"preparation-v2/REPORT.json";r=json.loads(S.read(report_path));need(r["status"]=="PASS_EXACT_DESKTOP_EF9B_AND_MODEL_INPUT_MATERIALIZATION_ONLY","complete input materialization terminal")
  R.update(status="PASS_ACTUAL_DESKTOP_INPUT_MATERIALIZATION_ONLY",materialization_report=S.entry(report_path),materialization_handoff=S.entry(base/"preparation-v2/HANDOFF.json"),elapsed_seconds=actual["elapsed_seconds"],actual_exit_code=0)
 except BaseException as e:R.update(status="FAIL_ACTUAL_DESKTOP_INPUT_MATERIALIZATION_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  rp=put("REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,actual_receipt=R.get("actual_receipt"),materialization_report=R.get("materialization_report"),SOURCE_executed=False,model_executed=False,native_executed=False))
  print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
