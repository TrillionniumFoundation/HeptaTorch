#!/usr/bin/env python3
"""Copy only explicitly selected original report/terminal bodies; never execute them."""
import hashlib,json,os,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
R=Path("/tmp/heptatorch-source-rel8-ci53261004416-local-v2")
C=R/"complete";OUT=R/"original-core-v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def whole(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source")
 t=tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==t,"same opened source")
  b=f.read()
 need(tuple(getattr(p.lstat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==t and len(b)==s.st_size,"stable whole source")
 return b
def main():
 start=time.monotonic();raw=whole(R/"COMPLETE_ARTIFACT_READBACK.json");need(pin(raw)["sha256"]=="47c77f148c6de34ef4aa16be87b8f48c11be3b8b5e7b040b322e1fdebf55d5da","fixed entire636 census")
 census=json.loads(raw);rows=[q for q in census["files"]if(q["path"].endswith(".json")or q["path"].endswith("/stdout")or q["path"].endswith("/stderr"))and q["bytes"]<=1000000]
 need(len(rows)==199 and sum(q["bytes"]for q in rows)==4192483,"exact original report population")
 OUT.mkdir(exist_ok=False);expected={};copied=[]
 manifest={"schema":"heptatorch.rel8-ci53261004416.complete-original-report-core.v1","run_id":53261004416,"attempt":1,"head":"4603e51cd6aaf64b1676eccddef7760197c88fdb","original_archive":census["archive"],"all_original636_members_previously_verified":True,"selected_original_file_count":199,"selected_decoded_bytes":4192483,"files":rows,"complete_binary_ZIP_separately_transported":True,"native_or_model_or_CI_reexecuted":False}
 m=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(OUT/"MANIFEST.json").write_bytes(m)
 expected["MANIFEST.json"]=(pin(m),0o100644<<16)
 with zipfile.ZipFile(OUT/"ORIGINAL_REPORTS.zip","x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  zi=zipfile.ZipInfo("MANIFEST.json",(1980,1,1,0,0,0));zi.external_attr=0o100644<<16;zi.compress_type=8;z.writestr(zi,m)
  for q in rows:
   rel=PurePosixPath(q["path"]);need(not rel.is_absolute()and ".."not in rel.parts and rel.as_posix()==q["path"],"exact safe original path")
   b=whole(C/q["path"]);p=pin(b);need(all(p[k]==q[k]for k in("bytes","sha256","git_blob_sha")),"whole original body pin")
   name="originals/"+q["path"];zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.external_attr=q["external_attributes"];zi.compress_type=8;z.writestr(zi,b)
   expected[name]=(p,q["external_attributes"]);copied.append({"path":q["path"],**p})
 archive=whole(OUT/"ORIGINAL_REPORTS.zip");verified=[]
 with zipfile.ZipFile(OUT/"ORIGINAL_REPORTS.zip")as z:
  infos=z.infolist();need(len(infos)==200 and len({i.filename for i in infos})==200 and set(expected)=={i.filename for i in infos},"complete200 capsule")
  for i in infos:
   p,mode=expected[i.filename];off=i.header_offset
   h=struct.unpack("<IHHHHHIIIHH",archive[off:off+30]);need(h[0]==0x04034b50 and h[2]==0 and h[3]==8,"ordinary local header")
   name=archive[off+30:off+30+h[9]].decode();need(name==i.filename and h[6]==i.CRC and h[7]==i.compress_size and h[8]==i.file_size,"whole local central join")
   a=off+30+h[9]+h[10];comp=archive[a:a+i.compress_size];d=zlib.decompressobj(-15);b=d.decompress(comp,i.file_size+1);b+=d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC,"single DEFLATE fullEOF CRC")
   need(pin(b)==p and i.external_attr==mode and z.read(i)==b,"whole independent corpus inverse and mode")
   if i.filename!="MANIFEST.json":need(whole(C/i.filename.removeprefix("originals/"))==b,"all199 original after binding")
   verified.append({"path":i.filename,**p,"external_attributes":mode,"CRC32":i.CRC})
 report={"schema":"heptatorch.rel8-ci53261004416.original-core-capture-and-inverse.v1","status":"PASS_ALL199_ORIGINAL_REPORTS_AND_COMPLETE200_MEMBER_INVERSE","archive":pin(archive),"manifest":pin(m),"files":verified,"decoded_bytes":sum(x["bytes"]for x in verified),"all_original64bit_JSON_lexemes_preserved":True,"original_archive_reconstructed_or_recompressed":False,"native_or_model_or_CI_reexecuted":False,"elapsed_seconds":time.monotonic()-start}
 rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(OUT/"REPORT.json").write_bytes(rb)
 print(json.dumps({"status":report["status"],"report":pin(rb),"archive":pin(archive)},sort_keys=True))
if __name__=="__main__":main()
