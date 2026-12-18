from pathlib import Path
import hashlib,json,os,resource,subprocess,sys,time
ROOT=Path("/dev/shm/heptatorch-branch252-transport-readback-c10d-v1")
ZIP="HeptaTorch_Branch252_Native2962_CompleteOriginals_v1.zip"
original=ROOT/"reconstructed"/ZIP
materialized=Path("/workspace/scratch/c10d27f434b9/branch252-native2962-library-materialization-v1")/ZIP
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert (original.stat().st_dev,original.stat().st_ino)!=(materialized.stat().st_dev,materialized.stat().st_ino)
with original.open("rb") as left,materialized.open("rb") as right:
 while True:
  a=left.read(1<<20);b=right.read(1<<20);assert a==b
  if not a:break
expected={"user.library-file-id":"libfile_fde3_f-593e62425bfc81918c4246f4d2aec340_8da960a3c0b48191a74898256d846263","user.library-file-version":"0"}
for p in [original,materialized]:
 for k,v in expected.items():assert os.getxattr(p,k)==v.encode()
reader=Path("/workspace/scratch/c10d27f434b9/branch252-native2962-library-readback-c10d-v1/verify-v2.py")
assert pin(reader.read_bytes())==dict(bytes=6111,sha256="1787bae0cda73b63a1396392acb47b1ef4d14cb6106654eaa97c0e5f09f2f35a")
helper=Path("/workspace/scratch/c10d27f434b9/branch252-native2962-publication-c10d-v1/archive_admission.py")
out=ROOT/"readback-v2"/"library-full-readback.json"
args=[sys.executable,"-I","-S","-B",str(reader),"--archive",str(materialized),"--helper",str(helper),"--output",str(out)]
def limited():
 if hasattr(os,"sched_getaffinity"):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
 resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
start=time.monotonic();p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limited);timed_out=False
try:stdout,stderr=p.communicate(timeout=900)
except subprocess.TimeoutExpired:
 timed_out=True;p.kill();stdout,stderr=p.communicate()
(ROOT/"readback-v2"/"library-full-readback.stdout").write_bytes(stdout);(ROOT/"readback-v2"/"library-full-readback.stderr").write_bytes(stderr)
report={"argv":args,"exit_code":p.returncode,"timed_out":timed_out,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"max_rss_kib":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,"elapsed_seconds":time.monotonic()-start,"native_or_Torch_executed":False,"original_zip_and_fresh_Library_copy_byte_equal":True,"separate_physical_files":True,"Library_xattrs_verified":expected}
(ROOT/"readback-v2"/"library-full-readback-terminal.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
if p.returncode!=0 or timed_out or stderr:raise SystemExit(1)
v=json.loads(out.read_bytes());assert v["status"]=="PASS_COMPLETE_NATIVE252_LIBRARY_OR_TRANSPORT_READBACK"
print(json.dumps({"status":v["status"],"unique_owner_files":v["unique_owner_files"],"owner_observations":v["owner_observations"],"unique_raw_owner_bytes":v["unique_raw_owner_bytes"]}),flush=True)
