import gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
group=Path("/tmp/HeptaTorch-unified3056-native-v1")
out=Path("/tmp/HeptaTorch-unified3056-cold-capture-v1")
if out.exists():raise ValueError("fresh capture output")
names=["report.json","build/build.json","build/native/build.json","build/source-admission.json","request.json","inputs-before.json","inputs-after.json","argv.json","startup-resource.json","control/runner.json","control/resource-report.json","control/complete-process-inverse.json","control/runner.stdout","control/runner.stderr","build/partition.stdout","build/partition.stderr"]
def read(path):
 a=path.lstat()
 if not stat.S_ISREG(a.st_mode) or path.is_symlink() or a.st_nlink!=1 or a.st_size>2*1024*1024:raise ValueError("bounded regular single-link report")
 b=path.read_bytes();z=path.lstat()
 if any(getattr(a,k)!=getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")):raise ValueError("changed original report")
 return b
records=[]
for name in names:
 raw=read(group/name)
 records.append(dict(path=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),content=raw.decode("utf-8")))
whole=json.dumps(dict(schema="heptatorch.unified3056.complete-cold-originals.v1",files=records),sort_keys=True,separators=(",",":")).encode()
if len(whole)>2*1024*1024:raise ValueError("complete capture cap")
for item in records:
 raw=read(group/item["path"])
 if len(raw)!=item["bytes"] or hashlib.sha256(raw).hexdigest()!=item["sha256"]:raise ValueError("all complete originals unchanged")
z=gzip.compress(whole,compresslevel=9,mtime=0)
out.mkdir(mode=0o700)
with (out/"complete-originals.json.gz").open("xb") as f:f.write(z)
cold=json.loads(records[0]["content"])
summary=dict(schema="heptatorch.unified3056.complete-cold-capture.v1",status="PASS_COMPLETE_ORIGINAL_REPORT_CAPTURE",cold_status=cold["status"],source=cold["source"],native=cold["native"],functions=cold["functions"],units=cold["units"],elapsed_seconds=cold["elapsed_seconds"],files={x["path"]:dict(bytes=x["bytes"],sha256=x["sha256"]) for x in records},uncompressed=dict(bytes=len(whole),sha256=hashlib.sha256(whole).hexdigest()),compressed=dict(path=str(out/"complete-originals.json.gz"),bytes=len(z),sha256=hashlib.sha256(z).hexdigest()),native_numerical_qualification=False)
with (out/"manifest.json").open("x") as f:json.dump(summary,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(summary,sort_keys=True))
