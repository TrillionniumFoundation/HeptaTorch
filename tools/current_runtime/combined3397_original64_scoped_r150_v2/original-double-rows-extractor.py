import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
root=Path("/data/heptatorch-native-gap-r6-combined3397-original64-r148-v1/double/actual")
out=Path("/data/heptatorch-root-double3397-individual-readback-r149-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_size<=8388608
 b=p.read_bytes();t=p.lstat();assert len(b)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b
aggregate=read(root/"report.json")
assert pin(aggregate)==dict(bytes=4979558,sha256="0f12d98be9cd183f57d802ccf33c4f356bdd0f8df1a61c555ebc7449946e4c58")
obs=json.loads(aggregate);assert obs["cases"]==len(obs["rows"])==16
files=[]
for i,row in enumerate(obs["rows"]):
 rel=("%03d"%i)+"/report.json";raw=read(root/rel);assert json.loads(raw)==row
 files.append(dict(path=str(root/rel),name=rel,pin=pin(raw),text=raw.decode("utf-8")))
assert sum(f["pin"]["bytes"] for f in files)<8388608
assert read(root/"report.json")==aggregate
for f in files:assert pin(read(Path(f["path"])))==f["pin"]
result=dict(schema="heptatorch.existing3397-double16-complete-individual-readback.r149.v1",status="PASS_COMPLETE_INDEPENDENT_EXISTING_ROWS",aggregate=pin(aggregate),files=files,all16_aggregate_rows_equal_original_individual_files=True,all_inputs_unchanged=True,native_executed=False,Torch_executed=False)
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();compressed=gzip.compress(raw,compresslevel=9,mtime=0)
out.mkdir(parents=True,exist_ok=False);(out/"complete-rows.json.gz").write_bytes(compressed)
summary=dict(status=result["status"],root=str(out),raw=pin(raw),gzip=pin(compressed),files=[{k:f[k] for k in ("name","path","pin")} for f in files],native_executed=False,Torch_executed=False)
(out/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n");print(json.dumps(summary,sort_keys=True),flush=True)
