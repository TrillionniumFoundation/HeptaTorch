#!/usr/bin/env python3
"""Preserve every completed native9c artifact, read-only; no native/model execution."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def version(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary source")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular artifact");raw=f.read();b=os.fstat(f.fileno());need(f.read()==b"","actual EOF")
 need(version(a)==version(b)==version(p.lstat())and len(raw)==a.st_size,"stable whole body");return raw,{"path":str(p),**pin(raw),"version":version(a)}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole readback");return {"path":str(p),**pin(b)}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--controller",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();need(not a.output.exists(),"new preservation identity");a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("bounded60-second preservation only")));signal.alarm(60);start=time.monotonic();cpu=time.process_time()
 raw,controller=read(a.controller);need(pin(raw)=={"bytes":12231,"sha256":"7a6b90b9ded8bbb45591429db88e8d972cbbd65280c7263775543509c2df1cff","git_blob_sha":"79cc1a053df1853e5825ae91ac3f055c0924ce81"},"exact actual original native9c controller")
 fs=sorted((p for p in a.root.rglob('*')if p.is_file()),key=lambda p:p.relative_to(a.root).as_posix());need(len(fs)==205,"complete205 result files")
 r=json.loads(read(a.root/"REPORT.json")[0]);j=json.loads(read(a.root/"cold/build.json")[0]);need(r["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and r["exit_code"]==0 and r["stdout_EOF"]is True and r["stderr_EOF"]is True and r["whole_inputs_after_equal"]is True,"actual original native65 result")
 need(not r["hard_resource_qualification"]and not r["aggregate_cgroup_enforced"]and not r["native_application_executed"]and not r["whole_machine_readback"],"precise diagnostic boundaries")
 need(j["status"]=="PASS_NATIVE_BUILD_ONLY"and j["objects_reused"]is False and len(j["units"])==64 and len(j["processes"])==65 and j["limits"]==r["original14_limits"]and len(j["limits"])==14,"all original64 new objects and65 processes with all14 limits")
 need((j["native_bytes"],j["native_sha256"])==(16777216,"bda01641a9ee1dba56cce7acde8b17c9cdc52d1a50384b4900ac11a8c0aa182d")and(j["functions"],j["blocks"],j["instructions"] ,j["source_sha256"])==(4524,44594,210229,"9c943e5a5954ca77aa0079dcfa048185b31271b9f9bf683a99fe18ac9e9e4adc"),"exact actual new source and image")
 for x in j["processes"]:need(x["started"]is True and x["exit_code"]==0 and x["stdout_EOF"]is True and x["stderr_EOF"]is True and not x.get("timed_out",False)and x["stderr_bytes"]==0,"every original actual compiler/linker terminal")
 rows=[];archive=a.output/"COMPLETE_NATIVE9C943E5A.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in fs:
   raw,row=read(p);name=p.relative_to(a.root).as_posix();zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6);rows.append({"member":name,**row})
 zipraw,ziprow=read(archive);readbacks=[]
 with zipfile.ZipFile(archive)as z:
  need(z.namelist()==[x["member"]for x in rows],"all205 exact ordered members")
  for row in rows:
   zi=z.getinfo(row["member"]);raw=z.read(zi);fields=struct.unpack_from("<4s5H3I2H",zipraw,zi.header_offset);need(fields[0]==b"PK\x03\x04"and fields[3]==8,"exact deflated original local header");at=zi.header_offset+30+fields[-2]+fields[-1];packed=zipraw[at:at+zi.compress_size];d=zlib.decompressobj(-15);v=d.decompress(packed);need(d.eof and not d.unused_data and not d.unconsumed_tail and v==raw,"whole raw DEFLATE EOF")
   need(pin(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}and(zlib.crc32(raw)&0xffffffff)==zi.CRC and len(raw)==zi.file_size,"every whole CRC length SHA Git body")
   now,current=read(Path(row["path"]));need(now==raw and current=={k:row[k]for k in current},"every original unchanged after whole readback");readbacks.append({"member":row["member"],"compressed_bytes":zi.compress_size,"CRC32":zi.CRC,"local_header_offset":zi.header_offset,"raw_DEFLATE_EOF":True})
 parts=[];transport=a.output/"transport";transport.mkdir()
 for i,at in enumerate(range(0,len(zipraw),196608)):
  chunk=zipraw[at:at+196608];doc={"schema":"heptatorch.native9c.complete-zip-part.v1","index":i,"offset":at,"chunk":pin(chunk),"whole_zip":pin(zipraw),"base64":base64.b64encode(chunk).decode()};name="part-%04d.json"%i;pr=write(transport/name,enc(doc));parts.append({"file":"transport/"+name,"index":i,"offset":at,"chunk":pin(chunk),**{k:pr[k]for k in("bytes","sha256","git_blob_sha")}})
 rebuilt=b''.join(base64.b64decode(json.loads((a.output/x["file"]).read_bytes())["base64"],validate=True)for x in parts);need(rebuilt==zipraw,"complete new ZIP carrier inverse")
 report={"schema":"heptatorch.native9c.complete205-preservation.v1","status":"PASS_COMPLETE205_ORIGINAL_LOCAL_NATIVE_ARTIFACTS_CRC_SHA_GIT_EOF","source_root":str(a.root),"controller":controller,"files":rows,"all205_raw_DEFLATE_readbacks":readbacks,"zip":ziprow,"part_count":len(parts),"decoded_file_bytes":sum(x["bytes"]for x in rows),"original_complete_build":pin((a.root/"cold/build.json").read_bytes()),"original_report":pin((a.root/"REPORT.json").read_bytes()),"all_original14_caps":j["limits"],"original_session_id_observed":12415,"raw_top_level_tool_terminal_carrier_available":False,"all_original65_process_records_and_stream_bodies_preserved":True,"new_native_or_source_model_executed":False,"hard_resource_qualification":False,"whole_machine_readback":False,"application_qualification":False,"old_af72_qualification_inherited":False,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu}
 write(a.output/"COMPLETE205_READBACK.json",enc(report));index={"schema":"heptatorch.native9c.complete205-zip-transport.v1","archive":pin(zipraw),"parts":parts,"members":205,"decoded_file_bytes":report["decoded_file_bytes"],"all_member_Body_CRC_SHA_Git_EOF_verified":True,"whole_zip_inverse_verified":True,"report":pin(enc(report)),"new_native_execution":False};write(a.output/"INDEX.json",enc(index));signal.alarm(0);print(json.dumps({"status":report["status"],"archive":pin(zipraw),"report":pin(enc(report)),"parts":len(parts),"wall_seconds":report["elapsed_seconds"],"CPU_seconds":report["CPU_seconds"]},sort_keys=True))
if __name__=="__main__":main()
