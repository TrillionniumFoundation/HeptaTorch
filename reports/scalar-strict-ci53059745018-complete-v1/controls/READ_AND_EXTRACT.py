#!/usr/bin/env python3
"""Recover every byte of the fixed Scalar strict artifact; execute no archived code."""
import argparse,hashlib,json,os,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
EXPECTED=dict(bytes=290372804,sha256="6aa20893c3a993691a4fbe311aeec1276ec8803fcdc77ff0f8aa8c4992f270e3")
CENSUS=dict(bytes=606977,sha256="9059ad1cd57152fc34d44bdcbd38f8f81eb2fd0df5e9576b1656bcbe5b02d8c4")
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--archive",type=Path,required=True);ap.add_argument("--census",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 started=time.monotonic();need(not a.output.exists(),"fresh independent extraction");a.output.mkdir(parents=True)
 c_raw=a.census.read_bytes();need(pin(c_raw)==CENSUS,"fixed complete original census");c=json.loads(c_raw)
 need(c["archive"]==EXPECTED and c["members"]==1452 and c["decoded_bytes"]==662667853,"exact complete population")
 with a.archive.open("rb")as stream:
  before=os.fstat(stream.fileno());h=hashlib.sha256();count=0
  while True:
   block=stream.read(1048576)
   if not block:break
   count+=len(block);h.update(block)
  need(dict(bytes=count,sha256=h.hexdigest())==EXPECTED,"whole fixed artifact")
  stream.seek(max(0,count-65557));tail=stream.read();at=tail.rfind(b"PK\x05\x06")
  need(at>=0 and at+22+struct.unpack_from("<H",tail,at+20)[0]==len(tail),"exact ZIP EOCD EOF")
  need(version(os.fstat(stream.fileno()))==version(before),"stable archive")
 rows=c["files"];need(len(rows)==1452 and len({r["name"]for r in rows})==1452,"unique complete census")
 total=0
 with zipfile.ZipFile(a.archive)as archive:
  infos=archive.infolist();need(len(infos)==len(rows),"complete ZIP population")
  for info,row in zip(infos,rows):
   name=info.filename;p=PurePosixPath(name)
   need(str(p)==name and not p.is_absolute()and".."not in p.parts and "\\"not in name and not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16)and not info.flag_bits&1,"canonical ordinary ZIP member")
   need(row["name"]==name and row["bytes"]==info.file_size and row["CRC32"]==info.CRC,"ordered original metadata")
   target=a.output/p;target.parent.mkdir(parents=True,exist_ok=True)
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");crc=n=0
   with archive.open(info)as src,target.open("xb")as dst:
    while True:
     block=src.read(1048576)
     if not block:break
     n+=len(block);need(n<=info.file_size,"bounded member");h.update(block);g.update(block);crc=zlib.crc32(block,crc);dst.write(block)
    dst.flush();os.fsync(dst.fileno())
   need(n==row["bytes"]and h.hexdigest()==row["sha256"]and g.hexdigest()==row["git_blob_sha"]and crc&0xffffffff==row["CRC32"],"complete SHA Git CRC EOF")
   total+=n
 need(total==662667853 and version(a.archive.stat())==version(before),"whole stable artifact")
 report=dict(schema="heptatorch.scalar-strict.independent-complete-extraction.v1",status="PASS_ALL1452_COMPLETE_SHA_GIT_CRC_EOF",
  archive=EXPECTED,original_census=CENSUS,members=len(rows),decoded_bytes=total,all_complete_member_pins_equal=True,
  output=str(a.output),archive_version=list(version(before)),controller=pin(Path(__file__).read_bytes()),
  elapsed_seconds=time.monotonic()-started,native_executed=False,model_executed=False,cgroup_qualification=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();out=a.output.parent/"EXTRACTION_REPORT.json"
 with out.open("xb")as stream:stream.write(raw)
 need(out.read_bytes()==raw,"whole report")
 print(json.dumps(dict(status=report["status"],report=pin(raw),members=len(rows),decoded_bytes=total,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":main()
