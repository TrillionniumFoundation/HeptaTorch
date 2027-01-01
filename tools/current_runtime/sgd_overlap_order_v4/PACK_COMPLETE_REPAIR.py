#!/usr/bin/env python3
"""Preserve the complete overlap repair source, native build and regressions."""
import base64,hashlib,json,os,stat,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/"complete-delivery-v1"
REQUIRED={
"source-v3/REPORT.json":"c6f254c845bf59c95bec1cf127eda187e4e4645b8e17da61fe87cc2156ee07b6",
"actual-overlap12-v1/result/REPORT.json":"194b2e1c001f3f23570d94866e2590b354cc991fa2cd7fdd5f9ee19099b52084",
"actual-native48-v2/result/REPORT.json":"e21dc193416f6dcbec6cbc7a1e8644be054a0947c82a2f29e8b1fe7d6523726a",
"native9177c5fb-overlap-order-local-v1/REPORT.json":"018a123a323f3c35b0dcc391ec6ed609978c137d51e6f5dbcbe8cd797a119390"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not any(x.is_symlink() for x in [p,*p.parents])
    return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","nlink","size","mtime_ns","ctime_ns")}
def read(p):
    a=physical(p);b=p.read_bytes();assert physical(p)==a and len(b)==a["size"];return b,a
def put(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def main():
    start=time.monotonic();OUTPUT.mkdir(exist_ok=False)
    for n,h in REQUIRED.items():assert pin(read(ROOT/n)[0])["sha256"]==h
    directories=["basis","client","source-process-v1","source-process-v2","source-process-v3","source-v1","source-v2","source-v3","native9177c5fb-overlap-order-local-v1","actual-overlap12-v1","actual-native48-v1","actual-native48-v2"]
    files=[]
    for d in directories:
        p=ROOT/d;assert p.is_dir()
        files.extend(x for x in p.rglob("*") if x.is_file())
    files.extend(p for p in ROOT.iterdir() if p.is_file() and p.suffix in (".py",".json"))
    files=sorted(files,key=lambda p:p.relative_to(ROOT).as_posix());assert len(files)==len(set(files))
    rows=[];archive=OUTPUT/"HeptaTorch_SGD_Overlap_Order_Complete.zip"
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
        for p in files:
            raw,observed=read(p);name=p.relative_to(ROOT).as_posix()
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.external_attr=0o100644<<16
            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
            rows.append(dict(path=name,**pin(raw),original_physical=observed))
    with zipfile.ZipFile(archive) as z:
        assert z.namelist()==[r["path"] for r in rows]
        for r in rows:
            raw=z.read(r["path"]);assert pin(raw)=={k:r[k] for k in ("bytes","sha256","git_blob_sha")}
            original,physical_after=read(ROOT/r["path"])
            assert original==raw and physical_after==r["original_physical"]
            r["CRC32"]=z.getinfo(r["path"]).CRC
        assert z.testzip() is None
    archive_raw=archive.read_bytes();archive_pin=pin(archive_raw)
    index=enc(dict(schema="heptatorch.SGD-overlap-order.complete-original-index.v1",archive=archive_pin,file_count=len(rows),decoded_bytes=sum(r["bytes"] for r in rows),all_original_CRC_SHA1_SHA256_EOF_and_physical_reads=True,files=rows))
    put(OUTPUT/"COMPLETE_CAPTURE_INDEX.json",index)
    parts=[]
    for off in range(0,len(archive_raw),196608):
        b=archive_raw[off:off+196608];name="ARCHIVE_PART_%03d.json"%len(parts)
        raw=enc(dict(schema="heptatorch.SGD-overlap-order.archive-part.v1",archive_sha256=archive_pin["sha256"],offset=off,decoded=pin(b),base64=base64.b64encode(b).decode()))
        put(OUTPUT/name,raw);parts.append(dict(path=name,offset=off,decoded=pin(b),**pin(raw)))
    rebuilt=b"".join(base64.b64decode(json.loads((OUTPUT/r["path"]).read_bytes())["base64"],validate=True) for r in parts)
    assert rebuilt==archive_raw
    report=dict(schema="heptatorch.SGD-overlap-order.complete-capsule.v1",archive=archive_pin,index=pin(index),file_count=len(rows),decoded_bytes=sum(r["bytes"] for r in rows),parts=parts,source_runtime_sha256="9177c5fbfb5dae63905741c89c014d5a3f6079fc7510cf2b5545ebea430615fb",native_image_sha256="5740d04417a92693426e1010660ebf3d6eac881c0be4c16309711a56f191369d",source_candidate_files=113,native_tool_processes=65,real_native_mixed_and_overlap_cases=12,real_native_normal_API_cases=48,normal_API_frames=5464,complete_288_fixed_Torch_fields_match=True,source_builder_v1_export_refusal_preserved=True,source_builder_v2_MemoryError_preserved=True,native48_v1_exact_extent_refusal_preserved=True,source_limits_10CPU_15wall_256MiB_unchanged=True,all14_native_limits_unchanged=True,new_execution_during_capture=False,full_PyTorch=False,aggregate_cgroup_qualification=False,original_source_session11116="UNKNOWN",elapsed_seconds=time.monotonic()-start)
    put(OUTPUT/"CAPSULE.json",enc(report))
    print(json.dumps(dict(archive=archive_pin,files=len(rows),decoded_bytes=report["decoded_bytes"],parts=len(parts),index=pin(index),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()

