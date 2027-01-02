#!/usr/bin/env python3
"""Restore every archived byte into new physical files; never execute originals."""
import argparse,base64,hashlib,io,json,os,pathlib,resource,signal,stat,time,zipfile
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def regular(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=regular(p);b=p.read_bytes();assert regular(p)==a and len(b)==a[4];return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--index",required=True);ap.add_argument("--index-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
 ip=pathlib.Path(a.index);ib=read(ip);assert pin(ib)["sha256"]==a.index_sha256;j=json.loads(ib)
 assert j["schema"]=="heptatorch.c7-regressions.complete-custody-index.v1"and j["original_file_count"]<=2048 and j["total_original_bytes"]<=134217728
 assert 0<j["archive"]["bytes"]<=67108864
 data=bytearray();held=[]
 for k,row in enumerate(j["carriers"]):
  name=pathlib.PurePosixPath(row["path"]);assert name.as_posix()=="carriers/part-%03d.json"%k
  p=ip.parent/name;pb=read(p);assert pin(pb)==row["content"];held.append((p,pb));x=json.loads(pb)
  b=base64.b64decode(x["base64"],validate=True);assert x["schema"]=="heptatorch.exact-zip-carrier.v1"and x["index"]==k and x["offset"]==row["offset"]==len(data)
  assert pin(b)==x["decoded"]==row["decoded"];data.extend(b);assert len(data)<=j["archive"]["bytes"]
 assert pin(data)==j["archive"]
 out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False);records=[]
 with zipfile.ZipFile(io.BytesIO(data))as z:
  assert z.testzip()is None;mb=z.read("ORIGINALS.json");assert pin(mb)==j["originals"];m=json.loads(mb)
  assert m["schema"]=="heptatorch.c7-regressions.complete-original-census.v1"and m["file_count"]==j["original_file_count"]==len(m["files"])
  assert sum(x["content"]["bytes"]for x in m["files"])==j["total_original_bytes"]==m["total_original_bytes"]
  expected=[x["path"]for x in m["files"]]+["ORIGINALS.json"];assert z.namelist()==expected and len(set(expected))==len(expected)
  for row in m["files"]:
   name=pathlib.PurePosixPath(row["path"]);assert not name.is_absolute()and all(s not in("..",".","")for s in name.parts)
   assert name.parts[0]in("v1","v2","client16","inputs")and len(name.parts)>1
   zi=z.getinfo(name.as_posix());assert not zi.is_dir()and stat.S_ISREG(zi.external_attr>>16)and not(zi.flag_bits&1)
   assert zi.file_size==row["content"]["bytes"];b=z.read(zi);assert pin(b)==row["content"]
   p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f: assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
   os.chmod(p,stat.S_IMODE(row["physical"][2]));assert read(p)==b
   ph=regular(p);assert ph[:2]!=row["physical"][:2]
   records.append({"path":row["path"],"content":row["content"],"new_physical":ph})
 for p,pb in held: assert read(p)==pb
 assert read(ip)==ib
 for row in records: assert pin(read(out/row["path"]))==row["content"]
 c=time.process_time()-cpu;w=time.monotonic()-started;assert c<=60 and w<=90
 result={"schema":"heptatorch.c7-regressions.full-restoration.v1","status":"PASS_COMPLETE_BYTES_AND_NEW_PHYSICAL_READBACK","index":pin(ib),"archive":j["archive"],"file_count":len(records),"total_original_bytes":j["total_original_bytes"],"archive_member_count":len(expected),"all_members_CRC_and_exact_bytes":True,"old_physical_not_inherited":True,"new_native_or_Torch_execution":False,"CPU_seconds":c,"wall_seconds":w,"limits":{"CPU":60,"alarm":90,"address_space":536870912},"files":records}
 rb=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
 with(out/"RESTORATION_REPORT.json").open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
 assert read(out/"RESTORATION_REPORT.json")==rb
 print(json.dumps({k:v for k,v in result.items()if k!="files"},sort_keys=True))
if __name__=="__main__":main()
