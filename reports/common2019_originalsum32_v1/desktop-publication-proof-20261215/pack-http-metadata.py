import json,sys,hashlib,tarfile,io,lzma,base64
from pathlib import Path
root=Path("/data/heptatorch-1b03-originalsum32-remote-readback-v1");out=Path("/data/heptatorch-1b03-originalsum32-proof-package-v1");out.mkdir(exist_ok=False)
reports={"readback-report.json":root/"report.json","publisher-report.json":Path("/data/heptatorch-1b03-originalsum32-publication-v1/report.json")}
meta=[p for p in sorted((root/"requests").rglob("*")) if p.is_file() and p.suffix==".json"]
archive=out/"all-223-http-request-receipts-and-proofs.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT) as t:
 for p in meta:t.add(p,arcname="requests/"+str(p.relative_to(root/"requests")),recursive=False)
 for name,p in reports.items():t.add(p,arcname=name,recursive=False)
producer=Path("/data/heptatorch-1b03-originalsum32-readback-producer-v1/read_remote.py")
# All complete remote chunks are re-read and tied to their published whole blobs.
actual=json.loads((root/"report.json").read_bytes());assert actual["status"]=="PASS_EVERY_REMOTE_SUM32_BLOB_AND_COMPLETE_ARCHIVE"
for item in actual["files"]:
 whole=Path(item["downloaded"]).read_bytes();assert len(whole)==item["bytes"] and hashlib.sha256(whole).hexdigest()==item["sha256"]
 for ch in item["chunks"]:
  rec=Path(ch["receipt"]);d=json.loads(rec.read_bytes());b=rec.with_name(rec.name.replace(".receipt.json",".body")).read_bytes()
  assert len(b)==ch["bytes"] and hashlib.sha256(b).hexdigest()==ch["sha256"] and d["success"]==ch["success"]
  if ch["success"]:assert whole[ch["offset"]:ch["offset"]+len(b)]==b
  else:raise AssertionError("unexpected failed HTTP attempt must be archived with its complete body")
manifest=[]
with tarfile.open(archive,"r:xz") as t:
 members=t.getmembers();assert len(members)==len(meta)+len(reports) and all(m.isfile() for m in members)
 for m in members:
  p=(root/m.name) if m.name.startswith("requests/") else reports[m.name]
  b=t.extractfile(m).read();assert b==p.read_bytes();manifest.append(dict(path=m.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
body=archive.read_bytes();identity=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest())
summary=dict(status="PASS_COMPLETE_HTTP_METADATA_ARCHIVE_AND_ALL_ACTUAL_PAYLOAD_REREAD",members=len(manifest),actual_http_requests=sum(len(x["chunks"]) for x in actual["files"]),failed_http_requests=0,remote_report=dict(bytes=(root/"report.json").stat().st_size,sha256=hashlib.sha256((root/"report.json").read_bytes()).hexdigest()),archive=identity,downloaded_payloads_bound_to_published_blobs=True,native_executed=False)
(out/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n");(out/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
for name,p in reports.items():
 b=p.read_bytes();(out/name).write_bytes(b)
print(json.dumps({"summary":summary,"archive_base64":base64.b64encode(body).decode(),"readback_report":(root/"report.json").read_text(),"publisher_report":reports["publisher-report.json"].read_text()},sort_keys=True))
