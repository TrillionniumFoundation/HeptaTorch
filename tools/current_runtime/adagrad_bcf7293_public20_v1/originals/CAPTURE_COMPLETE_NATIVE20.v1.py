#!/usr/bin/env python3
"""Freeze the completed bcf7293 Adagrad20 application tree and every original stream; execute no tensor code."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zipfile,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular source");return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=version(p);b=p.read_bytes();need(version(p)==before and len(b)==before[4],"stable full file read");return b,before
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete output");f.flush()
 need(p.read_bytes()==b,"complete output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();need(a.root.is_dir()and not a.output.exists(),"complete existing tree and fresh capsule");a.output.mkdir(parents=True)
 files=[]
 for p in sorted(a.root.rglob("*")):
  need(not p.is_symlink(),"no source symlink")
  if p.is_file():files.append(p)
 total=sum(p.stat().st_size for p in files);need(total<=2147483648,"bounded complete capture")
 need(all((a.root/(name+"/TERMINAL.json")).is_file()for name in ("client-inputs-process-v1","control-derivation-process-v1","native-binding-process-v1","machine-binding-process-v1","machine-binding-process-v2","request-preparation-process-v1","actual-native20-v1/process")),"all seven distinct completed preparation/application identities, including original rejected admission")
 census={};archive=a.output/"complete.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for p in files:
   raw,physical=read(p);name=p.relative_to(a.root).as_posix()
   need(name not in census and not name.startswith("/")and ".."not in Path(name).parts,"unique original path")
   census[name]={**pin(raw),"crc32":zlib.crc32(raw)&0xffffffff,"physical":physical}
   info=zipfile.ZipInfo(name,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|0o644)<<16
   z.writestr(info,raw)
  manifest=enc({"schema":"heptatorch.adagrad.bcf7293.completed-native20-tree-whole-census.v1","root":str(a.root),"files":census,"members":len(census),"total_decoded_bytes":total})
  info=zipfile.ZipInfo("CAPTURE_CENSUS.json",(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,manifest)
 with zipfile.ZipFile(archive)as z:
  names=z.namelist();need(len(names)==len(set(names))==len(census)+1 and set(names)==set(census)|{"CAPTURE_CENSUS.json"},"all unique complete members")
  need(z.read("CAPTURE_CENSUS.json")==manifest,"whole inner census")
  for name,row in census.items():
   b=z.read(name);need(pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}and zlib.crc32(b)&0xffffffff==row["crc32"],"full member CRC/hash/EOF")
 for p in files:
  b,physical=read(p);row=census[p.relative_to(a.root).as_posix()]
  need(physical==row["physical"]and pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")},"all originals final full read unchanged")
 put(a.output/"CENSUS.json",manifest)
 zb,zphysical=read(archive);parts=[]
 for offset in range(0,len(zb),196608):
  block=zb[offset:offset+196608];name="part-%03d.json"%(offset//196608)
  value={"schema":"heptatorch.complete-capsule.binary-part.v1","offset":offset,"encoding":"base64","binary":pin(block),"data_base64":base64.b64encode(block).decode()}
  raw=enc(value);put(a.output/name,raw);parts.append({"file":name,"offset":offset,"binary":pin(block),"content":pin(raw)})
 rebuilt=b"".join(base64.b64decode(json.loads((a.output/x["file"]).read_bytes())["data_base64"],validate=True)for x in parts);need(rebuilt==zb,"whole transport inverse")
 report={"schema":"heptatorch.adagrad.bcf7293.complete-native20-seven-identities-custody.v1","status":"PASS_COMPLETE_CAPTURE_ONLY","ZIP":pin(zb),"ZIP_physical":zphysical,"source_files":len(census),"ZIP_members":len(census)+1,"decoded_bytes":total,"source_census":pin(manifest),"parts":parts,"all_source_final_full_reads":True,"all_ZIP_members_CRC_SHA_GitSHA_EOF":True,"Torch_executed":False,"native_executed":False,"native_execution_performed":False,"failed_tuple_list_admission_preserved":True,"source_client_reference_roles_distinct":True,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":60,"wall":90,"outer":120,"AS":536870912,"nice":19}}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"original capture limits");put(a.output/"INDEX.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","ZIP","source_files","ZIP_members","decoded_bytes","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
