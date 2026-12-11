#!/usr/bin/env python3
"""One bounded post-model recorded-file audit; never launch a numerical model."""
import hashlib,json,pathlib,subprocess,sys,time
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"negative-softmax1251-four-models-readback-controller-v1"
MAIN=B/"negative-softmax1251-main1576-model-v1"
READER=B/"continuation-inputs/read-negative-softmax1251-four-models-v1.py"
PIN="1e8b6041ad231c12128eefba3b76be4c64a19eee17eb8b17495ac57966f48c30"
SOURCE="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
def save(name,obj):
 with (O/name).open("x")as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def main():
 if O.exists():raise ValueError("unique readback controller output already exists")
 O.mkdir()
 saved=dict(schema="heptatorch.bounded-model-record-readback-controller.v1",
  main_job_id="1a265b8a0ab-10ced-9929",
  sibling_jobs=["1a265b8adbf-10ced-992a","1a265b8b407-10ced-992b","1a265b8bcf4-10ced-992c"],
  source_sha256=SOURCE,record_reader_sha256=PIN,
  original_model_budgets_unchanged=[5400,5400,3600,3600],
  numerical_processes_started=0,native_processes_started=0,
  retry=False,model_results_do_not_replace_authoritative_terminal_receipts=True)
 save("contract.json",saved)
 deadline=time.monotonic()+5400;next_log=0
 while True:
  if (MAIN/"failure.json").exists()and not(MAIN/"report.json").exists():
   raise ValueError("original main failed before final report; no restart")
  p=MAIN/"report.json"
  if p.exists():
   st=p.stat();raw=p.read_bytes();after=p.stat()
   if (st.st_ino,st.st_size,st.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns):
    try:report=json.loads(raw)
    except (UnicodeDecodeError,json.JSONDecodeError):report=None
    if report is not None:
     if report.get("status")!="PASS_COMPLETE_FIXED1576_FORWARD_HIA_MODEL_ONLY"or report.get("source_sha256")!=SOURCE or report.get("cases")!=1576:
      raise ValueError("original main report not complete same-source PASS; no restart")
     break
  now=time.monotonic()
  if now>=deadline:raise TimeoutError("bounded post-model waiting elapsed; original job not modified")
  if now>=next_log:
   print(json.dumps({"stage":"waiting-original-main9929-final-report","native_started":False}),flush=True);next_log=now+120
  time.sleep(5)
 reader=READER.read_bytes()
 if hashlib.sha256(reader).hexdigest()!=PIN:raise ValueError("record reader whole bytes")
 started=time.monotonic()
 with (O/"readback.stdout").open("xb")as stdout,(O/"readback.stderr").open("xb")as stderr:
  done=subprocess.run([sys.executable,"-I","-S","-B",str(READER)],stdout=stdout,stderr=stderr,timeout=1800)
 process=dict(exit_code=done.returncode,seconds=time.monotonic()-started,
  argv=[sys.executable,"-I","-S","-B",str(READER)])
 for kind in ("stdout","stderr"):
  data=(O/("readback."+kind)).read_bytes();process[kind]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
 save("readback-process.json",process)
 if done.returncode:raise ValueError("independent recorded-file readback failed; no restart")
 result=B/"negative-softmax1251-four-models-readback-v1/report.json"
 data=result.read_bytes();actual=json.loads(data)
 if actual["status"]!="PASS_INDEPENDENT_COMPLETE_RECORDED_FOUR_MODEL_FILES_ONLY":raise ValueError("readback status")
 save("report.json",saved|{"status":"PASS_FOUR_MODELS_RECORDED_FILE_READBACK_CONTROLLER_ONLY",
       "readback_report_sha256":hashlib.sha256(data).hexdigest(),"main_report_sha256":hashlib.sha256(raw).hexdigest()})
 print(json.dumps({"status":"PASS_RECORDED_FILES_ONLY","readback_report_sha256":hashlib.sha256(data).hexdigest()}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as e:
  if O.exists()and not(O/"failure.json").exists():
   save("failure.json",{"status":"FAIL_POST_MODEL_RECORDED_FILE_READBACK_ONLY","exception":type(e).__name__,"message":str(e),"numerical_model_restarted":False,"native_executed":False})
  raise
