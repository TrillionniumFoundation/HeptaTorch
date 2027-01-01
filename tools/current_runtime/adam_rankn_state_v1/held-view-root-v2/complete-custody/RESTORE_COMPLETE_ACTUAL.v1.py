#!/usr/bin/env python3
"""Restore all frozen evidence bytes; never execute any archived worker or image."""
import argparse,base64,hashlib,io,json,os,resource,signal,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(x,m):
 if not x:raise ValueError(m)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--frozen",required=True,type=Path);a.add_argument("--output",required=True,type=Path);v=a.parse_args();root=v.frozen.resolve(strict=True);out=v.output
 need(out.is_absolute()and not out.exists()and not any(p.is_symlink()for p in out.parents),"new ordinary absolute output");out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 rb=(root/"REPORT.json").read_bytes();need((len(rb),pin(rb)["sha256"])==(31159,"66286f0f3bd4ee717e8db861ff986de2c452ddc5e55d8cf321dd1602b0dd7e83"),"fixed custody report")
 r=json.loads(rb);ib=(root/"COMPLETE_ARTIFACT_INDEX.json").read_bytes();need(pin(ib)==r["index"],"whole fixed index");index=json.loads(ib);pieces=[];at=0
 for i,x in enumerate(r["parts"]):
  b=(root/x["path"]).read_bytes();need(pin(b)==x["content"],"whole encoded part");p=json.loads(b);need(p["index"]==i and p["offset"]==at and p["whole_archive"]==r["archive"],"whole ordered binding");b=base64.b64decode(p["base64"],validate=True);need(pin(b)==p["decoded"]==x["decoded"],"whole decoded part");pieces.append(b);at+=len(b)
 carrier=b"".join(pieces);need(pin(carrier)==r["archive"]==index["archive"],"whole exact original ZIP");rows={x["path"]:x for x in index["files"]};actual=[]
 with zipfile.ZipFile(io.BytesIO(carrier))as z:
  members=z.infolist();need(len(members)==len(rows)==724 and {x.filename for x in members}==set(rows),"all724 exact members")
  for member in members:
   name=member.filename;q=PurePosixPath(name);need(not q.is_absolute()and ".."not in q.parts and "\\"not in name and str(q)==name,"safe exact member")
   off=member.header_offset;need(carrier[off:off+4]==b"PK\x03\x04","local header");n,e=struct.unpack_from("<HH",carrier,off+26);begin=off+30+n+e;packed=carrier[begin:begin+member.compress_size];d=zlib.decompressobj(-15);body=d.decompress(packed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and z.read(member)==body and zlib.crc32(body)&0xffffffff==member.CRC,"whole raw DEFLATE/CRC/EOF")
   row=rows[name];need(pin(body)==row["content"],"whole exact decoded member");p=out/"original"/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:need(f.write(body)==len(body),"whole create-only restoration")
   old=row["historical_physical"];os.chmod(p,old["st_mode"]&0o777);os.utime(p,ns=(old["st_mtime_ns"],old["st_mtime_ns"]));st=p.stat();need(p.read_bytes()==body and st.st_mode==old["st_mode"]and st.st_mtime_ns==old["st_mtime_ns"],"whole new bytes/mode/mtime")
   actual.append(dict(path=name,content=pin(body),new_inode=st.st_ino,new_device=st.st_dev,historical_inode_identity_not_inherited=True))
 need(time.process_time()-cpu<=60 and time.monotonic()-start<90,"same custody bounds");signal.alarm(0)
 report=dict(status="PASS_RESTORED_COMPLETE724_FROZEN_ORIGINALS",files_count=len(actual),decoded_bytes=sum(x["content"]["bytes"]for x in actual),archive=pin(carrier),files=actual,worker_or_native_or_VM_executed=False,historical_failures_unchanged=True,historical_damaged_input_workers_must_not_be_executed=True,qualification_inherited=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with(out/"REPORT.json").open("xb")as f:need(f.write(raw)==len(raw),"complete restore report")
 print(json.dumps({k:report[k]for k in("status","files_count","decoded_bytes","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
