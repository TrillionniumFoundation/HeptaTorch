"""Run the unchanged, source-bound eight-case readiness fixture under its original limits."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def limits():
 os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
q=json.loads((W/"INPUTS.json").read_bytes());restored=[]
for row in q["files"]:
 raw=row["raw"].encode();assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["sha"]
 path=W/row["target"];path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
 restored.append(dict(path=row["target"],sha=row["sha"],**pin(raw)))
out=W/"process";out.mkdir()
args=[sys.executable,"-I","-S","-B",str(W/"checks/TEST_OWNED_READY_WAIT.py")]
save(out/"START.json",dict(args=args,source_inputs=restored,cpu_seconds=15,alarm_seconds=30,outer_seconds=35,address_space_bytes=268435456))
before=resource.getrusage(resource.RUSAGE_CHILDREN);started=time.monotonic();timed_out=False
with (out/"stdout.txt").open("xb")as so,(out/"stderr.txt").open("xb")as se:
 child=subprocess.Popen(args,cwd=W/"checks",stdout=so,stderr=se,preexec_fn=limits)
 try:code=child.wait(timeout=35)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
after=resource.getrusage(resource.RUSAGE_CHILDREN)
terminal=dict(pid=child.pid,exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,
 children_user_seconds=after.ru_utime-before.ru_utime,children_system_seconds=after.ru_stime-before.ru_stime,
 cumulative_children_maxrss_KiB=after.ru_maxrss,reaped=child.poll()is not None,
 stdout=pin((out/"stdout.txt").read_bytes()),stderr=pin((out/"stderr.txt").read_bytes()))
save(out/"TERMINAL.json",terminal)
assert code==0 and not timed_out and (out/"stderr.txt").read_bytes()==b""
result=json.loads((out/"stdout.txt").read_bytes())
assert result==json.loads((W/"checks/OWNED_READY_WAIT_CHECKS.json").read_bytes())
assert result["check_count"]==8 and all(x["pass_"]and x["actual_fork"]and x["actual_wait4_reaped"]and x["all_streams_EOF"]for x in result["checks"])
for row in q["files"]:assert (W/row["target"]).read_bytes()==row["raw"].encode()
review=dict(schema="heptatorch.source147.v14.root-exact-readiness-fixture-replay.v1",
 status="PASS_UNCHANGED_EIGHT_REAL_CHILD_BOUNDARY_CASES",exact_inputs=restored,resource_limits=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,address_space_bytes=268435456),
 actual_terminal=terminal,complete_actual_fixture_result=result,all_input_bytes_unchanged=True,
 complete_SOURCE_executed=False,native_executed=False,models_executed=False,full_SOURCE_admission=None)
review_pin=save(W/"ROOT_ACTUAL_REVIEW.json",review)
print(json.dumps(dict(status=review["status"],checks=8,terminal=terminal,report=review_pin)))
