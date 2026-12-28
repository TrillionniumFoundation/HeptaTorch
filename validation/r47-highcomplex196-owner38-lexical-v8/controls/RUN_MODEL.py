"""Run one high-complex source-model task through the unchanged operator supervisor."""
import argparse,hashlib,json,os,sys,time,traceback,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--mode",required=True,choices=("numerical","owner"));a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 here=Path(__file__).absolute().parent;manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes());cfg=json.loads((here/"RUN_MODEL_INPUTS.json").read_bytes())
 need(cfg["schema"]=="r47.highcomplex196.bounded-model-inputs.v1","explicit model execution contract")
 for name,e in manifest["files"].items():need(pin((here/name).read_bytes())==e,"whole model control "+name)
 mode=cfg["modes"][a.mode];out=Path(mode["actual_output"]);need(not out.exists(),"fresh actual execution output");out.mkdir(parents=True)
 def put(name,value):
  b=value if isinstance(value,bytes)else enc(value);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole actual output");return dict(path=str(p),**pin(b))
 R=dict(schema="r47.highcomplex196.bounded-model-actual.v1",mode=a.mode,status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None,source_gate_qualification=None)
 try:
  S=types.ModuleType("_fixed_highcomplex_model_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  stage=mode["stage"];R["stage"]=stage
  receipt,actual=S.run_bounded(stage,here,out,here,env,dict(repository_inputs={"MODEL_CONTROLLER.py":manifest["files"]["MODEL_CONTROLLER.py"]}))
  R["actual_receipt"]=receipt
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"complete observed actual0 model stage")
  modelout=Path(mode["model_output"]);rr=S.read(modelout/"REPORT.json");report=json.loads(rr)
  need(report["status"]=="PASS_HIGHCOMPLEX196_"+a.mode.upper()+"_SOURCE_MODEL_ONLY"and report["all_inputs_unchanged"]is True,"complete model terminal")
  for key in("compiler_executed","native_executed","Torch_executed"):need(report[key]is False,"model-only scope "+key)
  need(report["original196_qualification"]is None and report["source_gate_qualification"]is None,"no native or source-gate qualification transfer")
  proof=report["proof"];packed=S.read(proof["file"]["path"],proof["file"]);raw=zlib.decompress(packed);need(pin(raw)==proof["decoded"],"complete decoded model proof")
  value=json.loads(raw);need(value["controls"]==report["controls"]and value["status"]==report["model_status"],"whole proof/report agreement")
  if a.mode=="numerical":need(value["counts"]=={"cases":196,"backwards":588,"success":496,"expected_error":92},"original196 complete numerical population")
  else:need(value["all_original_tables_and_descriptors_exact"]is True,"original Owner inputs remain exact")
  R.update(status="PASS_ACTUAL_HIGHCOMPLEX196_"+a.mode.upper()+"_SOURCE_MODEL_ONLY",model_report=dict(path=str(modelout/"REPORT.json"),**pin(rr)),model_handoff=S.entry(modelout/"HANDOFF.json"),model_proof=proof,controls=report["controls"],counts=report.get("counts"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_HIGHCOMPLEX196_"+a.mode.upper()+"_SOURCE_MODEL_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=put("FINAL_REPORT.json",R)
  files={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=files,files_count=len(files),bytes=sum(e["bytes"]for e in files.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],mode=a.mode,report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),model_report=R.get("model_report"),model_proof=R.get("model_proof"),original196_qualification=None,source_gate_qualification=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,controls=R.get("controls"),counts=R.get("counts")),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
