import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-finite-owner53077317654-whole-read-v1")
SCRIPT=ROOT/"READ_COMPLETE_ORIGINAL_FINITE_OWNER_ARTIFACT.v1.py"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(name,raw):
 p=ROOT/name
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 return dict(path=str(p),**pin(raw))
raw=SCRIPT.read_bytes()
assert pin(raw)==dict(bytes=21378,sha256="1d668c1e8c836582ce33d8f3087d7626889e719818e1cda191a828d20f5311a4")
argv=[sys.executable,"-I","-S","-B",str(SCRIPT)]
request=dict(schema="heptatorch.read-only-archive-capture.request.v1",argv=argv,cwd=str(ROOT),controller=pin(raw),outer_seconds=100,archive_only=True,HIA_model_executed=False,native_executed=False)
write("AUDIT_REQUEST.json",(json.dumps(request,sort_keys=True,indent=2)+"\n").encode())
start=time.monotonic();p=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timeout=False
try:so,se=p.communicate(timeout=100)
except subprocess.TimeoutExpired:
 timeout=True
 try:os.killpg(p.pid,signal.SIGKILL)
 except ProcessLookupError:pass
 so,se=p.communicate()
terminal=dict(schema="heptatorch.read-only-archive-capture.terminal.v1",request=request,pid=p.pid,returncode=p.returncode,timeout=timeout,elapsed_seconds=time.monotonic()-start,direct_child_reaped=p.returncode is not None,both_streams_EOF_after_communicate=True,stdout=write("AUDIT.stdout",so),stderr=write("AUDIT.stderr",se),HIA_model_executed=False,native_executed=False)
row=write("AUDIT_TERMINAL.json",(json.dumps(terminal,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(terminal=row,returncode=p.returncode,timeout=timeout,elapsed_seconds=terminal["elapsed_seconds"],stdout=so.decode("utf-8"),stderr=se.decode("utf-8")),sort_keys=True))
sys.exit(0 if p.returncode==0 and not timeout else 1)
