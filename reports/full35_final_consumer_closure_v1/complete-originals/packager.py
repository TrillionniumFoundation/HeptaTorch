import base64,gzip,hashlib,io,json,lzma,stat,sys,tarfile,zipfile
from pathlib import Path
out=Path("/tmp/heptatorch-full35-process-final-reader-preservation-c10d-v2")
out.mkdir()
rd=out/"official-receipts";rd.mkdir()
for name,value in json.load(sys.stdin).items():
    (rd/(name+".json")).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def sha(raw):return hashlib.sha256(raw).hexdigest()
roots={"expectations":Path("/tmp/heptatorch-full35-process-expectations-c10d-v1"),
 "binding-v1-failure":Path("/tmp/heptatorch-full35-final-binding-controls-c10d-v1"),
 "binding-v2":Path("/tmp/heptatorch-full35-final-binding-controls-c10d-v2"),
 "binding-v3-failure":Path("/tmp/heptatorch-full35-final-binding-controls-c10d-v3"),
 "binding-v4":Path("/tmp/heptatorch-full35-final-binding-controls-c10d-v4"),
 "source-closure-v5":Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v5"),
 "official-receipts":rd}
physical={}
for name,root in roots.items():
    assert root.is_dir() and root.resolve()==root
    physical[name]=root
    for p in sorted(root.rglob("*")):
        physical[name+"/"+p.relative_to(root).as_posix()]=p
for label,prefix,numbers in (("expectations","heptatorch-full35-process-expectations",(1,)),("binding","heptatorch-full35-final-binding-controls",(1,2,3,4))):
 for n in numbers:physical[label+"-envelope-v"+str(n)+".json"]=Path("/tmp/"+prefix+"-c10d-v"+str(n)+"-envelope.json")
physical["source-closure-v4-base-envelope.json"]=Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v4-envelope.json")
physical["source-closure-v5-overlay.json"]=Path("/tmp/heptatorch-full35-eight-source-preparation-c10d-v5-overlay.json")
records=[]
for relative,p in sorted(physical.items()):
    before=p.lstat()
    row={"path":relative,"mode":stat.S_IMODE(before.st_mode)}
    if p.is_symlink():
        import os
        assert relative=="expectations/controls-v1/linked.frames.bin"
        target=os.readlink(p);assert Path(target).is_relative_to(roots["expectations"])
        row.update(type="symlink",target=target,negative_control_artifact=True)
    elif p.is_dir():row["type"]="directory"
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
        assert (ti.isdir() if r["type"]=="directory" else ti.issym() if r["type"]=="symlink" else ti.isfile())
        ti.mode=r["mode"]
        if r["type"]!="file":t.addfile(ti)
        else:
            raw=p.read_bytes();assert len(raw)==r["bytes"] and sha(raw)==r["sha256"]
            t.addfile(ti,io.BytesIO(raw))
seen=[]
with tarfile.open(tarpath,"r:xz") as t:
    for m in t:
        assert not Path(m.name).is_absolute() and ".." not in Path(m.name).parts
        r={"path":m.name,"mode":m.mode}
        if m.isdir():r["type"]="directory"
        elif m.issym():r.update(type="symlink",target=m.linkname,negative_control_artifact=True)
        else:
            assert m.isfile();raw=t.extractfile(m).read();r.update(type="file",bytes=len(raw),sha256=sha(raw))
        seen.append(r)
assert seen==records
xraw=tarpath.read_bytes();decoder=lzma.LZMADecompressor();decoder.decompress(xraw)
assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
report_rows={}
for name,root,positive,rejected,status_value in (("expectations",roots["expectations"],4,34,"PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_WIRE_CONTROLS"),("binding-v2",roots["binding-v2"],6,32,"PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_FINAL_BOUNDARIES_ONLY"),("binding-v4",roots["binding-v4"],7,40,"PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_FINAL_BOUNDARIES_ONLY"),("source-closure-v5",roots["source-closure-v5"],7,40,"PASS")):
 rawreport=(root/"controls-v1/report.json").read_bytes();report=json.loads(rawreport)
 assert report["status"]==status_value and report["positive_controls"]==positive and report["rejected_controls"]==rejected
 if name in ("expectations","source-closure-v5"):assert report["source_inputs_before"]==report["source_inputs_after"]
 else:assert report["complete_source_inputs_before"]==report["complete_source_inputs_after"]
 reportgz=gzip.compress(rawreport,mtime=0);assert gzip.decompress(reportgz)==rawreport
 destination=out/(name+"-complete-report.json.gz");destination.write_bytes(reportgz)
 report_rows[name]={"path":str(destination),"raw_bytes":len(rawreport),"raw_sha256":sha(rawreport),
  "gzip_bytes":len(reportgz),"gzip_sha256":sha(reportgz),"gzip_base64":base64.b64encode(reportgz).decode(),
  "positive_controls":positive,"rejected_controls":rejected}
verification={"schema":"heptatorch.full35.process-final-readers.complete-control-originals.v1",
"status":"PASS_COMPLETE_SOURCE_CONTROL_ARCHIVE_READBACK_ONLY",
"entries":len(records),"files":sum(r["type"]=="file" for r in records),"raw_bytes":sum(r.get("bytes",0) for r in records),
"tar_xz_bytes":len(xraw),"tar_xz_sha256":sha(xraw),"manifest_gzip_bytes":len(mraw),"manifest_gzip_sha256":sha(mraw),
"complete_member_population_bytes_modes_and_EOF_readback":True,"prior_failed_control_retained":True,
"source_only_projection":False,"all_control_process_rows_explicitly_synthetic":True,
"negative_control_symlinks":sum(r["type"]=="symlink"for r in records),
"symlink_artifacts_preserved_without_following_or_extracting":True,"complete_final_verify_executed":False,
"full_original206_executed":False,"original33_executed":False,"native_processes":0,"Torch_imports":0,"original35_qualified":False}
vraw=(json.dumps(verification,sort_keys=True,indent=2)+"\n").encode();(out/"verification.json").write_bytes(vraw)
zip_path=out/"HeptaTorch_Full35_ProcessExpectations_AndFinalJoin_CompleteControls_v2.zip"
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_STORED) as z:
    for p in (tarpath,out/"manifest.jsonl.gz",out/"verification.json"):z.write(p,p.name)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None and len(z.infolist())==3
    assert z.read(tarpath.name)==xraw and z.read("manifest.jsonl.gz")==mraw and z.read("verification.json")==vraw
archive=zip_path.read_bytes()
result={"archive_path":str(zip_path),"archive_bytes":len(archive),"archive_sha256":sha(archive),
"archive_git_blob":hashlib.sha1(b"blob "+str(len(archive)).encode()+b"\0"+archive).hexdigest(),
"reports":report_rows,"verification":verification}
(out/"package-report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result),flush=True)
