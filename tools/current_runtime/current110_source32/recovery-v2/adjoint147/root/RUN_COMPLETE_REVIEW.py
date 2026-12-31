import hashlib,json,pathlib,subprocess,time,sys
root=pathlib.Path("/dev/shm/heptatorch-adjoint147-root-review-v1")
argv=[sys.executable,"-I","-S","-B",str(root/"VERIFY_COMPLETE_ADJOINT.py"),"--ledger","/tmp/heptatorch-source32-adjoint147-ready-v1/DELIVERY_LEDGER.json","--output",str(root/"REPORT.json")]
t=time.monotonic()
with (root/"stdout.log").open("xb")as out,(root/"stderr.log").open("xb")as err:
 try:
  p=subprocess.run(argv,stdout=out,stderr=err,timeout=165,check=False);code=p.returncode;timed=False
 except subprocess.TimeoutExpired:
  code=None;timed=True
def pin(path):
 b=path.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
r=dict(schema="heptatorch.adjoint147.root-reader-process.v1",argv=argv,returncode=code,timed_out=timed,elapsed_seconds=time.monotonic()-t,stdout=pin(root/"stdout.log"),stderr=pin(root/"stderr.log"),controller=pin(root/"VERIFY_COMPLETE_ADJOINT.py"))
(root/"PROCESS.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps(r))
