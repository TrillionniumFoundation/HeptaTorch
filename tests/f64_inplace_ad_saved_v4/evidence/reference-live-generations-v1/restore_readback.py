"""Restore the immutable105-reference archive for analysis; no Torch/native."""
import hashlib, io, json, os, pathlib, resource, stat, time, zlib, tarfile
HERE=pathlib.Path(__file__).resolve().parent
ARCHIVE=HERE/"HeptaTorch_F64_Saved105_Reference_20261216.tar.gz"
DEST=HERE/"restored"
PROOF=HERE/"restore-readback.json"
SHA="962864f6748c8b15ef99458ce61cd96c165f175dbc50a7ce940541627e76bcef"
MANIFEST_SHA="66023721f7979f374dd6a668e8c766f60f87fbe73f7ff7a7e1453509b1104028"
LIBRARY="libfile_fde3_f-e61ce28c41b88191a4f989524ade97af_8da960a3c0b48191a74898256d846263"
def digest(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,label):
 if not ok:raise ValueError(label)
start=time.monotonic()
need(not DEST.exists() and not PROOF.exists(),"fresh analysis destination and proof")
st=ARCHIVE.stat(); raw=ARCHIVE.read_bytes()
need(len(raw)==282571 and digest(raw)==SHA,"whole immutable Library archive")
xa={name:os.getxattr(ARCHIVE,name).decode() for name in os.listxattr(ARCHIVE)}
need(xa.get("user.library-file-id")==LIBRARY and xa.get("user.library-file-version")=="0","actual official helper xattrs")
dec=zlib.decompressobj(16+zlib.MAX_WBITS);plain=dec.decompress(raw)+dec.flush()
need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"whole gzip CRC and EOF")
members={}; modes={}; tar_end=0
with tarfile.open(fileobj=io.BytesIO(plain),mode="r:") as ar:
 for m in ar:
  q=pathlib.PurePosixPath(m.name)
  need(m.isfile() and not q.is_absolute() and ".." not in q.parts and m.name not in members,"safe unique regular PAX member")
  data=ar.extractfile(m).read()
  need(len(data)==m.size,"complete declared PAX member")
  members[m.name]=data; modes[m.name]=m.mode
  tar_end=max(tar_end,m.offset_data+((m.size+511)//512)*512)
need(len(members)==103 and sum(map(len,members.values()))==1166726,"whole original member population")
need(not any(plain[tar_end:]) and len(plain)-tar_end>=1024,"complete tar end blocks and only zero padding")
manifest_raw=members["manifest.json"]
need(len(manifest_raw)==43175 and digest(manifest_raw)==MANIFEST_SHA,"whole original manifest bytes")
manifest=json.loads(manifest_raw)
need(manifest["schema"]=="heptatorch.f64-saved105-complete-reference-checkpoint.v1","original manifest schema")
need(set(manifest["members"])==set(members)-{"manifest.json"},"exact all original members")
for name,expected in manifest["members"].items():
 need(len(members[name])==expected["bytes"] and digest(members[name])==expected["sha256"] and modes[name]==expected["mode"],"whole original member hash/size/mode "+name)
DEST.mkdir()
rows=[]
for name,data in members.items():
 p=DEST/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.chmod(p,modes[name])
 again=p.read_bytes();s=p.stat()
 need(again==data and stat.S_IMODE(s.st_mode)==modes[name],"independent restored full member readback "+name)
 rows.append(dict(member=name,original_identity=manifest["members"].get(name),restored_path=str(p),bytes=len(data),sha256=digest(data),mode=modes[name]))
need(ARCHIVE.read_bytes()==raw and ARCHIVE.stat()==st,"archive unchanged after complete member restoration")
result=dict(schema="heptatorch.f64-saved105.reference-local-analysis-restoration.v1",status="PASS_FULL_LIBRARY_REFERENCE_RESTORATION",
 archive=dict(path=str(ARCHIVE),bytes=len(raw),sha256=SHA,xattrs=xa),manifest_sha256=MANIFEST_SHA,members=rows,
 complete_member_count=len(rows),complete_member_bytes=sum(r["bytes"] for r in rows),
 whole_gzip_crc_eof=True,whole_tar_end_padding=True,original_bytes_and_modes_equal=True,
 original_physical_inode_device_mtime_not_projected_to_primary=True,
 original_reference_qualification_unchanged=True,no_Torch_or_native_executed=True,
 original_native_v3_status="FAIL_73_PASS_32_FAIL",elapsed_seconds=time.monotonic()-start,
 peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
 source=dict(path=str(pathlib.Path(__file__).resolve()),sha256=digest(pathlib.Path(__file__).read_bytes())))
PROOF.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=result["status"],proof=str(PROOF),bytes=PROOF.stat().st_size,sha256=digest(PROOF.read_bytes()),members=len(rows),logical_bytes=result["complete_member_bytes"],peak_rss_bytes=result["peak_rss_bytes"])))
