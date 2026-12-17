import hashlib,json,stat,sys,urllib.request,zipfile,io
from pathlib import Path,PurePosixPath
root=Path("/tmp/heptatorch-f68-preflight-failure-c10d-v2")
root.mkdir(parents=True,exist_ok=False)
url=sys.stdin.read().strip()
with urllib.request.urlopen(url,timeout=60) as source: raw=source.read()
assert len(raw)==2129156 and hashlib.sha256(raw).hexdigest()=="0510bcb6f1e87ad03199361cee19b133e94a48dd64a91ac9761a6f6136eb23d9"
(root/"original-input-artifact.zip").write_bytes(raw)
members=[]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    names=set()
    for info in z.infolist():
        p=PurePosixPath(info.filename)
        assert not p.is_absolute() and ".." not in p.parts and info.filename not in names
        names.add(info.filename)
        data=z.read(info)
        members.append(dict(path=info.filename,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),crc32=info.CRC,mode=info.external_attr>>16))
    report=z.read("report.json")
    (root/"original-report.json").write_bytes(report)
observed=json.loads(report)
summary=dict(schema="heptatorch.f68.actual-preflight-failure-readback.v1",artifact_id=17172373110,artifact_bytes=len(raw),
artifact_sha256=hashlib.sha256(raw).hexdigest(),complete_zip_crc=True,all_members=members,
original_report_sha256=hashlib.sha256(report).hexdigest(),status=observed["status"],error=observed.get("error"),
native_application_executed=observed["native_application_executed"],actual_Torch_import_executed=observed["actual_Torch_import_executed"])
(root/"complete-readback.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:summary[k] for k in ("status","artifact_id","artifact_bytes","original_report_sha256","error","native_application_executed","actual_Torch_import_executed")},sort_keys=True))
