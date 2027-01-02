#!/usr/bin/env python3
"""Restore all147 original39db files from the39 immutable Git carrier parts; execute nothing."""
import argparse,base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zlib
from pathlib import Path,PurePosixPath
INDEX_PIN={"bytes":143392,"sha256":"69b2799cedf7d02c1bfa7218dc17307e1094423ede2766b6382f2fdf697c61c4","git_blob_sha":"082f598b2ee8919d13a9928ade879acc853c3b70"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
 p=PurePosixPath(name);need(not p.is_absolute()and name==str(p)and name!=""and ".."not in p.parts and "\\"not in name,"exact safe original name")
 return root.joinpath(*p.parts)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--carrier-root",type=Path,default=Path(__file__).resolve().parent);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(90);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 root=a.carrier_root.resolve();out=a.output
 need(out.is_absolute()and not out.exists()and not out.is_symlink(),"new absolute output only")
 iraw=(root/"INDEX.json").read_bytes();need(pin(iraw)==INDEX_PIN,"complete original INDEX");idx=json.loads(iraw)
 need(idx["member_count"]==147 and idx["expanded_bytes"]==42286858 and len(idx["parts"])==39,"exact complete population")
 packed=bytearray();inputs=[]
 for item in idx["parts"]:
  p=relative(root,item["path"]);need(p.is_file()and not p.is_symlink(),"regular original part")
  before=physical(p);raw=p.read_bytes();need(physical(p)==before and pin(raw)==item["encoded"],"whole part read")
  need(raw.endswith(b"\n")and b"\n"not in raw[:-1],"single canonical base64 line")
  decoded=base64.b64decode(raw[:-1],validate=True);need(base64.b64encode(decoded)+b"\n"==raw and pin(decoded)==item["decoded"],"complete original decoded part")
  need(item["offset"]==len(packed),"all original contiguous parts");packed.extend(decoded);inputs.append(dict(path=str(p),physical=before,content=item["encoded"]))
 need(pin(packed)==idx["ZIP"],"complete original ZIP")
 u16=lambda o:struct.unpack_from("<H",packed,o)[0];u32=lambda o:struct.unpack_from("<I",packed,o)[0]
 end=len(packed)-22;need(end>=0 and u32(end)==0x06054b50 and u16(end+4)==u16(end+6)==u16(end+20)==0,"exact EOF central trailer")
 count=u16(end+10);central=u32(end+16);need(count==147 and u16(end+8)==count and central+u32(end+12)==end,"complete central directory")
 expected={r["path"]:r for r in idx["members"]};need(len(expected)==147,"all unique INDEX members");seen=set();cp=central;lp=expanded=0;rows=[]
 out.mkdir(parents=True,exist_ok=False)
 for _ in range(count):
  need(cp+46<=end and u32(cp)==0x02014b50,"whole central header")
  flag,method=u16(cp+8),u16(cp+10);crc,clen,size=u32(cp+16),u32(cp+20),u32(cp+24);nl,el,comment=u16(cp+28),u16(cp+30),u16(cp+32);mode=u32(cp+38)>>16;lo=u32(cp+42)
  need(flag==0 and method in(0,8)and u16(cp+34)==0 and(u16(cp+4)>>8)==3,"original regular ZIP encoding")
  need(cp+46+nl+el+comment<=end,"whole central span");name=bytes(packed[cp+46:cp+46+nl]).decode("utf-8","strict")
  need(name in expected and name not in seen,"one original member");seen.add(name);e=expected[name]
  need(lo==lp and lo+30<=central and u32(lo)==0x04034b50 and u16(lo+6)==flag and u16(lo+8)==method and u32(lo+14)==crc and u32(lo+18)==clen and u32(lo+22)==size,"complete matching local header")
  ln,le=u16(lo+26),u16(lo+28);bs=lo+30+ln+le;be=bs+clen
  need(bytes(packed[lo+30:lo+30+ln]).decode("utf-8","strict")==name and be<=central,"complete local name/body")
  data=bytes(packed[bs:be])
  if method==8:
   d=zlib.decompressobj(-15);body=d.decompress(data,size+1);need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete rawDEFLATE EOF")
  else:body=data
  content=pin(body);need(content=={k:e[k]for k in("bytes","sha256","git_blob_sha")}and len(body)==size and(binascii.crc32(body)&0xffffffff)==crc==e["crc32"],"complete original member SHA/Git/CRC")
  need(mode==(stat.S_IFREG|e["mode"])and mode==int(e["physical_before"]["st_mode"])and e["physical_before"]==e["physical_after"],"complete regular type and exact original permission mode")
  target=relative(out,name);target.parent.mkdir(parents=True,exist_ok=True);need(not target.exists()and not target.is_symlink(),"new member")
  with target.open("xb")as f:need(f.write(body)==len(body),"complete original output")
  os.chmod(target,e["mode"]);mt=int(e["physical_before"]["st_mtime_ns"]);os.utime(target,ns=(mt,mt))
  need(pin(target.read_bytes())==content and stat.S_IMODE(target.stat().st_mode)==e["mode"]and target.stat().st_mtime_ns==mt,"whole restored content/mode/mtime readback")
  rows.append(dict(path=name,content=content,CRC32=crc,mode=e["mode"],new_physical=physical(target)));expanded+=size;lp=be;cp+=46+nl+el+comment
 need(lp==central and cp==end and expanded==42286858 and seen==set(expected),"all local/central EOF and exact complete147")
 need({str(p.relative_to(out))for p in out.rglob("*")if p.is_file()}==seen,"complete restored population before report")
 for item in inputs:
  p=Path(item["path"]);need(physical(p)==item["physical"]and pin(p.read_bytes())==item["content"],"whole original carrier stable")
 need(time.process_time()-cpu<=60 and time.monotonic()-start<=90,"original restoration resource bounds")
 report=dict(schema="heptatorch.capacity39db.restore147.v1",status="PASS_RESTORED_COMPLETE147_ORIGINAL_BYTES",INDEX=INDEX_PIN,ZIP=idx["ZIP"],members=rows,member_count=147,expanded_bytes=expanded,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=268435456,nice=19),historical_input_physical_inherited=False,source_or_native_execution=False)
 raw=enc(report)
 with(out/"RESTORE_REPORT.json").open("xb")as f:need(f.write(raw)==len(raw),"complete report")
 need((out/"RESTORE_REPORT.json").read_bytes()==raw,"whole report readback")
 print(json.dumps({k:report[k]for k in("status","member_count","expanded_bytes","CPU_seconds","wall_seconds")},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
