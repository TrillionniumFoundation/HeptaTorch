import gzip,hashlib,io,json,lzma,stat,sys,tarfile,zipfile
from pathlib import Path
out=Path("/tmp/heptatorch-full35-eight-source-preservation-c10d-v2")
out.mkdir()
rd=out/"official-receipts";rd.mkdir()
for name,value in json.load(sys.stdin).items():
    (rd/(name+".json")).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def sha(raw):return hashlib.sha256(raw).hexdigest()
roots={"failed-v1":Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v1"),
       "successful-v2":Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v2"),
       "official-receipts":rd,
       "failed-preservation-v1":Path("/tmp/heptatorch-full35-eight-source-preservation-c10d-v1")}
physical={}
for name,root in roots.items():
    assert root.is_dir() and root.resolve()==root
    physical[name]=root
    for p in sorted(root.rglob("*")):
        assert not p.is_symlink()
        physical[name+"/"+p.relative_to(root).as_posix()]=p
for n in (1,2):
    physical["envelope-v"+str(n)+".json"]=Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v"+str(n)+"-envelope.json")
records=[]
for relative,p in sorted(physical.items()):
    before=p.lstat();assert not p.is_symlink()
    row={"path":relative,"mode":stat.S_IMODE(before.st_mode)}
    if p.is_dir():row["type"]="directory"
    else:
        assert p.is_file() and before.st_nlink==1
        raw=p.read_bytes();after=p.stat()
        fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
        assert all(getattr(before,k)==getattr(after,k) for k in fields)
        row.update(type="file",bytes=len(raw),sha256=sha(raw))
    records.append(row)
manifest=b"".join((json.dumps(r,sort_keys=True)+"\n").encode() for r in records)
mraw=gzip.compress(manifest,mtime=0);(out/"manifest.jsonl.gz").write_bytes(mraw)
tarpath=out/"joint-source-originals.tar.xz"
with tarfile.open(tarpath,"w:xz",format=tarfile.PAX_FORMAT,preset=6) as t:
    for r in records:
        p=physical[r["path"]];ti=t.gettarinfo(str(p),arcname=r["path"])
        assert stat.S_IMODE(ti.mode)==r["mode"]
        assert (ti.isdir() if r["type"]=="directory" else ti.isfile())
        ti.mode=r["mode"]
        if r["type"]=="directory":t.addfile(ti)
        else:
            raw=p.read_bytes();assert len(raw)==r["bytes"] and sha(raw)==r["sha256"]
            t.addfile(ti,io.BytesIO(raw))
seen=[]
with tarfile.open(tarpath,"r:xz") as t:
    for m in t:
        assert not Path(m.name).is_absolute() and ".." not in Path(m.name).parts
        r={"path":m.name,"mode":m.mode}
        if m.isdir():r["type"]="directory"
        else:
            assert m.isfile();raw=t.extractfile(m).read();r.update(type="file",bytes=len(raw),sha256=sha(raw))
        seen.append(r)
assert seen==records
xraw=tarpath.read_bytes();decoder=lzma.LZMADecompressor();decoder.decompress(xraw)
assert decoder.eof and not decoder.unused_data
rawreport=(roots["successful-v2"]/"controls-v1/report.json").read_bytes()
assert len(rawreport)==109040 and sha(rawreport)=="53c12cb1c59d39ac08d4acd8d842f2152ff24b0928fec36943b99383e5878b16"
report=json.loads(rawreport);assert report["positive_controls"]==6 and report["rejected_controls"]==38
assert report["source_inputs_before"]==report["source_inputs_after"]
reportgz=gzip.compress(rawreport,mtime=0);assert gzip.decompress(reportgz)==rawreport
(out/"complete-controls-report.json.gz").write_bytes(reportgz)
verification={"schema":"heptatorch.full35.eight-source-complete-originals.v1",
"status":"PASS_COMPLETE_SOURCE_CONTROL_ARCHIVE_READBACK_ONLY",
"entries":len(records),"files":sum(r["type"]=="file" for r in records),"raw_bytes":sum(r.get("bytes",0) for r in records),
"tar_xz_bytes":len(xraw),"tar_xz_sha256":sha(xraw),"manifest_gzip_bytes":len(mraw),"manifest_gzip_sha256":sha(mraw),
"complete_member_population_bytes_modes_and_EOF_readback":True,"prior_failed_control_retained":True,
"source_positive_controls":6,"source_rejection_controls":38,"actual_control_job":"1a28618c6d8-774e-333d",
"source_control_inputs":len(report["source_inputs_before"]),"source_only_projection":True,
"full_original206_executed":False,"original33_executed":False,"native_processes":0,"Torch_imports":0,"original35_qualified":False}
vraw=(json.dumps(verification,sort_keys=True,indent=2)+"\n").encode();(out/"verification.json").write_bytes(vraw)
zip_path=out/"HeptaTorch_Full35_EightSource_AndAdditionalLauncher_CompleteControls_v1.zip"
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_STORED) as z:
    for p in (tarpath,out/"manifest.jsonl.gz",out/"verification.json"):z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None and len(z.infolist())==3
    assert z.read(tarpath.name)==xraw and z.read("manifest.jsonl.gz")==mraw and z.read("verification.json")==vraw
archive=zip_path.read_bytes()
result={"archive_path":str(zip_path),"archive_bytes":len(archive),"archive_sha256":sha(archive),
"archive_git_blob":hashlib.sha1(b"blob "+str(len(archive)).encode()+b"\0"+archive).hexdigest(),
"report_path":str(out/"complete-controls-report.json.gz"),"report_bytes":len(rawreport),"report_sha256":sha(rawreport),
"report_gzip_bytes":len(reportgz),"report_gzip_sha256":sha(reportgz),"verification":verification}
(out/"package-report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result),flush=True)
