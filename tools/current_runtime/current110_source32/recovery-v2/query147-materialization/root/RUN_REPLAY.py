import base64,hashlib,json,pathlib,subprocess,time,sys
root=pathlib.Path("/dev/shm/heptatorch-query147-actual-root-v1");bundle=json.loads((root/"INPUTS.json").read_bytes())
for row in bundle["files"]:
 p=pathlib.PurePosixPath(row["name"]);assert not p.is_absolute()and".."not in p.parts
 b=base64.b64decode(row["base64"],validate=True);assert len(b)==row["bytes"]and hashlib.sha256(b).hexdigest()==row["sha256"]
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git"]
 target=root/"input"/p;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as f:f.write(b)
argv=[sys.executable,"-I","-S","-B",str(root/"input/VERIFY_ACTUAL_QUERY147.py"),"--root",str(root/"input"),"--output",str(root/"ROOT_REPLAY.json")]
started=time.monotonic()
with(root/"stdout.log").open("xb")as out,(root/"stderr.log").open("xb")as err:
 try:p=subprocess.run(argv,stdout=out,stderr=err,timeout=60,check=False);code=p.returncode;timed=False
 except subprocess.TimeoutExpired:code=None;timed=True
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
r=dict(schema="heptatorch.query147.root-actual-reader-process.v1",argv=argv,returncode=code,timed_out=timed,elapsed_seconds=time.monotonic()-started,controller=pin(root/"input/VERIFY_ACTUAL_QUERY147.py"),stdout=pin(root/"stdout.log"),stderr=pin(root/"stderr.log"),whole_inputs=len(bundle["files"]),native_executed=False)
if code==0:r["complete_result_equals_original"]=(root/"ROOT_REPLAY.json").read_bytes()==(root/"input/ACTUAL_READBACK_REVIEW.json").read_bytes()
(root/"PROCESS.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps(r))
