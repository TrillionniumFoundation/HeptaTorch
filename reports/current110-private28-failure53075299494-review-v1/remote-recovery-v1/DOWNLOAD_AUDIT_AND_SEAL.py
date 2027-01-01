import hashlib,json,os,resource,signal,sys,time,urllib.parse,urllib.request,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("evidence-only120s")));signal.alarm(120)
P=json.loads(sys.stdin.buffer.read(65537));assert urllib.parse.urlsplit(P["url"]).scheme=="https"
root=Path("/tmp/heptatorch-private28-remote-artifact53075299494-v1");assert not root.exists();root.mkdir();started=time.monotonic()
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
h=hashlib.sha256();size=0;p=root/"ORIGINAL_ARTIFACT.zip"
with urllib.request.urlopen(P["url"],timeout=60)as response,p.open("xb")as f:
 while b:=response.read(1048576):
  size+=len(b);assert size<=38007939;h.update(b);assert f.write(b)==len(b)
 f.flush();os.fsync(f.fileno())
assert size==38007939 and h.hexdigest()=="f455689060811c21ed09142cb4efd821ea768f14cba554bd7eff2eeb24e09528"
write(root/"DOWNLOAD_REPORT.json",enc(dict(status="PASS_NEW_HOST_COMPLETE_OFFICIAL_ZIP_DOWNLOAD",file_id=P["file_id"],artifact_id=18378392053,run_id=53075299494,job_id=164352110970,ZIP=dict(bytes=size,sha256=h.hexdigest()),new_host="ai395",new_execution_identity=True,whole_EOF=True,signed_URL_retained=False,seconds=time.monotonic()-started)))
audit=P["audit_utf8"].encode();assert pin(audit)==dict(bytes=3107,sha256="d3ecdece6998189fdbac3eb31ce53693fe4f1b350f316cc302e6fb92ca0767b0")
write(root/"READ_COMPLETE_ARCHIVE.py",audit)
def blocked(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn","os.posix_spawn")):raise AssertionError("archive audit executes no model/native/process/network")
sys.addaudithook(blocked)
ns={"__file__":str(root/"READ_COMPLETE_ARCHIVE.py"),"__name__":"__main__"};exec(compile(audit,ns["__file__"],"exec"),ns)
census=json.loads((root/"COMPLETE_ARCHIVE_READBACK.json").read_bytes());selected=census["selected_originals"];assert len(selected)==92
carrier=root/"SELECTED92_COMPLETE.zip"
with zipfile.ZipFile(carrier,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for row in sorted(selected,key=lambda r:r["path"]):
  b=(root/"selected-originals"/row["path"]).read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  info=zipfile.ZipInfo(row["path"],date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(0o100600<<16);z.writestr(info,b)
with zipfile.ZipFile(carrier)as z:
 assert set(z.namelist())=={r["path"]for r in selected}and len(z.namelist())==92 and z.testzip()is None
 for row in selected:assert pin(z.read(row["path"]))=={k:row[k]for k in("bytes","sha256")}
b=carrier.read_bytes();manifest=dict(schema="heptatorch.private28.lossless-selected92-carrier.v1",status="PASS_ALL92_ORIGINAL_BODIES_IN_COMPLETE_LOSSLESS_CARRIER",origin_artifact=18378392053,origin_run=53075299494,original_ZIP=dict(bytes=38007939,sha256="f455689060811c21ed09142cb4efd821ea768f14cba554bd7eff2eeb24e09528"),original_full105_census=pin((root/"COMPLETE_ARCHIVE_READBACK.json").read_bytes()),carrier=pin(b),members=selected,members_count=92,original_member_bytes=sum(r["bytes"]for r in selected),complete_CRC_SHA_EOF_readback=True,whole_original38MB_ZIP_git_custody=False,new_VM_native_or_application_execution=False,elapsed_seconds=time.monotonic()-started)
m=enc(manifest);write(root/"SELECTED92_COMPLETE_MANIFEST.json",m);print(json.dumps(dict(status=manifest["status"],carrier=pin(b),manifest=pin(m),root=str(root),seconds=manifest["elapsed_seconds"]),sort_keys=True),flush=True)
