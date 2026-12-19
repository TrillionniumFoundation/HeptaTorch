from pathlib import Path
import base64,gzip,hashlib,json,os,stat,sys
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated capture")
request=json.loads(sys.stdin.read());destination=Path(request["destination"])
need(not destination.exists() and not destination.is_symlink(),"new bounded report capture")
contents=[];originals={}
for name in request["paths"]:
 path=Path(name);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"regular original report")
 raw=path.read_bytes();need(len(raw)==before.st_size and len(raw)<=32*1024*1024,"complete bounded report")
 text=raw.decode("utf-8");need(text.encode()==raw,"exact UTF8 original bytes");after=path.lstat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"original report unchanged during capture")
 item=dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(before.st_mode),text=text)
 if name in request["expected"]:need({k:item[k]for k in("bytes","sha256")}==request["expected"][name],"fixed original whole report")
 contents.append(item);originals[name]=raw
need(sum(len(v)for v in originals.values())<=64*1024*1024 and len(originals)==len(request["paths"]),"closed bounded report census")
package=(json.dumps(dict(schema="heptatorch.exact-report-transport.v1",files=contents),sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
packed=gzip.compress(package,compresslevel=6,mtime=0)
for name,raw in originals.items():need(Path(name).read_bytes()==raw,"whole original postcapture unchanged")
os.umask(0o022);destination.mkdir(parents=True)
with(destination/"payload.json.gz").open("xb")as f:f.write(packed)
encoded=base64.b64encode(packed);parts=[]
for offset in range(0,len(encoded),65536):
 name="part-%04d.b64"%(offset//65536);raw=encoded[offset:offset+65536]
 with(destination/name).open("xb")as f:f.write(raw)
 parts.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
report=dict(schema="heptatorch.exact-report-capture.v1",status="PASS_COMPLETE_REPORT_CAPTURE",reports=len(contents),original_bytes=sum(len(v)for v in originals.values()),payload_bytes=len(package),payload_sha256=hashlib.sha256(package).hexdigest(),gzip_bytes=len(packed),gzip_sha256=hashlib.sha256(packed).hexdigest(),parts=parts,original_reports_unchanged=True,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
with(destination/"capture.json").open("x")as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(report,sort_keys=True),flush=True)
