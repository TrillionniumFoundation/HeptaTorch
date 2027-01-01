#!/usr/bin/env python3
"""Archive complete fixed source inputs and exact derived code; no semantic rerun."""
import base64,gzip,hashlib,json,os,stat,zipfile
from pathlib import Path
BASE=Path("/tmp/heptatorch-precision-sgd-zero-frontier-v1")
SOURCE=BASE/"source-relation"
ROOT=Path("/workspace/scratch/d5c0a953b5f8/empty-zero-linux-cp151-v1")
OUT=BASE/"complete-source-capsule-v2";OUT.mkdir(exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def version(s):return {"dev":s.st_dev,"ino":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,"uid":s.st_uid,"gid":s.st_gid,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
names=["tb221_contiguous.before.hepta","tb221_contiguous.after.hepta","runtime.CP151.hepta.gz","runtime.zero-stride-candidate.hepta.gz","COMPLETE_SOURCE_RELATION.json.gz","COMPLETE_CALLERS.hepta.gz"]
sources=[("source/"+n,SOURCE/n) for n in names]
sources += [("original-input/"+n,ROOT/n) for n in ["ORIGINAL_SOURCE_VM.py","te_empty_contiguous.before.hepta","te_empty_contiguous.after.hepta","CHECK_ZERO_STRIDES_LINUX.py","RUN_LINUX_DIAGNOSTIC.py"]]
sources.append(("original-input/ROOT_FIXTURE_REPORT.json",ROOT/"actual-zero-strides-v1/REPORT.json"))
census=[]
with zipfile.ZipFile(OUT/"complete.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,p in sources:
        before=p.stat();assert stat.S_ISREG(before.st_mode) and not p.is_symlink()
        b=p.read_bytes();after=p.stat();assert version(before)==version(after)
        row={"path":name,**pin(b),"original_path":str(p),"physical_version_before":version(before),"physical_version_after":version(after)}
        if name.endswith(".gz"):row["decoded"]=pin(gzip.decompress(b))
        z.writestr(name,b);census.append(row)
with zipfile.ZipFile(OUT/"complete.zip") as z:
    assert len(z.infolist())==len(census)==len({x.filename for x in z.infolist()})
    for row,i in zip(census,z.infolist()):
        b=z.read(i);assert pin(b)=={k:row[k] for k in ("bytes","sha256","git_blob_sha")};row["CRC"]=i.CRC
raw=(OUT/"complete.zip").read_bytes();parts=[]
for off in range(0,len(raw),262144):
    n=off//262144;b=raw[off:off+262144]
    row={"schema":"heptatorch.complete-source-zip.part.v1","ZIP":pin(raw),"part":n,"offset":off,**pin(b),"base64":base64.b64encode(b).decode()}
    body=enc(row);name="part-%03d.json"%n
    (OUT/name).write_bytes(body);assert base64.b64decode(json.loads(body)["base64"],validate=True)==b
    parts.append({"path":name,**pin(body),"offset":off,"decoded":pin(b)})
report={"schema":"heptatorch.complete-sgd-source-capsule.v1","ZIP":pin(raw),"files":census,"parts":parts,
        "all_members_full_CRC_EOF":True,"all_nested_gzip_complete":True,"native_executed":False,
        "source_or_model_execution":False,"source_function_population":4483,"whole_qualification":False}
(OUT/"INDEX.json").write_bytes(enc(report))
print(json.dumps({"ZIP":report["ZIP"],"files":len(census),"parts":len(parts),"index":pin(enc(report))}))
