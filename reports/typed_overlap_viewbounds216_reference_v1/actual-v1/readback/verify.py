#!/usr/bin/env python3
import base64,gzip,hashlib,json,stat,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
tr=json.loads((ROOT/"transfer.json").read_bytes());meta=tr["metadata"];pieces=[];offset=0
for index,p in enumerate(tr["chunks"]):
 b=base64.b64decode(p["data_base64"],validate=True)
 need(p["offset"]==offset and p["version"]==meta["version"]and len(b)==p["next_offset"]-offset and sha(b)==p["chunk_sha256"],"fixed chunk "+str(index))
 offset+=len(b);pieces.append(b)
need(p["eof"]and offset==meta["size"],"exact EOF")
raw=b"".join(pieces);need(sha(raw)==meta["sha256"]=="06d650a9990c02e26e43fcb5e251e83069a515d1125958eae90025060f1dfd27","whole archive")
archive=ROOT/"HeptaTorch_OverlappingLeaf_AlteredViews216_FixedTorch_Originals_v1.zip"
with archive.open("xb")as f:f.write(raw)
originals=ROOT/"originals";originals.mkdir()
rows=[]
with zipfile.ZipFile(archive)as z:
 need(z.testzip()is None and len(z.infolist())==11,"all ZIP CRC/namespace")
 for i in z.infolist():
  need(i.filename==Path(i.filename).name and not i.is_dir(),"one regular member")
  data=z.read(i);target=originals/i.filename
  with target.open("xb")as f:f.write(data)
  target.chmod(stat.S_IMODE(i.external_attr>>16))
  rows.append(dict(name=i.filename,bytes=len(data),sha256=sha(data),mode=stat.S_IMODE(target.stat().st_mode)))
manifest=json.loads((originals/"manifest.json").read_bytes())
for row in rows:
 if row["name"]=="manifest.json":continue
 want=manifest["members"][row["name"]]
 need(all(row[k]==want[k]for k in ("bytes","sha256","mode")),"manifest full member")
gz=(originals/"report.json.gz").read_bytes()
need(len(gz)==355859 and sha(gz)=="1c1c7ff6ccc2945c609fc17928bbefe7f72b8405b776603ac3732e70804a4af8","whole gzip")
data=gzip.decompress(gz)
need(len(data)==13201322 and sha(data)=="2a61277f61790714f4b74003458e73057dd3d9ee8f6d9004de9fad5a80928132","whole decompressed report CRC EOF")
with (originals/"report.json").open("xb")as f:f.write(data)
report=json.loads(data);need(report["cases_count"]==len(report["cases"])==216 and report["backward_calls"]==648,"complete observed population")
need(report["status"]=="PASS_FIXED_TORCH_TYPED_OVERLAP_VIEWBOUNDS216_OBSERVATIONS_ONLY","recorded original status")
need(all(len(r["steps"])==len(r["actual_incoming"])==3 and r["inputs_unchanged"]for r in report["cases"]),"all actual rounds and immutability")
result=dict(status="PASS_COMPLETE_ORIGINAL_REFERENCE216_LOCAL_READBACK",original_numeric_job="1a287297a4f-774e-41ab",archive=dict(path=str(archive),bytes=len(raw),sha256=sha(raw)),members=rows,complete_report=dict(path=str(originals/"report.json"),bytes=len(data),sha256=sha(data)),cases=216,backwards=648,Torch_or_HIA_reexecuted=False,all_actual_original_bytes_verified=True)
(ROOT/"readback.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True))

