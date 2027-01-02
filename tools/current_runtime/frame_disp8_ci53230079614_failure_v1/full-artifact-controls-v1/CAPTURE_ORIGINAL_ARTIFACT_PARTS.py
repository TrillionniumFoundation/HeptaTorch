#!/usr/bin/env python3
"""Lossless immutable carrier for the single original failed GitHub artifact."""
import base64,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
BASE=Path(__file__).resolve().parent
ARCHIVE=Path("/dev/shm/heptatorch-disp8-ci53230079614-recovery-v2/disp8-53230079614-original-artifact-18437907880.zip")
OUT=Path("/tmp/heptatorch-disp8-ci53230079614-complete-transport-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def version(p):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary full archive path")
 s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link original archive")
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only carrier")
 need(p.read_bytes()==b,"whole carrier readback");return pin(b)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();OUT.mkdir(exist_ok=False)
 before=version(ARCHIVE);raw=ARCHIVE.read_bytes();ap=pin(raw)
 need(ap["bytes"]==62974298 and ap["sha256"]=="4481072690e273c8922beecbd6e1ed928131df6729abfe6d5cc32701d97b5d64","whole official original archive")
 census=(BASE/"COMPLETE_ARTIFACT_READBACK.v2.json").read_bytes();need(pin(census)=={"bytes":211250,"sha256":"e7b0291686322ab94ee3e14e1c6a4d6ea565644d4628fd8118e2f516df01f0b5","git_blob_sha":"a502c440bcfd255258dbf6c889dcf0121cd5f8eb"},"complete actual readback census")
 j=json.loads(census);need(j["archive"]==ap and len(j["files"])==543 and j["decoded_bytes"]==203024993,"same entire actual543-member archive")
 cp=put(OUT/"COMPLETE_ARTIFACT_READBACK.json",census);parts=[];joined_sha=hashlib.sha256();joined_git=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0")
 for i,offset in enumerate(range(0,len(raw),196608)):
  body=raw[offset:offset+196608];bp=pin(body);name="part-"+str(i).zfill(4)+".json"
  rec={"schema":"heptatorch.original-GitHub-artifact-lossless-part.v1","run_id":53230079614,"attempt":1,"artifact_id":18437907880,"index":i,"offset":offset,"archive":ap,"decoded":bp,"base64":base64.b64encode(body).decode()}
  encoded=enc(rec);ep=put(OUT/name,encoded);decoded=base64.b64decode(json.loads((OUT/name).read_bytes())["base64"],validate=True)
  need(decoded==body and pin(decoded)==bp,"entire decoded carrier inverse")
  joined_sha.update(decoded);joined_git.update(decoded);parts.append({"index":i,"offset":offset,"name":name,"decoded":bp,"encoded":ep})
 need(len(parts)==321 and joined_sha.hexdigest()==ap["sha256"]and joined_git.hexdigest()==ap["git_blob_sha"],"all321 complete inverse identity")
 need(version(ARCHIVE)==before and ARCHIVE.read_bytes()==raw,"original entire archive and entity unchanged")
 t={"schema":"heptatorch.original-GitHub-artifact-lossless-transport.v1","run_id":53230079614,"attempt":1,"artifact_id":18437907880,"head":"49e83b6f03a6ef65d75eec2e6659429aaef14f45","original_run_conclusion":"failure","archive":ap,"file_count":543,"decoded_bytes":203024993,"complete_census":{"name":"COMPLETE_ARTIFACT_READBACK.json",**cp},"chunk_bytes":196608,"part_count":321,"parts":parts,"original_JSON_and_modes_unmodified":True,"original_CI_replayed":False,"captured_programs_executed":False}
 tb=(json.dumps(t,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();tp=put(OUT/"TRANSPORT.json",tb);put(BASE/"ARTIFACT_TRANSPORT.json",tb)
 report={"schema":"heptatorch.original-GitHub-artifact-lossless-capture.v1","status":"PASS_WHOLE_ORIGINAL_ARTIFACT_TO_ALL321_PARTS_AND_FULL_INVERSE","transport":tp,"archive":ap,"all543_original_member_census":cp,"original_materialized_archive_before":before,"original_materialized_archive_after":version(ARCHIVE),"complete_Git_readback":False,"CI_retried":False,"native_or_model_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":60,"wall":90,"AS":536870912,"nice":19}}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"complete custody original budget")
 rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();rp=put(BASE/"ARTIFACT_PARTS_CAPTURE_REPORT.json",rb)
 signal.alarm(0);print(json.dumps({"status":report["status"],"parts":321,"transport":tp,"report":rp},sort_keys=True))
if __name__=="__main__":main()
