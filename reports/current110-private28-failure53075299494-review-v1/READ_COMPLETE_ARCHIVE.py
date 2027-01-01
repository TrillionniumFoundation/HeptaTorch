#!/usr/bin/env python3
"""Read every byte of the original private28 artifact; retain source/diagnostic evidence without execution."""
import hashlib,json,stat,time,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def gitpin(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
p=ROOT/"ORIGINAL_ARTIFACT.zip";h=hashlib.sha256();n=0
with p.open("rb") as f:
 while b:=f.read(1048576):h.update(b);n+=len(b)
assert n==38007939 and h.hexdigest()=="f455689060811c21ed09142cb4efd821ea768f14cba554bd7eff2eeb24e09528"
started=time.monotonic();rows=[];selected=ROOT/"selected-originals";selected.mkdir(exist_ok=False);kept=[]
with zipfile.ZipFile(p) as z:
 names=z.namelist();assert len(names)==len(set(names))==105
 for info in z.infolist():
  name=info.filename;q=PurePosixPath(name);assert not q.is_absolute() and ".." not in q.parts and str(q)==name and not info.is_dir()
  h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");size=0;parts=[]
  keep=not(name=="ORIGINAL_NATIVE.zip" or name.endswith("complete.zip") or "parent-transport/transport/" in name or "/toolchain/" in name and not name.endswith((".py",".hepta")))
  with z.open(info) as f:
   while b:=f.read(1048576):
    h.update(b);g.update(b);size+=len(b)
    if keep:parts.append(b)
  assert size==info.file_size
  row={"path":name,"bytes":size,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"zip_crc32":"%08x"%info.CRC,"whole_CRC_SHA_EOF":True};rows.append(row)
  if keep:
   body=b"".join(parts);target=selected.joinpath(*q.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);assert pin(target.read_bytes())=={"bytes":size,"sha256":h.hexdigest()};kept.append(row)
 assert z.testzip() is None
 capture=json.loads((selected/"COMPLETE_CAPTURE.json").read_bytes())
report={"schema":"heptatorch.private28.original-artifact.complete-readback.v1","status":"PASS_ALL105_ORIGINAL_MEMBERS_FULL_CRC_SHA_GIT_EOF","run_id":53075299494,"job_id":164352110970,"artifact_id":18378392053,"archive":{"bytes":n,"sha256":"f455689060811c21ed09142cb4efd821ea768f14cba554bd7eff2eeb24e09528"},"members":rows,"member_count":len(rows),"decoded_member_bytes":sum(x["bytes"] for x in rows),"selected_originals":kept,"selected_files":len(kept),"selected_bytes":sum(x["bytes"] for x in kept),"complete_original_capture":pin((selected/"COMPLETE_CAPTURE.json").read_bytes()),"models_or_native_executed":False,"all_failures_retained":True,"full_SOURCE_or_native_qualification":False,"whole_original_ZIP_in_Git_custody":False,"wall_seconds":time.monotonic()-started,"program":pin(Path(__file__).read_bytes())}
raw=enc(report);(ROOT/"COMPLETE_ARCHIVE_READBACK.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"members":len(rows),"bytes":report["decoded_member_bytes"],"selected_files":len(kept),"selected_bytes":report["selected_bytes"],"wall_seconds":report["wall_seconds"]}),flush=True)
