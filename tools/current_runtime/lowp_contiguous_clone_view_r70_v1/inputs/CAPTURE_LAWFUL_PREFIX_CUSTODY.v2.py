import base64,hashlib,json,os,resource,signal,stat,zipfile,zlib,struct
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
source=root/"actual-lawful-prefix1-v1";out=root/"lawful-prefix-custody-v2";out.mkdir()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
rows=[];archive=out/"COMPLETE_LAWFUL_PREFIX.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for path in sorted(source.rglob("*")):
  st=path.lstat()
  if stat.S_ISDIR(st.st_mode):continue
  assert stat.S_ISREG(st.st_mode)or stat.S_ISLNK(st.st_mode)
  link=stat.S_ISLNK(st.st_mode)
  raw=os.readlink(path).encode()if link else path.read_bytes();assert path.lstat()==st
  name=path.relative_to(source).as_posix();info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=st.st_mode<<16
  z.writestr(info,raw)
  rows.append({"path":name,"content":pin(raw),"mode":stat.S_IMODE(st.st_mode),"original_mtime_ns":str(st.st_mtime_ns),"physical_identity_not_inherited":True,"kind":"symlink"if link else"regular","symlink_target":os.readlink(path)if link else None})
packed=archive.read_bytes()
with zipfile.ZipFile(archive)as z:
 assert z.namelist()==[r["path"]for r in rows]and z.testzip()is None
 for row in rows:
  zi=z.getinfo(row["path"]);raw=z.read(zi);assert pin(raw)==row["content"]and raw==(os.readlink(source/row["path"]).encode()if row["kind"]=="symlink"else(source/row["path"]).read_bytes())
  pos=zi.header_offset;h=struct.unpack_from("<IHHHHHIIIHH",packed,pos);assert h[0]==0x04034b50;start=pos+30+h[-2]+h[-1];compressed=packed[start:start+zi.compress_size]
  d=zlib.decompressobj(-15);full=d.decompress(compressed)+d.flush();assert full==raw and d.eof and not d.unused_data and not d.unconsumed_tail and (zlib.crc32(raw)&0xffffffff)==zi.CRC
parts=[]
for i,off in enumerate(range(0,len(packed),32768)):
 chunk=packed[off:off+32768];part={"schema":"heptatorch.complete-original-zip-part.v1","index":i,"offset":off,"decoded":pin(chunk),"data_base64":base64.b64encode(chunk).decode()}
 raw=(json.dumps(part,sort_keys=True,separators=(",",":"))+"\n").encode();p=out/("part-%04d.json"%i);p.write_bytes(raw);assert p.read_bytes()==raw
 parts.append({"path":p.name,**pin(raw),"index":i,"offset":off,"decoded":pin(chunk)})
index={"schema":"heptatorch.lowp-contiguous.lawful-prefix-complete-custody.v1","original_capture_job":"1a2d5b649d2-2493-f4a","source_root":str(source),"archive":pin(packed),"members":rows,"parts":parts,"all_original_members_exactly_read_back":True,"symlink_targets_preserved_as_exact_link_bytes_without_following":True,"all_CRC_raw_DEFLATE_EOF_and_SHA_Git":True,"new_native_execution":False}
raw=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode();p=out/"INDEX.json";p.write_bytes(raw);assert p.read_bytes()==raw
print(json.dumps({"path":str(p),"pin":pin(raw),"archive":pin(packed),"members":len(rows),"decoded":sum(r["content"]["bytes"]for r in rows),"parts":len(parts)}))
