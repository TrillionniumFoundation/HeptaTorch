#!/usr/bin/env python3
"""Preserve all original28 results, failures, controls and complete carrier bytes."""
import hashlib,json,os,stat,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=Path("/workspace/library-files/heptatorch-execution-cp175/public28-delivery-v1")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def version(p):
    s=p.stat();return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
paths=sorted(p for p in ROOT.rglob("*")if p.is_file())
assert all(not p.is_symlink() and "__pycache__" not in p.parts and stat.S_ISREG(p.stat().st_mode)for p in paths)
batch=json.loads((ROOT/"actual/BATCH_REPORT.json").read_text());comparison=json.loads((ROOT/"comparison-v1/result/REPORT.json").read_text())
assert batch["complete_cases"]==28 and batch["passed_cases"]==26 and batch["status"]=="FAIL_ORIGINAL_PUBLIC_SOURCE_COHORTS"
assert comparison["mismatch_count"]==0 and comparison["comparison_count"]==3136 and comparison["original_resource_failed_cases"]==[22,23]
DEST.mkdir(exist_ok=False);archive=DEST/"HeptaTorch_af72_Public28_Complete_Original_Capture.zip";rows=[]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
    for p in paths:
        before=version(p);raw=p.read_bytes();name=p.relative_to(ROOT).as_posix();i=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=(stat.S_IFREG|0o600)<<16
        z.writestr(i,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        assert before==version(p)
        rows.append(dict(path=name,source_physical_version=list(before),**pin(raw)))
with zipfile.ZipFile(archive)as z:
    assert len(z.infolist())==len(rows) and len({r.filename for r in z.infolist()})==len(rows)
    for row,p in zip(rows,paths):
        raw=z.read(row["path"]);assert pin(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha")} and p.read_bytes()==raw and list(version(p))==row["source_physical_version"]
        row["zip_CRC32"]=z.getinfo(row["path"]).CRC
h=hashlib.sha256()
with archive.open("rb")as f:
    for b in iter(lambda:f.read(1048576),b""):h.update(b)
report=dict(schema="heptatorch.finalaf72.all28.complete-original-capture.v1",status="PASS_WHOLE_ORIGINAL_CAPTURE_CUSTODY",archive=dict(name=archive.name,bytes=archive.stat().st_size,sha256=h.hexdigest()),files=rows,file_count=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),original_cases=28,original_resource_passed=26,original_resource_failed_cases=[22,23],original_batch_status=batch["status"],new_model_execution=False,Torch_rerun=False,original_case_retries=0,full_SOURCE_admission=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,complete_comparison=pin((ROOT/"comparison-v1/result/REPORT.json").read_bytes()))
body=enc(report)
with (DEST/"COMPLETE_CAPTURE_INDEX.json").open("xb")as f:f.write(body)
assert (DEST/"COMPLETE_CAPTURE_INDEX.json").read_bytes()==body
print(json.dumps(dict(status=report["status"],archive=report["archive"],file_count=len(rows),decoded_bytes=report["decoded_bytes"],index=pin(body)),sort_keys=True))
