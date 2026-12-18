import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-ng6-broadcast168-fixed-reference-r158-v1")
WANT=json.loads("{\"source-admission.json\":{\"bytes\":55881,\"sha256\":\"3e097ac77982517663d990fbc8168d2daa07e9e21cc67417dd9ef3e6e36a34ac\"},\"actual/actual-provenance/broadcast168-report.json\":{\"bytes\":48635,\"sha256\":\"57431a563270fcc608cfd5b39fb722d2c5114418070c05235c16d1c6d03d51e7\"},\"actual/actual-provenance/report.json\":{\"bytes\":17118,\"sha256\":\"02cdb8cc9a004bee9264ba689da9ab86ffa1de3d31799b4c5c9533e68a4f3759\"},\"actual/report.json\":{\"bytes\":37893,\"sha256\":\"1846697c3d17225ccf37529b879036c4787a6ea84c5278e782964711089dfaaf\"},\"actual/process/runner.stdout\":{\"bytes\":266,\"sha256\":\"ed21ecc49c09ebc9e67082120312b7c898c8837214347a6be185497c540cc2e9\"},\"actual/process/runner.stderr\":{\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"}}")
FILES=["source-admission.json","actual/actual-provenance/broadcast168-report.json","actual/actual-provenance/report.json","actual/report.json","actual/process/runner.stdout","actual/process/runner.stderr","actual/process/request-intent.json","actual/process/runner.json"]
def need(ok,m):
 if not ok:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(name):
 p=ROOT/name;a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and p.resolve()==p,"ordinary existing file");b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and a.st_size<=65536 and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole bounded stable existing file");need(name not in WANT or pin(b)==WANT[name],"whole expected pin");return b,stat.S_IMODE(a.st_mode)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data reader")
rows={}
for name in FILES:
 b,m=read(name);rows[name]=dict(pin=pin(b),mode=m,text=b.decode())
outer=json.loads(rows["actual/report.json"]["text"])
need(json.loads(rows["actual/process/request-intent.json"]["text"])==outer["request_intent"],"whole original request intent relationship")
need(json.loads(rows["actual/process/runner.json"]["text"])==outer["process"],"whole original runner relationship")
need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH168_F64_BROADCAST_AND_FULL_CUSTODY" and outer["cases"]==168 and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"],"original reference outer")
for name,row in rows.items():
 b,m=read(name);need(pin(b)==row["pin"] and b.decode()==row["text"] and m==row["mode"],"whole input reread")
payload=(json.dumps(dict(schema="heptatorch.broadcast168.complete-reference-eight-small-files.r158.v1",root=str(ROOT),files=rows,native_executed=False,Torch_executed=False),sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
z=gzip.compress(payload,compresslevel=9,mtime=0);need(gzip.decompress(z)==payload,"whole gzip roundtrip")
print(json.dumps(dict(schema="heptatorch.broadcast168.readonly-pty-reference-metadata.r158.v1",status="PASS_EIGHT_COMPLETE_ORIGINAL_FILES_AND_RELATIONSHIPS",payload=pin(payload),gzip=pin(z),data_base64=base64.b64encode(z).decode()),sort_keys=True),flush=True)
