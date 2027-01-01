#!/usr/bin/env python3
"""Preserve every complete actual file, including the failed whole-batch run; run no model."""
import gzip,hashlib,json,lzma,os,resource,signal,stat,tarfile,time,zlib
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"evidence-export-v1";OUT.mkdir(mode=0o700)
START=time.monotonic();CPU=time.process_time()
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def limit(*_):raise TimeoutError("evidence transport 120-second wall bound")
signal.signal(signal.SIGALRM,limit);signal.alarm(120);resource.setrlimit(resource.RLIMIT_CPU,(90,90))
try:resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));AS=True
except(ValueError,OSError):AS=False
rows={};decoded_total=0
def read(rel):
    p=PurePosixPath(rel);need(not p.is_absolute() and ".." not in p.parts and str(p)==rel,"safe relative path")
    for n in range(1,len(p.parts)+1):need(not (ROOT/Path(*p.parts[:n])).is_symlink(),"no symlink")
    with (ROOT/rel).open("rb") as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and a.st_size<=64*1024**2,"regular bounded file")
        b=f.read(64*1024**2+1);end=os.fstat(f.fileno())
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns) and len(b)==a.st_size,"complete unchanged file EOF")
    return b
def add(rel,expected=None,decoded=None):
    global decoded_total
    b=read(rel);q=pin(b)
    if expected is not None:need(q==expected,"complete raw pin "+rel)
    row={"path":rel,**q}
    if decoded is not None:
        d=zlib.decompressobj(31);back=d.decompress(b,decoded["bytes"]+1)+d.flush()
        need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(back)==decoded,"full gzip CRC/ISIZE/SHA/EOF "+rel)
        row["decoded"]=decoded;decoded_total+=len(back);need(decoded_total<=1024*1024**2,"evidence decoded cap")
    if rel in rows:need(rows[rel]==row,"duplicate identical pin")
    else:rows[rel]=row
    return b
plans=[
 ("actual-original-vm-v1",41531,"97ea410f166e0ffdee65e0de2a0fd6552cd48e56a9333b67f63c104da15d0c40","FAIL",5,67),
 ("actual-original-vm-v2",46286,"c6ce933fff835705a4790b5181d6d1818280ace376bb2bdf7e71cb4783de0e84","PASS_SIX_ORIGINAL_VM_FUNCTIONAL_EMPTY_BACKWARDS",6,67),
 ("actual-original-vm-negatives-v1",683544,"e3aa4ef4bf35ba2ee4c824383b792fd62f3d088e54e4e17b3dc2b98f78901cd2","PASS_ALL_FIVE_CALLERS_INVALID_METADATA_FIRST_TRAPS_AND_DOMAIN_EDGES",149,351)]
reports=[]
for directory,n,h,status,cases,files in plans:
    raw=add(directory+"/REPORT.json",{"bytes":n,"sha256":h});report=json.loads(raw)
    need(report["status"]==status and len(report["cases"])==cases and len(report["files"])==files,"fixed full report population")
    for row in report["files"]:add(directory+"/"+row["path"],{k:row[k]for k in("bytes","sha256")},row["decoded"])
    reports.append({"directory":directory,"status":status,"cases":cases,"files":files,"report":pin(raw)})
source=json.loads(add("actual-source64-v2/REPORT.json",{"bytes":87705,"sha256":"ea039da2f2553ad604a471896ffff0a210a11baea5f591abab67c491d30cd18f"}))
need(source["status"]=="PASS_ORIGINAL_BUILDER_WHOLE_64_SOURCE","source64 pass")
for name,p in source["caller_sources"].items():add("actual-source64-v2/caller-source/"+name+".hepta",p)
for relative in[
 "te_empty_contiguous.before.hepta","te_empty_contiguous.after.hepta",
 "ORIGINAL_SOURCE_VM.py","ORIGINAL_BUILDER.py","runtime.deflate","SOURCE_TRANSPORT.json",
 "ORIGINAL_VM_FUNCTIONAL.py","ORIGINAL_VM_FUNCTIONAL.v2.py","ORIGINAL_VM_CALLER_CONTROLS.v2.py",
 "CHECK_SOURCE64.py","CHECK_SOURCE64.v2.py"]:
    add(relative)
for direction in("before","after"):
    add("actual-source64-v2/"+direction+"/units/alpha_f64_partition_r39_v1.hepta",
        next(x[direction]for x in source["units"]if x["name"]=="alpha_f64_partition_r39_v1"))
v1=read("ORIGINAL_VM_FUNCTIONAL.py");v2=read("ORIGINAL_VM_FUNCTIONAL.v2.py")
need(v1.count(b'OUT=ROOT/"actual-original-vm-v1"')==1 and v1.count(b"compresslevel=9")==1,"two observer-only edit sites")
need(v1.replace(b'OUT=ROOT/"actual-original-vm-v1"',b'OUT=ROOT/"actual-original-vm-v2"').replace(b"compresslevel=9",b"compresslevel=1")==v2,"whole exact positive driver inverse")
archive=OUT/"COMPLETE_EVIDENCE.tar.xz"
with tarfile.open(archive,"x:xz",preset=6) as tar:
    for rel,row in sorted(rows.items()):
        b=read(rel);need(pin(b)=={k:row[k]for k in("bytes","sha256")},"prearchive reread")
        info=tarfile.TarInfo(rel);info.size=len(b);info.mode=0o600;info.uid=info.gid=0;info.mtime=0
        import io
        tar.addfile(info,io.BytesIO(b))
need(archive.stat().st_size<=64*1024**2,"transport byte cap")
de=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=2147483648);tarbytes=0
with archive.open("rb") as f:
    while True:
        b=f.read(65536)
        if not b:break
        out=de.decompress(b);tarbytes+=len(out);need(tarbytes<=128*1024**2,"decoded tar bound")
need(de.eof and not de.unused_data,"one complete XZ CRC/EOF stream")
seen=[]
with tarfile.open(archive,"r:xz") as tar:
    for member in tar:
        need(member.isfile() and member.name in rows and member.name not in seen,"exact unique regular archive member")
        f=tar.extractfile(member);b=f.read();need(len(b)==member.size and not f.read(1),"complete tar member EOF")
        need(pin(b)=={k:rows[member.name][k]for k in("bytes","sha256")},"complete archive member SHA")
        seen.append(member.name)
need(set(seen)==set(rows),"all original evidence bytes preserved")
raw=archive.read_bytes()
index={"schema":"current4483.empty-positive-strides.complete-evidence.v1",
 "status":"PASS_COMPLETE_RAW_EVIDENCE_XZ_AND_ALL_MEMBERS","archive":{"path":archive.name,**pin(raw)},
 "files":list(sorted(rows.values(),key=lambda r:r["path"])),"files_count":len(rows),
 "gzip_original_files_verified":sum("decoded"in r for r in rows.values()),"gzip_decoded_bytes_verified":decoded_total,
 "tar_decoded_bytes_verified":tarbytes,"all_original_files_full_SHA_and_EOF":True,
 "archive_complete_CRC_and_EOF":True,"all_archive_members_full_SHA_and_EOF":True,
 "preserved_runs":reports,"whole_positive_driver_observer_only_inverse":True,
 "model_or_native_executed":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,
 "resource_plan":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648,"AS_applied":AS,"cgroup_memory_enforced":False},
 "elapsed_seconds":time.monotonic()-START,"cpu_seconds":time.process_time()-CPU,
 "maximum_rss_native_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
(OUT/"INDEX.json").write_bytes(enc(index));signal.alarm(0)
print(json.dumps({"status":index["status"],"archive":index["archive"],"files":len(rows),"index":pin(enc(index)),
 "elapsed":index["elapsed_seconds"],"cpu":index["cpu_seconds"]}),flush=True)
