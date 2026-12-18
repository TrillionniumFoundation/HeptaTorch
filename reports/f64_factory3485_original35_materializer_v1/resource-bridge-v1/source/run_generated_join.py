"""One local ordinary-Python source join with preserved complete process records."""
from pathlib import Path
import hashlib,json,os,resource,subprocess,sys,time
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"generated-join-process-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def write(p,b):
 with p.open("xb") as f:f.write(b)
 if p.read_bytes()!=b:raise ValueError("complete control write")
def limit():
 os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
 os.nice(10);resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
 resource.setrlimit(resource.RLIMIT_CPU,(300,300))
def main():
 if OUT.exists():raise ValueError("fresh exclusive source-join attempt")
 OUT.mkdir();inputs={}
 for p in [ROOT/"full_generated_join.py",Path(__file__).resolve(),ROOT/"source-check-v1/full-generated-replay-inverse.json"]:
  inputs[str(p)]=pin(p.read_bytes());write(OUT/p.name,p.read_bytes())
 command=[sys.executable,"-I","-S","-B",str(ROOT/"full_generated_join.py"),str(OUT/"proof")]
 request=dict(command=command,wall_seconds=300,cpu_seconds=300,memory_max_bytes=4294967296,
  cpu_count=1,nice=10,numerical_execution=False,actual_cold_profile_supplied=False,
  original_numeric_budgets_unchanged=True,executed_sources=inputs)
 write(OUT/"request.json",js(request));start=time.monotonic();timed_out=False
 with (OUT/"stdout").open("xb") as stdout,(OUT/"stderr").open("xb") as stderr:
  p=subprocess.Popen(command,cwd=ROOT,stdout=stdout,stderr=stderr,preexec_fn=limit,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"))
  try:code=p.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timed_out=True;p.kill();code=p.wait()
 elapsed=time.monotonic()-start
 terminal=dict(returncode=code,timed_out=timed_out,seconds=elapsed,
  max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
  stdout=dict(**pin((OUT/"stdout").read_bytes()),eof=True),
  stderr=dict(**pin((OUT/"stderr").read_bytes()),eof=True),
  source_only=True,native_executed=False,Torch_executed=False,actual_cold_profile_supplied=False)
 write(OUT/"terminal.json",js(terminal));print(json.dumps(terminal,sort_keys=True))
 sys.stdout.write((OUT/"stdout").read_text())
 sys.stderr.write((OUT/"stderr").read_text())
 if any(pin(Path(path).read_bytes())!=expected for path,expected in inputs.items()):
  raise ValueError("executed producer changed")
 if code or timed_out or terminal["stderr"]["bytes"]:raise SystemExit(code or 1)
if __name__=="__main__":main()

