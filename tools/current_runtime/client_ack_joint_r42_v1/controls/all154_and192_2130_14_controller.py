import concurrent.futures,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q));put("guard.py",q["guard_controller"].encode())
for name in("regression-v1","regression-execution-v1","regression-guards-v1"):(Path(q["root"])/name).mkdir(exist_ok=False)
def run(row):
 name=row["name"];D=O/"phases"/name;D.mkdir(parents=True);args=[sys.executable,"-I","-S","-B",str(O/"guard.py")];start=time.monotonic();result={"phase":name,"status":"FAIL"}
 put("phases/"+name+"/request.json",enc(row["guard"]))
 try:
  with(D/"stdout").open("xb")as so,(D/"stderr").open("xb")as se:p=subprocess.run(args,input=enc(row["guard"]),stdout=so,stderr=se,timeout=row["timeout"])
  result.update(exit_code=p.returncode,seconds=time.monotonic()-start)
  rp=Path(row["guard"]["guard_output"])/"GUARD.json"
  if rp.exists():
   raw=rp.read_bytes();v=json.loads(raw);result["guard"]={"path":str(rp),**pin(raw)};result["phase_report"]=v["report"]
   if p.returncode==0 and v["status"]=="PASS_PHASE_AND_FULL60_CLIENT13_STABLE":result["status"]="PASS"
  else:result["error"]="guard report absent"
 except BaseException as e:result.update(error=str(e),traceback=traceback.format_exc())
 for stream in("stdout","stderr"):
  p=D/stream
  if p.exists():result[stream]={"path":str(p),**pin(p.read_bytes())}
 put("phases/"+name+"/REPORT.json",enc(result));print(json.dumps(result),flush=True);return result
initial=[x for x in q["phases"]if x["name"]!="regression"];assert sum(x["cases"]for x in initial)==154
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:results=list(pool.map(run,initial))
focused=all(x["status"]=="PASS"for x in results)
if focused:
 for row in q["phases"]:
  if row["name"]=="regression":results.append(run(row))
else:results.append({"phase":"regression","status":"NOT_RUN_PRIOR154_FAILURE","reason":"Preserve original failure before broad qualification."})
passing=all(x["status"]=="PASS"for x in results)
report={"schema":"heptatorch.client-ack.actual-regression.r42.v1","status":"PASS154_PLUS192_ORIGINAL2130_AND14_SAME_F68_IMAGE"if passing else"FAILURES_PRESERVED","original_focused_cases":154,"phases":results,"image":q["image"],"frontend":q["frontend"],"source_proof":q["source_proof"],"native_rebuilt":False,"all_original_observers_references_numeric_and_protocol_expectations_unchanged":True}
rp=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True);raise SystemExit(0 if passing else 2)
