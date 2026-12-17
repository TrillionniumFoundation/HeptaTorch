import base64,gzip,hashlib,json,os,resource,stat,time
from pathlib import Path
O=Path("/tmp/HeptaTorch-current-clone3143-source-proof-checkpoint-v1")
INPUTS=[("/tmp/HeptaTorch-current-f64-clone3131-source-v1/source/source-admission.json",2483586,"153e25c5c0fed1a56591a97ef831dae5aebc86ddc79d7ed1b8bc3e163787bdc7","source-admission"),("/tmp/HeptaTorch-f64-clone-current-closure-v1/comparison.json",360847,"84103d2c2960f5a567cabaa13e806abb766979015a97205a5eee22bf2126675c","whole-comparison")]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
start=time.monotonic();v=os.statvfs("/tmp");need(v.f_bavail*v.f_frsize>=1073741824,"1GiB source checkpoint disk floor")
O.mkdir(exist_ok=False);rows=[]
for path,size,sha,label in INPUTS:
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"original ordinary file")
 b=p.read_bytes();need(pin(b)=={"bytes":size,"sha256":sha},"whole original input")
 gz=gzip.compress(b,compresslevel=9,mtime=0);need(gzip.decompress(gz)==b,"complete gzip independent decode")
 q=O/(label+".json.gz");q.write_bytes(gz)
 encoded=base64.b64encode(gz);(O/(label+".json.gz.base64")).write_bytes(encoded)
 need(base64.b64decode(encoded,validate=True)==gz,"complete base64 round trip")
 z=p.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns");need(all(getattr(a,k)==getattr(z,k) for k in fields) and p.read_bytes()==b,"whole original unchanged")
 rows.append({"original":path,"identity":pin(b),"stat":{k:getattr(a,k) for k in fields},"gzip":{**pin(gz),"path":str(q)},"base64":{**pin(encoded),"path":str(O/(label+".json.gz.base64"))},"whole_decode_equal":True})
report={"schema":"heptatorch.current-clone3143-complete-source-proof-checkpoint.v1","status":"PASS","inputs":rows,"elapsed_seconds":time.monotonic()-start,"peak_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,"native_executed":False,"Torch_executed":False,"Library_saved":False}
(O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
