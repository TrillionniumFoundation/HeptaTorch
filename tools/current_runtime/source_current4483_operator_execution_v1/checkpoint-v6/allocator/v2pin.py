import concurrent.futures,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
OUT=Path("/tmp/heptatorch-source-allocator-virtual-diagnostic-v2")
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
CHILD=r'''import concurrent.futures,json,os,resource,threading,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def snap():
 raw=Path("/proc/self/status").read_text()
 return dict(raw_status=raw,raw_maps=Path("/proc/self/maps").read_text(),fields={k:raw.split(k+":",1)[1].split("\n",1)[0].strip()for k in("VmPeak","VmSize","VmRSS","VmData","VmStk","Threads")})
before=snap();start=time.monotonic();barrier=threading.Barrier(17);release=threading.Event()
def work(i):
 cells=[bytearray((i+j)%256 for k in range(16384))for j in range(16)]
 barrier.wait();release.wait()
 assert len(cells)==16 and sum(len(x)for x in cells)==262144
 return i
with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:
 tasks=[pool.submit(work,i)for i in range(16)]
 barrier.wait();active=snap();release.set()
 assert [f.result()for f in tasks]==list(range(16))
after=snap()
print(json.dumps(dict(status="PASS_SYNTHETIC_ALLOCATOR_OBSERVATION_ONLY",environment={k:os.environ.get(k)for k in("PATH","LC_ALL","PYTHONHASHSEED","MALLOC_ARENA_MAX")},before=before,active=active,after=after,seconds=time.monotonic()-start,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address=resource.getrlimit(resource.RLIMIT_AS)),SOURCE_executed=False,model_executed=False,native_executed=False),sort_keys=True))
'''
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(35)
assert not OUT.exists();OUT.mkdir()
started=time.monotonic();runs=[]
for name,extra in(("original-environment",{}),("single-malloc-arena",{"MALLOC_ARENA_MAX":"1"})):
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0",**extra}
 request=dict(executable="/usr/bin/python3",args=["-I","-S","-B","-c",CHILD],env=env,timeout_seconds=20)
 rp=put(name+"/REQUEST.json",enc(request))
 p=subprocess.run([request["executable"],*request["args"]],env=env,input=b"",capture_output=True,timeout=20)
 so=put(name+"/stdout.json",p.stdout);se=put(name+"/stderr.log",p.stderr)
 assert p.returncode==0 and not p.stderr
 value=json.loads(p.stdout);assert value["status"]=="PASS_SYNTHETIC_ALLOCATOR_OBSERVATION_ONLY"
 runs.append(dict(name=name,request=rp,stdout=so,stderr=se,exit_code=p.returncode,observations={k:value[k]["fields"]for k in("before","active","after")},environment=value["environment"]))
report=dict(schema="heptatorch.source.virtual-allocation.actual-diagnostic.v1",status="PASS_TWO_ACTUAL_SYNTHETIC_CONFIGURATIONS",runs=runs,wall_seconds=time.monotonic()-started,resource= dict(outer_cpu_seconds=15,outer_alarm_seconds=35,outer_address_space_bytes=2147483648,each_child_cpu_seconds=10,each_child_address_space_bytes=2147483648),SOURCE_executed=False,model_executed=False,native_executed=False,no_claim_about_original_v3_cause=True,full_SOURCE_admission=None)
rp=put("REPORT.json",enc(report));print(json.dumps(dict(report=rp,runs=runs),sort_keys=True))
