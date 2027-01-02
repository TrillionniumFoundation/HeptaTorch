#!/usr/bin/env python3
"""Restore all199 unchanged original report bodies from five fixed Git transports."""
import argparse,base64,hashlib,json,os,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
INDEX_BYTES=3054
INDEX_SHA="19277818e0ce3b69130ddf1ed80a1fbec601039a1dc014a364559418922d629e"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def whole(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular input")
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns");before=tuple(getattr(s,k)for k in fields)
 with p.open("rb")as f:
  need(tuple(getattr(os.fstat(f.fileno()),k)for k in fields)==before,"opened same input");b=f.read()
 need(tuple(getattr(p.lstat(),k)for k in fields)==before and len(b)==s.st_size,"whole stable input")
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--index",type=Path,required=True);ap.add_argument("--parts-root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();start=time.monotonic()
 raw=whole(a.index);need(len(raw)==INDEX_BYTES and hashlib.sha256(raw).hexdigest()==INDEX_SHA,"whole fixed INDEX");idx=json.loads(raw)
 need(len(idx["parts"])==5 and idx["capsule_members"]==200 and idx["original_file_count"]==199,"fixed entire population")
 data=bytearray();partpins=[]
 for i,r in enumerate(idx["parts"]):
  need(r["index"]==i and r["path"]=="original-core/part%04d.json"%i and r["offset"]==len(data),"fixed part order and path")
  raw=whole(a.parts_root/r["path"]);p=pin(raw);need(p["bytes"]==r["bytes"]and p["sha256"]==r["sha256"]and p["git_blob_sha"]==r["sha"],"whole transported Git identity")
  j=json.loads(raw);b=base64.b64decode(j["data_base64"],validate=True);need(base64.b64encode(b).decode()==j["data_base64"]and j["part_index"]==i and j["part_count"]==5 and j["offset"]==len(data),"canonical complete interval")
  need(len(b)==j["bytes"]==r["decoded_bytes"]and hashlib.sha256(b).hexdigest()==j["sha256"]==r["decoded_sha256"],"exact decoded interval");data.extend(b);partpins.append(p)
 need(pin(data)==idx["archive"],"complete archive body")
 a.output.mkdir(parents=True,exist_ok=False);archive=a.output/"ORIGINAL_REPORTS.zip";archive.write_bytes(data);records=[];lp=0
 end=len(data)-22;need(data[end:end+4]==b"PK\x05\x06","exact EOCD")
 e=struct.unpack("<IHHHHIIH",data[end:]);need(e[1:5]==(0,0,200,200)and e[7]==0 and e[6]+e[5]==end,"whole central directory");central=e[6]
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==200 and len({i.filename for i in infos})==200,"all200 members")
  m=z.read("MANIFEST.json");mp=pin(m);mr=idx["manifest"];need(mp["bytes"]==mr["bytes"]and mp["sha256"]==mr["sha256"]and mp["git_blob_sha"]==mr["sha"],"whole original manifest")
  manifest=json.loads(m);need(manifest["selected_original_file_count"]==199 and manifest["selected_decoded_bytes"]==4192483 and len(manifest["files"])==199,"complete source inventory")
  expected={"originals/"+q["path"]:q for q in manifest["files"]};need(set(expected)|{"MANIFEST.json"}=={i.filename for i in infos},"exact member names")
  for i in infos:
   name=i.filename;q=PurePosixPath(name);need(not q.is_absolute()and ".."not in q.parts and "\\"not in name and q.as_posix()==name and not i.is_dir(),"safe original member")
   need(i.header_offset==lp and i.compress_type==8 and i.flag_bits==0,"contiguous unencrypted DEFLATE members")
   h=struct.unpack("<IHHHHHIIIHH",data[lp:lp+30]);need(h[0]==0x04034b50 and h[2]==0 and h[3]==8 and h[6]==i.CRC and h[7]==i.compress_size and h[8]==i.file_size,"full local central binding")
   n=data[lp+30:lp+30+h[9]].decode();need(n==name,"same local filename");off=lp+30+h[9]+h[10];packed=data[off:off+i.compress_size];d=zlib.decompressobj(-15);b=d.decompress(packed,i.file_size+1);b+=d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC and z.read(i)==b,"full raw EOF/CRC independent decoder")
   p=pin(b)
   if name!="MANIFEST.json":
    want=expected[name];need(all(p[k]==want[k]for k in("bytes","sha256","git_blob_sha"))and i.external_attr==want["external_attributes"],"unchanged whole original body and mode")
   target=a.output/"restored"/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);os.chmod(target,(i.external_attr>>16)&0o777);need(pin(whole(target))==p,"full materialized readback")
   records.append({"path":name,**p,"external_attributes":i.external_attr});lp=off+i.compress_size
 need(lp==central and sum(r["bytes"]for r in records)==idx["decoded_bytes"],"entire compressed and decoded EOF")
 report={"schema":"heptatorch.rel8-ci53261004416.exact-core-restoration.v1","status":"PASS_ALL199_ORIGINALS_AND200_WHOLE_MEMBERS","archive":pin(data),"parts":partpins,"files":records,"old_physical_identity_inherited":False,"native_or_model_or_CI_executed":False,"elapsed_seconds":time.monotonic()-start}
 out=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(a.output/"REPORT.json").write_bytes(out);print(json.dumps({"status":report["status"],"report":pin(out)},sort_keys=True))
if __name__=="__main__":main()
