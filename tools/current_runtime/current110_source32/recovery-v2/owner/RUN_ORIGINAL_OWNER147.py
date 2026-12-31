#!/usr/bin/env python3
"""Run the entire original Owner callable on the new147 union, preserving its budget.
No model, VM, source function, case, or returned record is modified.
"""
import argparse, hashlib, json, os, resource, signal, stat, subprocess, sys, time, types, zlib
from pathlib import Path
PINS={
 "reader":dict(bytes=10028,sha256="cb4678d388a1731ed1034c0919efdfe7a09096b58ff6a2a92077cf776c7a210f"),
 "OWNER_MODEL.py":dict(bytes=30908,sha256="65b1966bdea5866418c5951aba632a742f7312b1d0372722d763cc56faff5b3e"),
 "SOURCE_MODEL.original.py":dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"),
 "ACTUAL_CASE991_SNAPSHOT.json":dict(bytes=24010,sha256="9940a27088e92f5a6f087e4b54c5bfa2bc77ceb42d8b03fa1577e5e44bfe9a56"),
 "ACTUAL_CASE991_WIRE.json":dict(bytes=29797,sha256="ddfba64799abf0472113308b43e52bf20fa7f9861cb19e9786dd9650c550c239"),
 "ACTUAL_NAMED_CASES.json":dict(bytes=55359,sha256="d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214"),
 "baseline":dict(bytes=15614669,sha256="b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"),
 "union":dict(bytes=5745332,sha256="e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"),
 "semantic":dict(bytes=15713632,sha256="45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"),
 "bridge_report":dict(bytes=8747,sha256="3656ca7230ba80c35641a902a1786158bf25e12a3fc4fdab744082b1bfafd276"),
 "old_owner":dict(bytes=3033625,sha256="c1fd7a73457beba787b04168f19328284cf111f95b7e8c127076d1d1536899d4"),
 "old_report":dict(bytes=21322,sha256="04fed84fee7bf011d4028859d4e665e79e700620cd5e12d39b462c80d556bb4b")
}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(path,raw):
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,"entire create-only output");return dict(path=str(path),**pin(raw))
def module(raw,name):
 m=types.ModuleType(name);m.__file__="/fixed-input/"+name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def difference(a,b,path=""):
 if type(a)is not type(b):return [dict(path=path,before=a,after=b)]
 if isinstance(a,dict):
  rows=[]
  for k in sorted(set(a)|set(b)):
   p=path+"/"+k.replace("~","~0").replace("/","~1")
   if k not in a:rows.append(dict(path=p,before_absent=True,after=b[k]))
   elif k not in b:rows.append(dict(path=p,before=a[k],after_absent=True))
   else:rows.extend(difference(a[k],b[k],p))
  return rows
 if isinstance(a,list):
  if len(a)!=len(b):return [dict(path=path,before=a,after=b)]
  return [r for i,(x,y)in enumerate(zip(a,b))for r in difference(x,y,path+"/"+str(i))]
 return []if a==b else[dict(path=path,before=a,after=b)]

def child(request_path):
 q=json.loads(Path(request_path).read_bytes());resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 started=time.monotonic_ns();cpu=time.process_time_ns();out=Path(q["output"])/"result";need(not out.exists(),"fresh Owner result");out.mkdir()
 raw=Path(q["inputs"]["reader"]).read_bytes();need(pin(raw)==PINS["reader"],"fixed complete original reader");R=module(raw,"fixed_input_reader");read=R.Reader()
 inputs={name:read.read(q["inputs"][name],identity)for name,identity in PINS.items()}
 old_report=json.loads(inputs["old_report"]);need(old_report["original_resource"]==dict(cpu_seconds=115,memory_max_bytes=2147483648,wall_alarm_seconds=120),"original Owner115/120/2GiB budget")
 B=json.loads(inputs["bridge_report"])
 need(B["status"]=="PASS_COMPLETE_SOURCE_SEMANTIC147_PREPARATION_ONLY"and B["current_union_function_count"]==147 and B["unchanged_helper_count"]==14,"actual exact147 construction report")
 for role,output in(("union","OWNER147_UNION_SPEC.json"),("semantic","CURRENT_SEMANTIC_VIEW.hepta")):
  need({k:B["outputs"][output][k]for k in("bytes","sha256")}==pin(inputs[role]),"entire actual bridge output "+role)
 U=json.loads(inputs["union"]);need(U["parent_runtime"]==PINS["baseline"]and U["current_semantic"]==PINS["semantic"]and len(U["functions"])==147 and len(U["new_helpers"])==14,"full new union endpoint and population")
 put(out/"INPUTS.before.json",enc(dict(rows=list(read.rows.values()),resource=old_report["original_resource"],model=pin(inputs["OWNER_MODEL.py"]))))
 M=module(inputs["OWNER_MODEL.py"],"complete_original_owner_model")
 model_start=time.monotonic_ns();model_cpu=time.process_time_ns()
 result=M.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])
 model_elapsed=time.monotonic_ns()-model_start;model_cpu_used=time.process_time_ns()-model_cpu
 current_raw=enc(result);current_row=put(out/"COMPLETE_OWNER147_RETURNED.json",current_raw)
 compressed_row=put(out/"COMPLETE_OWNER147_RETURNED.json.zlib",zlib.compress(current_raw,9))
 previous=R.parse(inputs["old_owner"]);diff=difference(previous,R.parse(current_raw));delta_row=put(out/"COMPLETE_OWNER134_TO147_DIFFERENCE.json",enc(diff))
 inputs_stable=read.finish()
 passed=result.get("status")=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT"
 report=dict(schema="heptatorch.current110.original-owner147.actual-model.v2",status="PASS_ORIGINAL_COMPLETE_OWNER147_MODEL_ONLY"if passed else"FAIL_ORIGINAL_COMPLETE_OWNER147_MODEL",
  whole_original_model=pin(inputs["OWNER_MODEL.py"]),whole_original_vm=pin(inputs["SOURCE_MODEL.original.py"]),original_model_and_vm_byte_identical=True,
  source_parent=pin(inputs["baseline"]),current_semantic=pin(inputs["semantic"]),current147_union=pin(inputs["union"]),
  original_owner134=pin(inputs["old_owner"]),original_owner134_report=pin(inputs["old_report"]),current_owner= current_row,
  compressed_current_owner=compressed_row,complete_difference=delta_row,complete_difference_count=len(diff),complete_difference_paths=[r["path"]for r in diff],
  comparison_normalized=False,all_original_cases_and_assertions_reexecuted=True,actual_executed_helper_count=len(result.get("complete_real_helpers",{})),
  original_resource=old_report["original_resource"],inputs=inputs_stable,ordered_reads=2*len(inputs_stable),
  owner_cpu_ns=model_cpu_used,owner_elapsed_ns=model_elapsed,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-started,
  maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  compiler_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],returned_status=result.get("status"),owner_cpu_ns=model_cpu_used,owner_elapsed_ns=model_elapsed,difference_count=len(diff)),sort_keys=True),flush=True)
 return 0 if passed else 1

def parent(request_path):
 qraw=Path(request_path).read_bytes();q=json.loads(qraw);out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"fresh complete model execution");out.mkdir()
 put(out/"REQUEST.original.json",qraw);put(out/"CONTROL.original.py",Path(__file__).read_bytes())
 start=time.monotonic_ns()
 with(out/"stdout.log").open("xb")as stdout,(out/"stderr.log").open("xb")as stderr:
  process=subprocess.Popen([sys.executable,"-B","-I",str(Path(__file__).resolve()),"--child",str(Path(request_path).resolve())],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
  timed_out=False
  while True:
   pid,status,usage=os.wait4(process.pid,os.WNOHANG)
   if pid:break
   if time.monotonic_ns()-start>125000000000:
    timed_out=True;os.killpg(process.pid,signal.SIGKILL);pid,status,usage=os.wait4(process.pid,0);break
   time.sleep(.05)
  code=os.waitstatus_to_exitcode(status);process.returncode=code
  stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 elapsed=time.monotonic_ns()-start
 row=dict(schema="heptatorch.current110.original-owner147.actual-parent.v2",child_pid=pid,wait_status=status,exit_code=code,wall_timeout=timed_out,
  signal=-code if code<0 else None,elapsed_ns=elapsed,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maximum_rss_kib=usage.ru_maxrss,
  original_child_resource=dict(cpu_seconds=115,wall_alarm_seconds=120,memory_max_bytes=2147483648),parent_wall_limit_seconds=125,
  request=pin(qraw),controller=pin(Path(__file__).read_bytes()),stdout=pin((out/"stdout.log").read_bytes()),stderr=pin((out/"stderr.log").read_bytes()),
  model_completed=(out/"result/REPORT.json").is_file(),native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 put(out/"WAIT4.json",enc(row));print(json.dumps(row,sort_keys=True))
 return 0 if code==0 and not timed_out else 1
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--child");p.add_argument("--request");a=p.parse_args()
 raise SystemExit(child(a.child)if a.child else parent(a.request))
