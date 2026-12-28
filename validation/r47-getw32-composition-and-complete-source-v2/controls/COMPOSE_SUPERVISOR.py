import sys,os,json,pathlib,time,subprocess,resource,hashlib,signal
P=pathlib.Path;Q=json.loads("".join(sys.argv[1:]));O=P(Q["output"]);O.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,raw):
 p=O/n
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return dict(path=str(p),**pin(raw))
request=put("REQUEST.json",("".join(sys.argv[1:])).encode());put("SUPERVISOR.py",Q["supervisor_utf8"].encode());command=["/usr/bin/python3","-I","-S","-B","-c",Q["code_utf8"],*Q["input_chunks"],Q["code_utf8"]]
start=time.monotonic()
with (O/"stdout.log").open("xb")as out,(O/"stderr.log").open("xb")as err:
 child=subprocess.Popen(command,cwd=Q["cwd"],env={"PATH":""},stdin=subprocess.DEVNULL,stdout=out,stderr=err,close_fds=True,start_new_session=True)
 timed_out=False
 while True:
  pid,status,usage=os.wait4(child.pid,os.WNOHANG)
  if pid:break
  if time.monotonic()-start>60:
   timed_out=True;os.killpg(child.pid,signal.SIGKILL);pid,status,usage=os.wait4(child.pid,0);break
  time.sleep(.025)
 child.returncode=os.waitstatus_to_exitcode(status)
actual=dict(schema="r47.getw32.original-budget-supervised-actual.v2",pid=child.pid,exit_code=child.returncode,raw_wait_status=status,elapsed_seconds=time.monotonic()-start,timed_out=timed_out,request=request,output_complete=True,original_child_limits=dict(cpu_seconds=15,address_space_bytes=536870912,wall_seconds=60),wait4=dict(user_seconds=usage.ru_utime,system_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss),streams={n:dict(path=str(O/n),**pin((O/n).read_bytes()))for n in("stdout.log","stderr.log")},cgroup_limit_claimed=False,compiler_executed=False,native_executed=False)
r=put("ACTUAL.json",(json.dumps(actual,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(dict(actual=r,**actual),sort_keys=True),flush=True)
raise SystemExit(0 if child.returncode==0 else 1)
