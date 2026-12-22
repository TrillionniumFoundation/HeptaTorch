import argparse,importlib.util,json,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument("--profile",type=Path,required=True);p.add_argument("--plan",type=Path,required=True);p.add_argument("--observer",type=Path,required=True);p.add_argument("--worker",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
spec=importlib.util.spec_from_file_location("reader",Path("/var/tmp/HeptaTorch-contiguous-r38-v1/frozen-v2/source/runner.py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a.output.mkdir(parents=True,exist_ok=False);watch={}
def bind(path,pin=None):
 b,r=m.read(path,pin);watch[r["path"]]=r;return b
profile=json.loads(bind(a.profile));cases=json.loads(bind(a.plan,profile["plan"]));bind(a.observer,profile["observer"]);bind(a.worker,profile["worker"]);bind(Path(__file__))
assert len(cases)==16
for n,pin in profile["modules"].items():bind(Path(profile["bindings"])/n,pin)
for pin in profile["products"].values():bind(Path(pin["path"]),pin)
m.put(a.output/"inputs-before.json",m.js(watch));rows=[];processes=[];lifetime=True
with(a.output/"case-results.jsonl").open("xb")as stream:
 for index,case in enumerate(cases):
  out=a.output/"cases"/case["id"];out.parent.mkdir(parents=True,exist_ok=True)
  request={"argv":[sys.executable,"-I","-S","-B",str(a.worker),"--mode","native","--profile",str(a.profile),"--plan",str(a.plan),"--observer",str(a.observer),"--index",str(index),"--output",str(out)],"cwd":str(a.output),"env":{"PATH":"","PYTHONDONTWRITEBYTECODE":"1"},"timeout_seconds":90}
  m.put(out.parent/(case["id"]+".request.json"),m.js(request))
  done=subprocess.run(request["argv"],capture_output=True,cwd=request["cwd"],env=request["env"],timeout=request["timeout_seconds"])
  m.put(out.parent/(case["id"]+".stdout.bin"),done.stdout);m.put(out.parent/(case["id"]+".stderr.bin"),done.stderr)
  terminal={"exit_code":done.returncode,"stdout_eof":True,"stderr_eof":True,"stdout_bytes":len(done.stdout),"stdout_sha256":m.sha(done.stdout),"stderr_bytes":len(done.stderr),"stderr_sha256":m.sha(done.stderr)}
  m.put(out.parent/(case["id"]+".terminal.json"),m.js(terminal));assert done.returncode==0 and not done.stderr
  row=json.loads(done.stdout);assert row["semantic"]["case_id"]==case["id"];stream.write(m.line(row));stream.flush();rows.append(row);processes.append(terminal)
  for check in row["native_checks"]:
   lifetime=lifetime and (check["status"]=="REJECTED"and check["native_status"]==1 if check["stage"]=="released_handle"else check["audit"]is True)
  print(json.dumps({"completed":index+1,"cases":16,"case":case["id"]}),flush=True)
after={}
for path,row in watch.items():
 _,now=m.read(path,row);assert now==row;after[path]=now
m.put(a.output/"inputs-after.json",m.js(after))
report={"schema":"heptatorch.gradient-layout-warning16.native-observations.v1","status":"COMPLETE_NATIVE_OBSERVATIONS","cases":16,"groups":sum(len(x["semantic"]["groups"])for x in rows),"native_processes":sum(len(x["transports"])for x in rows),"python_processes":16,"frames":sum(t["frames"]for r in rows for t in r["transports"]),"commands":sum(t["commands"]for r in rows for t in r["transports"]),"all_processes_exit_zero_dual_eof":True,"complete_input_bytes_nine_fields_unchanged":True,"released_public_handles_revoked_and_audits_pass":lifetime,"case_results":m.read(a.output/"case-results.jsonl")[1],"profile":m.read(a.profile)[1],"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False}
m.put(a.output/"report.json",m.js(report));print(json.dumps(report,sort_keys=True),flush=True)
