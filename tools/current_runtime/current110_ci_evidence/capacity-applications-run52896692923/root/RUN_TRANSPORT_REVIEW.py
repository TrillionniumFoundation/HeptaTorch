import pathlib,subprocess,time,json,hashlib,sys
r=pathlib.Path("/dev/shm/heptatorch-capacity-failure-root-review-v1")
argv=[sys.executable,"-I","-S","-B",str(r/"restored/controls/VERIFY_FROZEN_ARCHIVE.py"),"--bundle",str(r/"restored/archive"),"--output",str(r/"ROOT_TRANSPORT_REPORT.json")]
t=time.monotonic()
with(r/"transport.stdout.log").open("xb")as o,(r/"transport.stderr.log").open("xb")as e:
 try:p=subprocess.run(argv,stdout=o,stderr=e,timeout=60,check=False);c=p.returncode;timed=False
 except subprocess.TimeoutExpired:c=None;timed=True
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
v=dict(schema="heptatorch.capacity-failure.root-transport-process.v1",argv=argv,returncode=c,timed_out=timed,elapsed_seconds=time.monotonic()-t,stdout=pin(r/"transport.stdout.log"),stderr=pin(r/"transport.stderr.log"),controller=pin(r/"restored/controls/VERIFY_FROZEN_ARCHIVE.py"),original72MB_zip_reread_by_this_process=False)
if c==0:v["complete_result_equal_original_reader"]=(r/"ROOT_TRANSPORT_REPORT.json").read_bytes()==(r/"restored/actual/FINAL_ARCHIVE_CHECK.json").read_bytes()
(r/"TRANSPORT_PROCESS.json").write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
print(json.dumps(v))
