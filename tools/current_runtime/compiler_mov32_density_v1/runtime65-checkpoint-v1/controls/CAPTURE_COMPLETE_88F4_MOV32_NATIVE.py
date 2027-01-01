"""Preserve every completed88f4 MOV32-producer native artifact without executing a tool or image."""
import argparse,base64,hashlib,json,os,stat,time,zipfile
from pathlib import Path,PurePosixPath
REPORT=(225001,"1c564e4d879dd4e0dfa8a4730b43b08c5b8d2127c2c150d3b9dbdb68eb35837c")
CONTROL=(12377,"fcf15e2fc3f75e0319870b2114c385290dfac6a4a994872f48e26fba9badc831")
RELATION=(28937,"07bf3c7894d569033381264ea4ae73684a9268d93e0f247a3cd572ed128891c9")
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 assert not any(x.is_symlink() for x in (p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)==fields(p.lstat())and len(b)==a.st_size
 if want is not None:assert (len(b),hashlib.sha256(b).hexdigest())==want
 return b,fields(a)
def main():
 a=argparse.ArgumentParser();a.add_argument("--native",type=Path,required=True)
 a.add_argument("--controller",type=Path,required=True);a.add_argument("--relation",type=Path,required=True)
 a.add_argument("--output",type=Path,required=True);x=a.parse_args();x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 rraw,_=read(x.native/"REPORT.json",REPORT);r=json.loads(rraw)
 assert r["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and r["stdout_EOF"]and r["stderr_EOF"]and r["exit_code"]==0
 assert r["elapsed_seconds"]<=600 and r["original_wall_seconds"]==600 and r["original_per_tool_wall_seconds"]==120 and r["requested_memory_bytes"]==4294967296
 assert r["aggregate_cgroup_enforced"]is False and r["hard_resource_qualification"]is False
 assert r["products"]["image"]["bytes"]==16441344 and r["products"]["image"]["sha256"]=="dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760"
 read(x.controller,CONTROL);read(x.relation,RELATION)
 source={str(p.relative_to(x.native)):p for p in x.native.rglob("*")if p.is_file()}
 assert len(source)==204 and sum(p.stat().st_size for p in source.values())==91273524
 source["controls/RUN_88F4_MOV32_PRODUCER_LOCAL65.v2.py"]=x.controller
 source["controls/RUN_88F4_MOV32_PRODUCER_LOCAL65.v2.COMPLETE_RELATION.json"]=x.relation
 rows=[]
 for name,p in sorted(source.items()):
  q=PurePosixPath(name);assert not q.is_absolute()and str(q)==name and ".."not in q.parts and "\\"not in name
  b,f=read(p);rows.append({"name":name,"original_path":str(p),"original_nine_fields":f,**pin(b)})
 manifest={"schema":"heptatorch.actual88f4-mov32-native65-complete-originals.v1","files":rows,
  "files_count":len(rows),"decoded_bytes":sum(e["bytes"]for e in rows),
  "native_tools_or_image_reexecuted":False,"all204_actual_output_files_preserved":True,
  "runtime_qualification":False,"aggregate_cgroup_qualification":False}
 mraw=enc(manifest);(x.output/"MANIFEST.json").write_bytes(mraw)
 zip_path=x.output/"COMPLETE_NATIVE_ORIGINALS.zip"
 with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
  for name,b in [("MANIFEST.json",mraw)]:
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.external_attr=0o100644<<16;z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
  for e in rows:
   b,f=read(source[e["name"]]);assert pin(b)=={k:e[k]for k in("bytes","sha256","git_blob_sha")}and f==e["original_nine_fields"]
   info=zipfile.ZipInfo(e["name"],(1980,1,1,0,0,0));info.external_attr=0o100644<<16
   z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 zraw=zip_path.read_bytes();decoded=0
 with zipfile.ZipFile(zip_path)as z:
  assert z.namelist()==["MANIFEST.json"]+[e["name"]for e in rows]
  assert z.read("MANIFEST.json")==mraw
  for e in rows:
   b=z.read(e["name"]);assert pin(b)=={k:e[k]for k in("bytes","sha256","git_blob_sha")};decoded+=len(b)
  assert z.testzip()is None
 assert decoded==manifest["decoded_bytes"]
 for e in rows:
  b,f=read(source[e["name"]]);assert pin(b)=={k:e[k]for k in("bytes","sha256","git_blob_sha")}and f==e["original_nine_fields"]
 parts=[]
 for i,off in enumerate(range(0,len(zraw),196608)):
  raw=zraw[off:off+196608];name="part-%03d.json"%i
  carrier=enc({"schema":"heptatorch.exact.binary-part.v1","offset":off,"part_bytes":len(raw),"part_sha256":hashlib.sha256(raw).hexdigest(),"base64":base64.b64encode(raw).decode()})
  (x.output/name).write_bytes(carrier);assert (x.output/name).read_bytes()==carrier
  parts.append({"name":name,"offset":off,"raw":pin(raw),"carrier":pin(carrier)})
 report={"schema":"heptatorch.complete88f4-mov32-native-originals-capture.v1","status":"PASS","zip":pin(zraw),"manifest":pin(mraw),
  "all207_members_CRC_and_full_SHA_readback":True,"decoded_files":len(rows)+1,"decoded_bytes":decoded+len(mraw),
  "all_original_physical_inputs_unchanged":True,"parts":parts,"whole_native_run_report":pin(rraw),
  "source_capture_only":True,"native_executed":False,"runtime_qualification":False,"aggregate_cgroup_qualification":False,
  "elapsed_seconds":time.monotonic()-start}
 (x.output/"TRANSPORT.json").write_bytes(enc(report))
 print(json.dumps({k:report[k]for k in("status","zip","manifest","decoded_files","decoded_bytes","elapsed_seconds")}))
if __name__=="__main__":main()
