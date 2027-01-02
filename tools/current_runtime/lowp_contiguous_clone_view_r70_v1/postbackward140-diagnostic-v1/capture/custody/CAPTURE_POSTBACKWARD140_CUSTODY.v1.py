import base64,hashlib,json,os,resource,signal,stat,zipfile,zlib,struct
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
source=root/"actual-lawful-postbackward140-v1";out=root/"lawful-postbackward140-custody-v1";out.mkdir()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def stable(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
rows=[];archive=out/"COMPLETE_LAWFUL_PREFIX.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for path in sorted(source.rglob("*")):
  if not path.is_file():continue
  st=path.stat();assert not path.is_symlink()and stat.S_ISREG(st.st_mode)
  raw=path.read_bytes();assert stable(path.stat())==stable(st)
  name=path.relative_to(source).as_posix();info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IMODE(st.st_mode)|stat.S_IFREG)<<16
  z.writestr(info,raw)
  rows.append({"path":name,"content":pin(raw),"mode":stat.S_IMODE(st.st_mode),"original_mtime_ns":str(st.st_mtime_ns),"physical_identity_not_inherited":True})
packed=archive.read_bytes()
with zipfile.ZipFile(archive)as z:
 assert z.namelist()==[r["path"]for r in rows]and z.testzip()is None
 for row in rows:
  zi=z.getinfo(row["path"]);raw=z.read(zi);assert pin(raw)==row["content"]and raw==(source/row["path"]).read_bytes()
  pos=zi.header_offset;h=struct.unpack_from("<IHHHHHIIIHH",packed,pos);assert h[0]==0x04034b50;start=pos+30+h[-2]+h[-1];compressed=packed[start:start+zi.compress_size]
  d=zlib.decompressobj(-15);full=d.decompress(compressed)+d.flush();assert full==raw and d.eof and not d.unused_data and not d.unconsumed_tail and (zlib.crc32(raw)&0xffffffff)==zi.CRC
parts=[]
for i,off in enumerate(range(0,len(packed),32768)):
 chunk=packed[off:off+32768];part={"schema":"heptatorch.complete-original-zip-part.v1","index":i,"offset":off,"decoded":pin(chunk),"data_base64":base64.b64encode(chunk).decode()}
 raw=(json.dumps(part,sort_keys=True,separators=(",",":"))+"\n").encode();p=out/("part-%04d.json"%i);p.write_bytes(raw);assert p.read_bytes()==raw
 parts.append({"path":p.name,**pin(raw),"index":i,"offset":off,"decoded":pin(chunk)})
index={"schema":"heptatorch.lowp-contiguous.lawful-prefix-complete-custody.v1","original_capture_job":"1a2d5ec849e-2493-1361","source_root":str(source),"archive":pin(packed),"members":rows,"parts":parts,"all_original_members_exactly_read_back":True,"complete_stable_content_identity_fields":["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"],"access_time_is_not_a_content_identity_field":True,"all_CRC_raw_DEFLATE_EOF_and_SHA_Git":True,"new_native_execution":False}
raw=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode();p=out/"INDEX.json";p.write_bytes(raw);assert p.read_bytes()==raw
print(json.dumps({"path":str(p),"pin":pin(raw),"archive":pin(packed),"members":len(rows),"decoded":sum(r["content"]["bytes"]for r in rows),"parts":len(parts)}))
