import pathlib,subprocess,time,json,hashlib,sys
r=pathlib.Path("/dev/shm/heptatorch-query147-root-binding-v1")
argv=[sys.executable,"-I","-S","-B",str(r/"VERIFY_COMPLETE_BINDING.py")]
t=time.monotonic()
with(r/"stdout.log").open("xb")as o,(r/"stderr.log").open("xb")as e:
 try:p=subprocess.run(argv,stdout=o,stderr=e,timeout=95,check=False);c=p.returncode;timed=False
 except subprocess.TimeoutExpired:c=None;timed=True
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
v=dict(schema="heptatorch.query147.root-binding-process.v1",argv=argv,returncode=c,timed_out=timed,elapsed_seconds=time.monotonic()-t,stdout=pin(r/"stdout.log"),stderr=pin(r/"stderr.log"),controller=pin(r/"VERIFY_COMPLETE_BINDING.py"))
(r/"PROCESS.json").write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
print(json.dumps(v))
