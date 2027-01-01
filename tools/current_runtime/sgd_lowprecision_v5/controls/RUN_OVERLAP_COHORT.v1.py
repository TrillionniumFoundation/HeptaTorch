#!/usr/bin/env python3
"""Run the remaining eleven declared cases once, with at most two child models."""
import argparse,concurrent.futures,hashlib,json,os,subprocess,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete recorded bytes")
 return pin(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),"new cohort identity");a.output.mkdir(parents=True)
 previous=a.root/"actual-overlap-source-v1/case-00";request_raw=(previous/"REQUEST.json").read_bytes();request=json.loads(request_raw);terminal=json.loads((previous/"TERMINAL.json").read_bytes())
 need(terminal["exit_code"]==0 and terminal["original_resource_gate_pass"]is True and terminal["reaped"]is True,"case00 is ended and is not repeated")
 need(request["limits"]==dict(AS=2147483648,CPU=90,child_wall=120,nice=19,outer_wall=150),"original per-case limits")
 controller=a.root/"controls/CHECK_OVERLAP.v1.py";need(pin(controller.read_bytes())["git_blob_sha"]=="129af7c90b4c47295ad921ae242ae27e54b6f45a","fixed full actual observer")
 cases=a.root/"overlap-plan-v1/PREDECLARED_CASES.json";need(pin(cases.read_bytes())["git_blob_sha"]=="4e6ee3c8d83d6f521320390de549ecb6bee553cd"and len(json.loads(cases.read_bytes())["cases"])==12,"complete predeclared twelve")
 controls={str(p):pin(p.read_bytes())for p in(controller,a.root/"controls/RUN_BOUNDED.py",a.root/"controls/CAPTURE_PUBLIC_CASE.v2.py",cases)}
 for i in range(1,12):need(not(a.root/"actual-overlap-source-v1"/f"case-{i:02d}").exists(),"no old process identity reused")
 plan=dict(schema="heptatorch.lowprecision-overlap12.exact-once-cohort.v1",old_case00_request=pin(request_raw),old_case00_terminal=pin((previous/"TERMINAL.json").read_bytes()),model_indices=list(range(1,12)),capture_indices=list(range(12)),max_parallel_models=2,controls=controls,model_limits=request["limits"],capture_limits=dict(CPU=30,child_wall=45,outer_wall=60,AS=268435456,nice=19),retries=0,aggregate_cgroup_qualification=False)
 save(a.output/"BATCH_REQUEST.json",enc(plan));began=time.monotonic()
 def launch(argv,out):
  before=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
  return dict(argv=argv,returncode=r.returncode,elapsed_seconds=time.monotonic()-before,stdout=save(out/"stdout.bin",r.stdout),stderr=save(out/"stderr.bin",r.stderr),wait_returned=True,both_pipes_EOF=True)
 def capture(i):
  original=a.root/"actual-overlap-source-v1"/f"case-{i:02d}";dest=a.root/"overlap-custody-v1"/f"case-{i:02d}"
  argv=["python3",str(a.root/"controls/RUN_BOUNDED.py"),"--output",str(dest),"--cpu","30","--wall","45","--outer","60","--memory","268435456","--","python3","-I","-B",str(a.root/"controls/CAPTURE_PUBLIC_CASE.v2.py"),"--input",str(original),"--output",str(dest/"result")]
  row=launch(argv,a.output/f"case-{i:02d}"/"capture-launch");row["capture_terminal"]=json.loads((dest/"TERMINAL.json").read_bytes());return row
 rows=[dict(case=0,model_reexecuted=False,capture=capture(0))]
 save(a.output/"case-00/ROW.json",enc(rows[0]))
 def run(i):
  output=a.root/"actual-overlap-source-v1"/f"case-{i:02d}";inner=list(request["argv"])
  need(inner[inner.index("--case")+1]=="0"and inner[inner.index("--output")+1]==str(previous/"result"),"exact original argument slots")
  inner[inner.index("--case")+1]=str(i);inner[inner.index("--output")+1]=str(output/"result")
  argv=["python3",str(a.root/"controls/RUN_BOUNDED.py"),"--output",str(output),"--cpu","90","--wall","120","--outer","150","--memory","2147483648","--"]+inner
  row=dict(case=i,model_reexecuted=False,launch=launch(argv,a.output/f"case-{i:02d}"/"model-launch"))
  row["terminal"]=json.loads((output/"TERMINAL.json").read_bytes());p=output/"result/REPORT.json"
  if p.exists():
   report=json.loads(p.read_bytes());row["report"]=pin(p.read_bytes());row["source_status"]=report["status"];row["frames"]=len(report["observations"]);row["failure"]=report.get("failure")
  else:row["source_status"]="NO_FINAL_REPORT"
  row["capture"]=capture(i);save(a.output/f"case-{i:02d}"/"ROW.json",enc(row));return row
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  jobs={pool.submit(run,i):i for i in range(1,12)}
  for future in concurrent.futures.as_completed(jobs):
   row=future.result();rows.append(row);print(json.dumps(dict(case=row["case"],status=row["source_status"],exit_code=row["terminal"]["exit_code"],CPU=row["terminal"]["child_total_CPU_seconds"],wall=row["terminal"]["elapsed_seconds"],complete_capture=row["capture"]["returncode"]==0)),flush=True)
 need(len(rows)==12 and all(pin(Path(p).read_bytes())==v for p,v in controls.items()),"all cases ended once and exact controls after")
 report=dict(schema=plan["schema"],status="COMPLETE_ALL_DECLARED_CASES_RECORDED",rows=sorted(rows,key=lambda x:x["case"]),wall_seconds=time.monotonic()-began,whole_case_population=12,old_case00_reexecuted=False,retry_count=0,aggregate_cgroup_qualification=False)
 save(a.output/"BATCH_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],cases=12,report=pin(enc(report)))),flush=True)
 return int(any(r.get("terminal",{}).get("original_resource_gate_pass",True)is not True or r["capture"]["returncode"]!=0 for r in rows))
if __name__=="__main__":raise SystemExit(main())
